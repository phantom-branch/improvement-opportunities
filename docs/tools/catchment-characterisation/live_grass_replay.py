"""Native GRASS replay of an invented terrain; independent basin and path checks."""

import argparse
import csv
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import fiona
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin, rowcol
from shapely.geometry import shape

from improvement_opportunities.catchment_characterisation import sha256

# GRASS positive directions, east counterclockwise in increments of 45 degrees.
STEPS = {1: (-1, 1), 2: (-1, 0), 3: (-1, -1), 4: (0, -1), 5: (1, -1), 6: (1, 0), 7: (1, 1), 8: (0, 1)}
CRS = "EPSG:32750"
NODATA = -9999


def make_terrain(folder: Path, executable: Path, fill: bool) -> Path:
    folder.mkdir()
    rows, cols = np.indices((61, 61))
    radius = np.maximum(abs(rows - 30), abs(cols - 30))
    # Inner V-shaped south-sloping valley, high surrounding ridge with outward
    # drainage beyond it, and southward channel cut through the ridge.
    z = np.where(radius <= 20, 100 + (50 - rows) * 1.5 + abs(cols - 30) * 2, 240 - (radius - 20) * 7).astype("float32")
    channel = (rows > 50) & (abs(cols - 30) <= 2)
    z[channel] = 100 - (rows[channel] - 50) * 2 + abs(cols[channel] - 30) * 3
    datum = "synthetic arbitrary metre datum"
    transform = from_origin(500000, 7600610, 10, 10)

    def raster(name, values, tr):
        with rasterio.open(
            folder / name,
            "w",
            driver="GTiff",
            width=values.shape[1],
            height=values.shape[0],
            count=1,
            dtype="float32",
            crs=CRS,
            transform=tr,
            nodata=NODATA,
        ) as dst:
            dst.write(values, 1)

    def dem(name, source):
        return {"path": name, "crs": CRS, "vertical_datum": datum, "z_units": "m", "nodata": NODATA, "source": source}

    dems = [dem("valley.tif", "Invented V-valley and exterior divide")]
    if fill:
        # Coarse fallback is independently constructed by averaging 2x2
        # undisturbed fine elevations. Introduce one interior hole and one pit.
        coarse = z[:60, :60].reshape(30, 2, 30, 2).mean(axis=(1, 3))
        raster("coarse.tif", coarse, from_origin(500000, 7600610, 20, 20))
        z[38, 29] = NODATA
        z[35, 30] -= 15
        dems.append(dem("coarse.tif", "Invented 20 m fallback for one high-priority hole"))
    raster("valley.tif", z, transform)
    with (folder / "outlets.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("catchment_id", "x", "y"))
        for key, row in (("DOWN", 40), ("UP", 25)):
            writer.writerow((key, *(transform * (30.5, row + 0.5))))
    config = {
        "synthetic_data": True,
        "analysis_crs": CRS,
        "outlet_crs": CRS,
        "vertical_datum": datum,
        "analysis_resolution_m": 10,
        "analysis_grid_evidence": "Invented sloping valley and exterior divide, 10 m",
        "max_analysis_cells": 10000,
        "snap_tolerance_m": 0,
        "snap_policy_evidence": "Exact artificial cell centres",
        "fill_depressions": fill,
        "conditioning_evidence": "Synthetic pit/fill comparison" if fill else "No fill; artificial valley",
        "outlet_source": "Synthetic geometric locations; no client data",
        "grass_executable": str(executable),
        "outlets_csv": "outlets.csv",
        "dems": dems,
    }
    path = folder / "config.json"
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return path


def close(actual, expected, *, abs_tol=1e-7):
    if not math.isclose(actual, expected, rel_tol=1e-9, abs_tol=abs_tol):
        raise AssertionError(f"{actual} != {expected}")


def brute_paths(mask, d8, outlet, transform):
    """Small-fixture-only exhaustive check; independent of Ryan's path selection."""
    best = -1.0
    winners = []
    for row, col in np.argwhere(mask):
        cell = (int(row), int(col))
        path = [cell]
        length = 0.0
        seen = {cell}
        while cell != outlet:
            step = STEPS[int(d8[cell])]
            other = (cell[0] + step[0], cell[1] + step[1])
            assert 0 <= other[0] < mask.shape[0] and 0 <= other[1] < mask.shape[1]
            assert mask[other] and other not in seen
            length += math.hypot(step[1] * transform.a, step[0] * transform.e)
            seen.add(other)
            path.append(other)
            cell = other
        if length > best + 1e-7:
            best, winners = length, [tuple(reversed(path))]
        elif math.isclose(length, best, rel_tol=0, abs_tol=1e-7):
            winners.append(tuple(reversed(path)))
    assert best > 0
    return best, winners


def verify(run: Path, qa: Path, grass: Path, fill: bool, *, synthetic: bool = True) -> dict:
    qa.mkdir()
    mapset = qa / "grass_project" / "PERMANENT"
    shutil.copytree(run / "grass/grass_project", mapset.parent)
    log = []

    def command(*args):
        invocation = [str(grass), str(mapset), "--exec", *args]
        result = subprocess.run(invocation, check=True, capture_output=True, text=True)
        log.append({"command": invocation, "stdout": result.stdout, "stderr": result.stderr})

    def features(layer):
        with fiona.open(run / "catchments.gpkg", layer=layer) as collection:
            return {f["properties"]["catchment_id"]: shape(f["geometry"]) for f in collection}

    basins, lines, outlets, centres = (
        features(layer) for layer in ("full_catchments", "mainstream_paths", "snapped_outlets", "centroids")
    )
    with (run / "characteristics.csv").open(newline="", encoding="utf-8") as stream:
        rows = {r["catchment_id"]: r for r in csv.DictReader(stream)}
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["routing"] == "GRASS r.watershed -s" and manifest["synthetic_data"] is synthetic
    assert set(rows) == set(basins) == set(lines) == {"UP", "DOWN"}
    assert manifest["nested_full_catchments"] == [{"upstream": "UP", "downstream": "DOWN"}]
    with (
        rasterio.open(run / "terrain/analysis_dem.tif") as dem,
        rasterio.open(run / "directions.tif") as direction,
        rasterio.open(run / "accumulation.tif") as acc,
        rasterio.open(run / "conditioned.tif") as conditioned,
        rasterio.open(run / "terrain/terrain_source_index.tif") as source,
    ):
        tr = dem.transform
        d8, raw, hydro, ranks = direction.read(1), dem.read(1), conditioned.read(1), source.read(1)
        accumulation = acc.read(1)
        results = {}
        masks = {}
        for key in ("DOWN", "UP"):
            assert rows[key]["qa_status"] == "REVIEW_REQUIRED", rows[key]
            point = outlets[key]
            outlet = tuple(int(i) for i in rowcol(tr, point.x, point.y))
            # A separate native GRASS algorithm delineates the full upstream raster.
            command("r.water.outlet", "input=d8_direction", f"output=qa_{key}", f"coordinates={point.x},{point.y}")
            reference = qa / f"{key}-grass-basin.tif"
            command("r.out.gdal", f"input=qa_{key}", f"output={reference}", "format=GTiff", "type=Byte")
            with rasterio.open(reference) as check:
                assert check.transform == tr and check.crs == dem.crs and check.shape == dem.shape
                expected = check.read(1, masked=True).filled(0) == 1
            actual = rasterize([(basins[key], 1)], out_shape=dem.shape, transform=tr).astype(bool)
            difference = int(np.count_nonzero(expected != actual))
            assert difference == 0
            assert expected[outlet] and not any(
                (expected[0].any(), expected[-1].any(), expected[:, 0].any(), expected[:, -1].any())
            )
            count = int(expected.sum())
            close(accumulation[outlet], count)
            area = count * abs(tr.a * tr.e)
            close(basins[key].area, area)
            close(float(rows[key]["area_m2"]), area)
            masks[key] = expected
            xy = [tr * (col + 0.5, row + 0.5) for row, col in np.argwhere(expected)]
            cx = math.fsum(x for x, _ in xy) / count
            cy = math.fsum(y for _, y in xy) / count
            close(centres[key].x, cx)
            close(centres[key].y, cy)
            maximum, winners = brute_paths(expected, d8, outlet, tr)
            cells = tuple(tuple(int(i) for i in rowcol(tr, x, y)) for x, y in lines[key].coords)
            assert cells in winners, "Selected flow route is not one of exhaustive maxima"
            close(lines[key].length, maximum)
            close(float(rows[key]["length_m"]), maximum)
            samples = [float(raw[cell]) for cell in cells]
            chainages = [0.0]
            for a, b in zip(lines[key].coords[:-1], lines[key].coords[1:], strict=True):
                chainages.append(chainages[-1] + math.dist(a, b))
            integral = math.fsum(
                (chainages[i + 1] - chainages[i]) * (samples[i + 1] + samples[i] - 2 * samples[0]) / 2
                for i in range(len(samples) - 1)
            )
            eas = 2 * integral / maximum**2
            close(float(rows[key]["eas_m_per_m"]), eas, abs_tol=1e-12)
            with (run / f"profile-{key}.csv").open(newline="", encoding="utf-8") as stream:
                profile = list(csv.DictReader(stream))
            assert len(profile) == len(samples)
            for entry, x, z in zip(profile, chainages, samples, strict=True):
                close(float(entry["distance_m"]), x)
                close(float(entry["elevation_m"]), z)
            change = float(np.max(np.abs(hydro[expected] - raw[expected])))
            close(manifest["details"][key]["max_conditioning_change_m"], change)
            results[key] = {
                "area_m2": area,
                "count": count,
                "mask_xor_cells": difference,
                "centroid_xy_m": [cx, cy],
                "length_m": maximum,
                "equal_longest_routes": len(winners),
                "eas_m_per_m": eas,
                "profile_samples": len(samples),
                "signed_integral_m2": integral,
                "max_conditioning_change_m": change,
                "source_2_cells": int(np.count_nonzero(expected & (ranks == 2))),
            }
        assert not np.any(masks["UP"] & ~masks["DOWN"])
        if fill:
            assert results["DOWN"]["max_conditioning_change_m"] > 0
            assert ranks[38, 29] == 2 and results["DOWN"]["source_2_cells"] == 1
            assert "CONDITIONED_ROUTING_RAW_PROFILE_REVIEW" in rows["DOWN"]["warnings"]
            assert "MIXED_DEM_SEAM_REVIEW" in rows["DOWN"]["warnings"]
        else:
            assert results["DOWN"]["max_conditioning_change_m"] == 0
        receipt = {
            "synthetic_data": synthetic,
            "routing": manifest["routing"],
            "source_probe_xy_m": [500295, 7600225] if synthetic else [outlets["DOWN"].x, outlets["DOWN"].y],
            "source_probe_rank": 2 if fill else 1,
            "grass": manifest["versions"]["grass"].splitlines()[0],
            "manifest_sha256": sha256(run / "manifest.json"),
            "conditioned": fill,
            "catchments": results,
        }
    (qa / "grass-command-log.json").write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    (qa / "oracle.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def replay(ryan: Path, grass: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    for name, fill in (("clean", False), ("filled", True)):
        case = output / name
        case.mkdir()
        config = make_terrain(case / "input", grass, fill)
        run, qa = case / "run", case / "qa"
        subprocess.run(
            [
                sys.executable,
                str(here / "native_run.py"),
                "--ryan-checkout",
                str(ryan),
                "--config",
                str(config),
                "--output",
                str(run),
            ],
            check=True,
        )
        print(json.dumps(verify(run, qa, grass, fill), indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ryan-checkout", type=Path, required=True)
    parser.add_argument("--grass", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    replay(args.ryan_checkout.absolute(), args.grass.absolute(), args.output.absolute())
