"""Replay the exact openly licensed GA public-reference raster, without downloading data."""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

import rasterio
from live_grass_replay import verify

from improvement_opportunities.catchment_characterisation import sha256

DEM_SHA256 = "3117511f87451327ce6a3819539e68cca51d7d5e822f07ab5975aedb09198b43"
SOURCE = (
    "Geoscience Australia 2024 national 1-second DEM WCS coverage 1, CC BY 4.0; "
    "WGS84 EGM96 per User Guide 1.0.4; projected EPSG:32750 30 m bilinear with gdalwarp -novshift; "
    "public reference QA only, not a surveyed or gauged project catchment"
)


def replay(dem: Path, ryan: Path, grass: Path, output: Path) -> None:
    if sha256(dem) != DEM_SHA256:
        raise ValueError("Prepared reference hash differs from measured fixture; do not claim replay parity")
    with rasterio.open(dem) as dataset:
        assert dataset.crs.to_epsg() == 32750 and dataset.res == (30, 30) and dataset.shape == (557, 519)
    output.mkdir(parents=True, exist_ok=False)
    herein = Path(__file__).absolute().parent
    with (output / "outlets.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("catchment_id", "x", "y"))
        # QA points selected from public DEM-derived exploratory routing. Not client coordinates.
        writer.writerows((("DOWN", 610425, 7520295), ("UP", 609675, 7519305)))
    for resolution, tolerance in ((30, 0), (60, 45)):
        case = output / f"{resolution}m"
        case.mkdir()
        config = {
            "synthetic_data": False,
            "analysis_crs": "EPSG:32750",
            "outlet_crs": "EPSG:32750",
            "vertical_datum": "EGM96",
            "analysis_resolution_m": resolution,
            "analysis_grid_evidence": f"Public reference sensitivity {resolution} m, not design",
            "max_analysis_cells": 400000,
            "snap_tolerance_m": tolerance,
            "snap_policy_evidence": f"Public QA only, same original outlets, maximum {tolerance} m",
            "fill_depressions": False,
            "conditioning_evidence": "No fill; test of unconditioned surface",
            "outlet_source": "Public DEM-derived validation locations; not reporting points or engineering-approved",
            "grass_executable": str(grass),
            "outlets_csv": str(output / "outlets.csv"),
            "dems": [
                {
                    "path": str(dem),
                    "crs": "EPSG:32750",
                    "vertical_datum": "EGM96",
                    "z_units": "m",
                    "nodata": -9999,
                    "source": SOURCE,
                }
            ],
        }
        path = case / "config.json"
        path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        run = case / "run"
        subprocess.run(
            [
                sys.executable,
                str(herein / "native_run.py"),
                "--ryan-checkout",
                str(ryan),
                "--config",
                str(path),
                "--output",
                str(run),
            ],
            check=True,
        )
        print(json.dumps(verify(run, case / "qa", grass, False, synthetic=False), indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-dem", type=Path, required=True)
    parser.add_argument("--ryan-checkout", type=Path, required=True)
    parser.add_argument("--grass", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    replay(args.prepared_dem.absolute(), args.ryan_checkout.absolute(), args.grass.absolute(), args.output.absolute())
