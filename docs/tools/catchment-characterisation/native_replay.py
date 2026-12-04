"""Automated component replay using GDAL/Rasterio and pinned Ryan Tools, not GRASS."""

import argparse
import csv
import json
import math
import os
import subprocess
import sys
from pathlib import Path


def replay(ryan_checkout: Path, output: Path) -> None:
    here = Path(__file__).absolute().parent
    output.mkdir(parents=True, exist_ok=False)
    for case in ("clean", "edge", "nodata", "negative", "duplicate", "snap", "no_snap", "negative_acc"):
        fixture, run = output / f"fixture-{case}", output / f"run-{case}"
        subprocess.run([sys.executable, str(here / "make_fixture.py"), str(fixture), "--case", case], check=True)
        subprocess.run(
            [
                sys.executable,
                str(here / "native_run.py"),
                "--config",
                str(fixture / "config.json"),
                "--output",
                str(run),
                "--ryan-checkout",
                str(ryan_checkout),
                "--fixture-routing",
            ],
            check=True,
            env=os.environ,
        )
        with (run / "characteristics.csv").open(encoding="utf-8", newline="") as stream:
            rows = {r["catchment_id"]: r for r in csv.DictReader(stream)}
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        if case in ("edge", "nodata"):
            assert all(r["qa_status"] == "BLOCKED" for r in rows.values())
            assert ("touches DEM edge" if case == "edge" else "borders NoData") in rows["DOWN"]["warnings"]
        elif case == "negative":
            assert rows["DOWN"]["qa_status"] == "BLOCKED" and float(rows["DOWN"]["eas_m_per_m"]) < 0
            assert "NONPOSITIVE_SIGNED_EAS" in rows["DOWN"]["warnings"]
        elif case == "duplicate":
            assert rows["DOWN"]["qa_status"] == rows["DUP"]["qa_status"] == "BLOCKED"
            assert "DUPLICATE_SNAPPED_CELL" in rows["DOWN"]["warnings"]
        elif case == "no_snap":
            assert rows["DOWN"]["qa_status"] == "BLOCKED" and "exceeds tolerance" in rows["DOWN"]["warnings"]
        elif case == "negative_acc":
            assert rows["DOWN"]["qa_status"] == "BLOCKED" and "accumulation" in rows["DOWN"]["warnings"]
        else:
            d = math.sqrt(200)
            for key, area, length, slope in (
                ("DOWN", 600, 20 + 2 * d, 2 * (20 + 6 * d) / (20 + 2 * d) ** 2),
                ("UP", 400, 2 * d, 1 / d),
            ):
                assert rows[key]["qa_status"] == "REVIEW_REQUIRED"
                assert float(rows[key]["area_m2"]) == area
                assert math.isclose(float(rows[key]["length_m"]), length, abs_tol=1e-7)
                assert math.isclose(float(rows[key]["eas_m_per_m"]), slope, abs_tol=1e-12)
                assert "MIXED_DEM_SEAM_REVIEW" in rows[key]["warnings"]
            assert manifest["nested_full_catchments"] == [{"upstream": "UP", "downstream": "DOWN"}]
            assert manifest["details"]["DOWN"]["source_cell_counts"] == {"1": 5, "2": 1}
            assert manifest["details"]["DOWN"]["snap_distance_m"] == (2 if case == "snap" else 0)
        print(f"PASS {case}", flush=True)

    # Config failures before publication: malformed metadata or identifiers.
    fixture = output / "fixture-contract"
    subprocess.run([sys.executable, str(here / "make_fixture.py"), str(fixture)], check=True)
    original = json.loads((fixture / "config.json").read_text(encoding="utf-8"))
    for case, key, value, expected in (
        ("vertical_datum", "vertical_datum", "incompatible datum", "vertical datum"),
        ("mixed_crs", "crs", "EPSG:4326", "same horizontal projected CRS"),
        ("nodata_metadata", "nodata", -8888, "NoData does not match"),
        ("z_units", "z_units", "ft", "vertical datum/units"),
    ):
        config = json.loads(json.dumps(original))
        config["dems"][1][key] = value
        path = fixture / f"{case}.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        target = output / f"blocked-{case}"
        result = subprocess.run(
            [
                sys.executable,
                str(here / "native_run.py"),
                "--config",
                str(path),
                "--output",
                str(target),
                "--ryan-checkout",
                str(ryan_checkout),
                "--fixture-routing",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode != 0 and expected in result.stderr and not target.exists(), result.stderr
        print(f"PASS {case}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ryan-checkout", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    replay(args.ryan_checkout, args.output)
