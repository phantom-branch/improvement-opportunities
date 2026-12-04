"""Independent optional QA regression on invented terrain; no project data."""

import argparse
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import fiona
import numpy as np
import rasterio
from live_grass_replay import make_terrain, verify
from make_fixture import make
from rasterio.features import rasterize
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union

from improvement_opportunities.catchment_characterisation import verified_files

HERE = Path(__file__).absolute().parent


def cell(row, col, top=7600100):
    return box(500000 + 10 * col, top - 10 * (row + 1), 500000 + 10 * (col + 1), top - 10 * row)


def refs(path, geometries, crs="EPSG:32750"):
    with fiona.open(
        path,
        "w",
        driver="GPKG",
        layer="references",
        crs=crs,
        schema={"geometry": "Unknown", "properties": {"id": "str"}},
    ) as sink:
        for key, geometry in geometries:
            sink.write({"geometry": mapping(geometry), "properties": {"id": key}})


def configure(path, radii):
    config = json.loads(path.read_text(encoding="utf-8"))
    config["reference_comparison"] = {
        "path": "references.gpkg",
        "layer": "references",
        "id_field": "id",
        "source": "Invented independent reference polygons; not an authoritative delineation",
        "max_abs_area_difference_pct": 10,
        "min_iou": 0.9,
    }
    config["snap_sensitivity"] = {
        "radii_m": radii,
        "evidence": "Synthetic radius alternatives, never adopt automatically",
        "max_abs_area_difference_pct": 10,
        "min_iou": 0.9,
    }
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return config


def execute(config, output, ryan, *, fixture=True, expected_error=None):
    args = [
        sys.executable,
        str(HERE / "native_run.py"),
        "--config",
        str(config),
        "--output",
        str(output),
        "--ryan-checkout",
        str(ryan),
    ]
    if fixture:
        args.append("--fixture-routing")
    proc = subprocess.run(args, capture_output=True, text=True, check=False)
    if expected_error:
        assert proc.returncode != 0 and expected_error in proc.stderr and not output.exists(), proc.stderr
    else:
        assert proc.returncode == 0, proc.stderr
        verified_files(output)


def table(folder, file):
    with (folder / file).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def indexed(folder, file):
    return {r["catchment_id"]: r for r in table(folder, file)}


def check_fixture(root, ryan):
    source = root / "fixture"
    make(source, "clean")
    # DOWN: three shared cells plus one unrelated cell. UP: exactly the four known contributors.
    down = unary_union([cell(r, c) for r, c in ((4, 4), (5, 4), (6, 4), (1, 8))])
    up = unary_union([cell(r, c) for r, c in ((2, 2), (3, 3), (3, 5), (4, 4))])
    refs(source / "references.gpkg", [("DOWN", down), ("UP", up)])
    path = source / "config.json"
    control = root / "control"
    execute(path, control, ryan)
    assert not (control / "qa_diagnostics.json").exists()
    config = configure(path, [20, 10])  # primary radius auto-included
    run = root / "qa"
    execute(path, run, ryan)
    baseline, new = indexed(control, "characteristics.csv"), indexed(run, "characteristics.csv")
    for key in baseline:
        assert {k: v for k, v in baseline[key].items() if k != "warnings"} == {
            k: v for k, v in new[key].items() if k != "warnings"
        }
    reference = indexed(run, "reference_comparison.csv")
    for field, expected in {
        "reference_area_m2": 400,
        "derived_area_m2": 600,
        "intersection_m2": 300,
        "union_m2": 700,
        "extra_m2": 300,
        "missed_m2": 100,
        "symmetric_difference_m2": 400,
        "area_difference_pct": 50,
        "iou": 3 / 7,
    }.items():
        assert math.isclose(float(reference["DOWN"][field]), expected, abs_tol=1e-10)
    assert reference["DOWN"]["comparison_status"] == "DISCREPANCY_REVIEW"
    assert reference["UP"]["comparison_status"] == "WITHIN_DECLARED_LIMITS"
    assert float(reference["UP"]["iou"]) == 1
    assert "REFERENCE_AREA_OR_OVERLAP_REVIEW" in new["DOWN"]["warnings"]
    assert "REFERENCE_AREA_OR_OVERLAP_REVIEW" not in new["UP"]["warnings"]
    trials = {(r["catchment_id"], float(r["radius_m"])): r for r in table(run, "snap_sensitivity.csv")}
    for key, areas in (("DOWN", (600, 700, 700)), ("UP", (400, 500, 600))):
        for radius, area in zip((0, 10, 20), areas, strict=True):
            trial = trials[key, radius]
            assert trial["trial_status"] == "COMPLETE_AREA_ONLY" and trial["physical_acceptance"] == "UNVERIFIED"
            assert float(trial["area_m2"]) == area
            assert math.isclose(float(trial["iou"]), areas[0] / area, abs_tol=1e-10)
            assert trial["comparison_status"] == ("DISCREPANCY_REVIEW" if radius else "WITHIN_DECLARED_LIMITS")
        assert "SNAP_DISTINCT_CELLS_REVIEW" in new[key]["warnings"]
    assert all(r["physical_acceptance"] == "UNVERIFIED" for r in reference.values())
    # Primary is never replaced by an apparently better radius, even if it has no valid mainstream.
    off = root / "off-channel"
    make(off, "clean")
    (off / "outlets.csv").write_text("catchment_id,x,y\nDOWN,500055,7600035\nUP,500045,7600055\n", encoding="utf-8")
    refs(off / "references.gpkg", [("DOWN", down)])
    configure(off / "config.json", [10, 20])
    failed = root / "blocked-primary"
    execute(off / "config.json", failed, ryan)
    row = indexed(failed, "characteristics.csv")["DOWN"]
    assert row["qa_status"] == "BLOCKED" and row["area_m2"] == ""
    assert "SNAP_PRIMARY_AREA_UNAVAILABLE" in row["warnings"]
    r = indexed(failed, "reference_comparison.csv")
    assert r["DOWN"]["comparison_status"] == "BASELINE_UNAVAILABLE" and r["UP"]["comparison_status"] == "NO_REFERENCE"
    alt = [r for r in table(failed, "snap_sensitivity.csv") if r["catchment_id"] == "DOWN"]
    assert [float(r["area_m2"]) for r in alt] == [100, 600, 700]
    assert all(r["comparison_status"] == "BASELINE_UNAVAILABLE" for r in alt)
    assert {r["catchment_id"] for r in table(failed, "review_template.csv")} == {"UP"}
    print("PASS reference mismatch, exact overlap, sensitivity, missing reference, blocked primary", flush=True)
    # The options are independent and a stale diagnostic invalidates the seal.
    for option, file, absent in (
        ("reference_comparison", "reference_comparison.csv", "snap_sensitivity.csv"),
        ("snap_sensitivity", "snap_sensitivity.csv", "reference_comparison.csv"),
    ):
        single = {
            k: v for k, v in config.items() if k not in ("reference_comparison", "snap_sensitivity") or k == option
        }
        check = source / f"{option}.json"
        check.write_text(json.dumps(single), encoding="utf-8")
        target = root / option
        execute(check, target, ryan)
        assert (target / file).exists() and not (target / absent).exists()
        data = (target / file).read_bytes()
        (target / file).write_bytes(data + b"\n")
        try:
            verified_files(target)
        except ValueError as exc:
            assert file in str(exc)
        else:
            raise AssertionError("Changed diagnostic not rejected")
        (target / file).write_bytes(data)
        verified_files(target)
    print("PASS independent options and diagnostic hash tamper rejection", flush=True)

    # Strict edge/negative-count gates apply to trial areas.
    for case in ("edge", "negative_acc", "no_snap"):
        folder = root / f"fixture-{case}"
        make(folder, case)
        refs(folder / "references.gpkg", [("DOWN", down)])
        configure(folder / "config.json", [10])
        target = root / f"qa-{case}"
        execute(folder / "config.json", target, ryan)
        trial = next(
            r for r in table(target, "snap_sensitivity.csv") if r["catchment_id"] == "DOWN" and r["radius_m"] == "0.0"
        )
        assert trial["trial_status"] == "BLOCKED" and trial["area_m2"] == "" and trial["reason"]
        assert indexed(target, "characteristics.csv")["DOWN"]["qa_status"] == "BLOCKED"
        print(f"PASS {case} trial gate", flush=True)

    # Reject malformed QA inputs *before* creating a run. Feature IDs never silently union.
    for label, settings, message in (
        (
            "invalid-iou",
            {"reference_comparison": {**config["reference_comparison"], "min_iou": 1.2}},
            "Invalid min_iou",
        ),
        ("invalid-radius", {"snap_sensitivity": {**config["snap_sensitivity"], "radii_m": [True]}}, "JSON number"),
        (
            "duplicate-radius",
            {"snap_sensitivity": {**config["snap_sensitivity"], "radii_m": [10, 10]}},
            "Duplicate diagnostic",
        ),
        ("same-radius", {"snap_sensitivity": {**config["snap_sensitivity"], "radii_m": [0]}}, "differ from primary"),
    ):
        check = source / f"{label}.json"
        check.write_text(json.dumps({**config, **settings}), encoding="utf-8")
        execute(check, root / label, ryan, expected_error=message)
    for label, geometries, crs, message in (
        ("wrong-crs", [("DOWN", down)], "EPSG:4326", "Reference CRS"),
        ("duplicate-id", [("DOWN", down), ("DOWN", up)], "EPSG:32750", "Duplicate reference ID"),
        ("wrong-id", [("OTHER", down)], "EPSG:32750", "not in reporting outlets"),
        (
            "invalid-polygon",
            [("DOWN", Polygon([(0, 0), (10, 10), (10, 0), (0, 10), (0, 0)]))],
            "EPSG:32750",
            "Invalid 2D reference polygon",
        ),
    ):
        ref = source / f"{label}.gpkg"
        refs(ref, geometries, crs)
        check = source / f"{label}.json"
        check.write_text(
            json.dumps({**config, "reference_comparison": {**config["reference_comparison"], "path": ref.name}}),
            encoding="utf-8",
        )
        execute(check, root / label, ryan, expected_error=message)
    print("PASS eight invalid config/reference contracts", flush=True)


def check_grass(root, ryan, grass):
    source = root / "valley"
    path = make_terrain(source, grass, False)
    refs(source / "references.gpkg", [("DOWN", cell(40, 30, top=7600610))])
    configure(path, [10, 20])
    run = root / "live"
    execute(path, run, ryan, fixture=False)
    receipt = verify(run, root / "live-oracle", grass, False)
    assert receipt["catchments"]["DOWN"]["count"] == 916
    row = indexed(run, "reference_comparison.csv")["DOWN"]
    assert float(row["intersection_m2"]) == 100 and math.isclose(float(row["iou"]), 1 / 916)
    # Each trial is compared with native r.water.outlet in the independent copied
    # mapset, including the selected primary cells. No second production routing.
    mapset = root / "live-oracle/grass_project/PERMANENT"
    with fiona.open(run / "qa_review.gpkg", layer="trial_basins") as source_layer:
        basins = {
            (f["properties"]["catchment_id"], f["properties"]["radius_m"]): shape(f["geometry"]) for f in source_layer
        }
    trials = table(run, "snap_sensitivity.csv")
    log = []
    with rasterio.open(run / "directions.tif") as grid:
        for index, r in enumerate(trials):
            assert r["trial_status"] == "COMPLETE_AREA_ONLY"
            name = f"trial_{index}"
            target = root / "live-oracle" / f"{name}.tif"
            for args in (
                (
                    "r.water.outlet",
                    "input=d8_direction",
                    f"output={name}",
                    f"coordinates={r['snapped_e_m']},{r['snapped_n_m']}",
                ),
                ("r.out.gdal", f"input={name}", f"output={target}", "format=GTiff", "type=Byte"),
            ):
                result = subprocess.run(
                    [str(grass), str(mapset), "--exec", *args], check=True, capture_output=True, text=True
                )
                log.append({"args": args, "stdout": result.stdout, "stderr": result.stderr})
            with rasterio.open(target) as oracle:
                assert oracle.shape == grid.shape and oracle.transform == grid.transform
                expected = oracle.read(1, masked=True).filled(0) == 1
            actual = rasterize(
                [(basins[r["catchment_id"], float(r["radius_m"])], 1)], out_shape=grid.shape, transform=grid.transform
            ).astype(bool)
            assert not np.any(expected != actual)
            assert int(expected.sum()) == int(r["cell_count"])
    (root / "live-oracle/trial-command-log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print("PASS actual GRASS valley and six independent trial masks", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ryan-checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--grass", type=Path, help="Optional real GRASS executable")
    args = parser.parse_args()
    root = args.output.absolute()
    root.mkdir(parents=True, exist_ok=False)
    check_fixture(root, args.ryan_checkout.absolute())
    if args.grass:
        check_grass(root, args.ryan_checkout.absolute(), args.grass.absolute())
