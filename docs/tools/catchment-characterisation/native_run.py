"""Local-only bridge to the reviewed Ryan Tools APIs. See adjacent methodology."""

import argparse
import csv
import json
import math
import platform
import shutil
import subprocess
import sys
from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path

import fiona
import numpy as np
import pyproj
import rasterio
import shapely
from qa_diagnostics import prepare, reference_row, snap_rows, write_diagnostics
from rasterio.features import rasterize
from ryan_library.functions.gdal.terrain_mosaic import compose_terrain
from ryan_library.orchestrators.tuflow.initialiser.catchments import (
    delineate_inflows,
    delineate_outlet_catchments,
)
from ryan_library.orchestrators.tuflow.initialiser.grass_runner import process_terrain
from shapely.geometry import LineString, Point, box, mapping
from shapely.ops import unary_union

from improvement_opportunities.catchment_characterisation import (
    PROFILE_FIELDS,
    RECORD_FIELDS,
    REVIEW_FIELDS,
    profile_metrics,
    safe_id,
    sha256,
    write_table,
)

PIN = "575409ad2a3f0be69ebdd052b54b8fd4aeec2480"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def input_path(base, value):
    path = (base / value).absolute()
    require(path.is_file(), f"Missing input: {path}")
    return path


def metre_crs(value):
    crs = pyproj.CRS.from_user_input(value)
    require(
        crs.is_projected
        and len(crs.axis_info) == 2
        and all(math.isclose(axis.unit_conversion_factor, 1) for axis in crs.axis_info),
        "Analysis CRS must be horizontal, projected metres",
    )
    return crs


def read_outlets(path, transformer):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["catchment_id", "x", "y"], "Outlet CSV must be catchment_id,x,y")
        result = {}
        seen = set()
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), "Malformed outlet row")
            key = safe_id(row["catchment_id"].strip())
            require(key.casefold() not in seen, f"Duplicate outlet ID {key}")
            seen.add(key.casefold())
            x, y = float(row["x"]), float(row["y"])
            require(math.isfinite(x) and math.isfinite(y), f"Nonfinite outlet {key}")
            px, py = transformer.transform(x, y, errcheck=True)
            require(math.isfinite(px) and math.isfinite(py), f"Invalid transformed outlet {key}")
            result[key] = ((x, y), Point(px, py))
    require(result, "No outlets")
    return result


def check_grid(dataset, reference):
    require(
        dataset.count == 1
        and dataset.crs == reference.crs
        and dataset.transform == reference.transform
        and dataset.shape == reference.shape,
        f"Grid mismatch: {dataset.name}",
    )


def centre(transform, cell):
    return transform * (cell[1] + 0.5, cell[0] + 0.5)


def mask_polygon(polygon, grid):
    return rasterize([(polygon, 1)], out_shape=grid.shape, transform=grid.transform, dtype="uint8").astype(bool)


def seam_stats(mask, source, elevation):
    counts = Counter(int(v) for v in source[mask])
    jumps = []
    for a, b in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        seam = mask[a] & mask[b] & (source[a] != source[b])
        if np.any(seam):
            jumps.append(float(np.max(np.abs(elevation[a][seam] - elevation[b][seam]))))
    return {"source_cell_counts": dict(counts), "max_adjacent_cross_source_jump_m": max(jumps) if jumps else None}


def extract_point(key, point, grid, directions, raw, conditioned, accumulation, valid, source, tolerance):
    """Reuse the full point polygon plus AOI exterior-entry path at exactly one seed cell."""
    transform = grid.transform
    size = abs(transform.a)
    (full,) = delineate_outlet_catchments(
        directions,
        raw,
        accumulation,
        [point],
        transform=transform,
        valid_cells=valid,
        snap_distance_m=tolerance,
        allow_partial=False,
    )
    require(full.status == "complete", f"{key}: incomplete basin")
    outlet = full.outlet
    ox, oy = centre(transform, outlet)
    shift = point.distance(Point(ox, oy))
    require(shift <= tolerance + 1e-8, f"{key}: actual shift exceeds tolerance")
    # Ryan's AOI function rasterizes all-touched. A strict interior box selects one cell,
    # not a full cell boundary (which could also touch neighbours).
    tiny = box(ox - size / 4, oy - size / 4, ox + size / 4, oy + size / 4)
    seed = mask_polygon(tiny, grid)
    require(np.count_nonzero(seed) == 1 and seed[outlet], "Unexpected single-cell seed")
    entries = delineate_inflows(directions, raw, [tiny], transform=transform, valid_cells=valid)
    require(
        entries and all(e.status == "complete" and e.outlet == outlet and e.path for e in entries),
        f"{key}: missing full upstream entry paths",
    )
    mask = mask_polygon(full.polygon, grid)
    cell_count = int(np.count_nonzero(mask))
    expected_area = cell_count * size**2
    cell = box(ox - size / 2, oy - size / 2, ox + size / 2, oy + size / 2)
    rebuilt = unary_union([cell, *(e.polygon for e in entries)])
    area_tol = max(1e-6, expected_area * 1e-9)
    require(
        math.isclose(full.polygon.area, expected_area, rel_tol=1e-9, abs_tol=1e-6)
        and math.isclose(full.area_m2, expected_area, rel_tol=1e-9, abs_tol=1e-6)
        and abs(sum(e.local_area_m2 for e in entries) + size**2 - expected_area) <= area_tol
        and full.polygon.symmetric_difference(rebuilt).area <= area_tol,
        f"{key}: point / entry area or geometry does not conserve full catchment",
    )
    require(
        all(math.isclose(e.aoi_cumulative_area_m2, expected_area, rel_tol=1e-9, abs_tol=1e-6) for e in entries),
        f"{key}: cumulative area mismatch",
    )
    require(
        math.isclose(float(accumulation[outlet]), cell_count, rel_tol=0, abs_tol=1e-6),
        f"{key}: GRASS accumulation not positive/full-cell count; inspect edge truncation",
    )
    require(bool(np.all(valid[mask])) and bool(np.all(source[mask] > 0)), f"{key}: unknown terrain")
    # Stable tie-break by entry cell. Preserve alternatives in diagnostics.
    best = min(entries, key=lambda e: (-e.length_m, e.inlet))
    cells = list(reversed(best.path))
    coords = [centre(transform, c) for c in cells]
    distances = [0.0]
    for a, b in pairwise(coords):
        distances.append(distances[-1] + math.dist(a, b))
    profile = list(zip(distances, (float(raw[c]) for c in cells), strict=True))
    metrics = profile_metrics(profile, orientation="outlet_first")
    line = LineString(coords)
    require(full.polygon.covers(line), f"{key}: path leaves catchment")
    require(
        math.isclose(metrics.length_m, best.length_m, rel_tol=1e-9, abs_tol=1e-7)
        and math.isclose(metrics.eas_m_per_m, best.slope_ea, rel_tol=1e-9, abs_tol=1e-12),
        f"{key}: independent path length/EAS disagrees",
    )
    seams = seam_stats(mask, source, raw)
    warnings = ["INFERRED_D8_PATH_REVIEW_MAINSTREAM"]
    if shift > 1e-8:
        warnings.append("OUTLET_SNAPPED_REVIEW")
    if len(seams["source_cell_counts"]) > 1:
        warnings.append("MIXED_DEM_SEAM_REVIEW")
    if metrics.uphill_downstream_segments or metrics.minimum_below_outlet_m < 0:
        warnings.append("DEPRESSION_OR_ADVERSE_SEGMENT_REVIEW")
    changed = float(np.max(np.abs(conditioned[mask] - raw[mask])))
    if changed > 0:
        warnings.append("CONDITIONED_ROUTING_RAW_PROFILE_REVIEW")
    if metrics.eas_m_per_m <= 0:
        warnings.append("NONPOSITIVE_SIGNED_EAS")
    status = "BLOCKED" if metrics.eas_m_per_m <= 0 else "REVIEW_REQUIRED"
    detail = {
        "snapped_cell_row_col": list(outlet),
        "snapped_xy_m": [ox, oy],
        "original_projected_xy_m": [point.x, point.y],
        "snap_distance_m": shift,
        "cell_count": cell_count,
        "entry_lengths_m": [e.length_m for e in entries],
        "centroid_xy_m": [full.polygon.centroid.x, full.polygon.centroid.y],
        "signed_integral_m2": metrics.integral_m2,
        "minimum_below_outlet_m": metrics.minimum_below_outlet_m,
        "adverse_segments": metrics.uphill_downstream_segments,
        "max_conditioning_change_m": changed,
        **seams,
    }
    return full.polygon, line, Point(ox, oy), profile, metrics, warnings, status, detail


def save_layer(path, layer, geometry_type, items, crs):
    with fiona.open(
        path,
        "w",
        driver="GPKG",
        layer=layer,
        crs_wkt=crs.to_wkt(),
        schema={"geometry": geometry_type, "properties": {"catchment_id": "str"}},
    ) as sink:
        for key, geometry in items:
            sink.write({"geometry": mapping(geometry), "properties": {"catchment_id": key}})


def run(config_path: Path, output: Path, fixture_routing: bool = False) -> None:
    config_hash = sha256(config_path)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    synthetic_data = config.get("synthetic_data", False)
    require(type(synthetic_data) is bool, "synthetic_data must be boolean")
    base = config_path.absolute().parent
    crs = metre_crs(config["analysis_crs"])
    source_crs = pyproj.CRS.from_user_input(config["outlet_crs"])
    require(len(source_crs.axis_info) == 2, "Outlet CRS must be horizontal two-dimensional")
    datum = config["vertical_datum"]
    require(isinstance(datum, str) and datum.strip() and datum.lower() != "unknown", "Document vertical datum")
    resolution = float(config["analysis_resolution_m"])
    tolerance = float(config["snap_tolerance_m"])
    require(
        math.isfinite(resolution) and resolution > 0 and math.isfinite(tolerance) and tolerance >= 0,
        "Invalid resolution/snap tolerance",
    )
    require(
        type(config["fill_depressions"]) is bool
        and type(config["max_analysis_cells"]) is int
        and config["max_analysis_cells"] > 0,
        "Explicit conditioning and positive cell budget required",
    )
    require(
        all(
            config[key].strip()
            for key in ("snap_policy_evidence", "conditioning_evidence", "analysis_grid_evidence", "outlet_source")
        ),
        "Explicit grid, outlet source, snap and conditioning policy evidence required",
    )
    dem_paths, metadata = [], []
    for dem in config["dems"]:
        path = input_path(base, dem["path"])
        require(path.resolve() not in [p.resolve() for p in dem_paths], "Duplicate source DEM")
        require(
            dem["vertical_datum"] == datum and dem["z_units"] == "m" and dem["source"].strip(),
            "DEM vertical datum/units/source not consistent",
        )
        with rasterio.open(path) as ds:
            require(
                ds.crs is not None
                and ds.count == 1
                and pyproj.CRS.from_wkt(ds.crs.to_wkt()) == crs
                and pyproj.CRS.from_user_input(dem["crs"]) == crs,
                "Current pinned workflow accepts same horizontal projected CRS only; prepare reviewed reprojection separately",
            )
            require(ds.scales == (1.0,) and ds.offsets == (0.0,), "Scaled/offset DEM not supported")
            require(
                ds.driver == "GTiff" and ds.units[0] in (None, "", "m", "metre", "meter"), "Use metre GeoTIFF sources"
            )
            require(
                ds.transform.b == ds.transform.d == 0 and ds.transform.a > 0 and ds.transform.e < 0,
                "Use north-up source DEMs",
            )
            require(ds.nodata == dem["nodata"], "Declared NoData does not match raster")
            metadata.append(
                {
                    "path": str(path),
                    "sha256": sha256(path),
                    "associated_files": {str(Path(f).absolute()): sha256(Path(f)) for f in ds.files},
                    "bounds": list(ds.bounds),
                    "crs_wkt": ds.crs.to_wkt(),
                    "resolution": ds.res,
                    "nodata": ds.nodata,
                    "source": dem["source"],
                    "vertical_datum": datum,
                    "z_units": "m",
                }
            )
        dem_paths.append(path)
    require(dem_paths, "At least one DEM")
    outlets_path = input_path(base, config["outlets_csv"])
    to_grid = pyproj.Transformer.from_crs(source_crs, crs, always_xy=True, allow_ballpark=False)
    to_world = pyproj.Transformer.from_crs(crs, "EPSG:4326", always_xy=True, allow_ballpark=False)
    outlet_hash = sha256(outlets_path)
    outlets = read_outlets(outlets_path, to_grid)
    refs, qa_provenance, ref_limits, radii, snap_limits = prepare(config, base, crs, set(outlets), tolerance)
    ref_results, trial_results, trial_geometries = [], [], []
    output.mkdir(parents=True, exist_ok=False)
    mosaic = compose_terrain(
        dem_paths,
        target_crs=rasterio.crs.CRS.from_wkt(crs.to_wkt()),
        directory=output / "terrain",
        resolution_m=resolution,
        max_cells=config["max_analysis_cells"],
        assume_missing_crs=None,
    )
    fixture_hashes = {}
    grass_version = None
    if fixture_routing:
        require(
            config.get("synthetic_fixture") is True and not config["fill_depressions"],
            "Precomputed routing accepted only for explicitly synthetic no-fill fixture",
        )
        d8_path = input_path(base, config["fixture_direction"])
        acc_path = input_path(base, config["fixture_accumulation"])
        conditioned_path = mosaic.dem
        fixture_hashes = {str(p): sha256(p) for p in (d8_path, acc_path)}
    else:
        require(not config.get("synthetic_fixture"), "Remove fixture marker for actual GRASS run")
        grass_version = subprocess.run(
            [config["grass_executable"], "--version"], check=True, capture_output=True, text=True
        )
        grass_version = (grass_version.stdout + grass_version.stderr).strip()
        grass = process_terrain(
            mosaic.dem,
            work_dir=output / "grass",
            grass_executable=config["grass_executable"],
            fill_depressions=config["fill_depressions"],
        )
        d8_path, acc_path, conditioned_path = grass.flow_direction, grass.accumulation, grass.conditioned_dem
    # Preserve read-back rasters in the output directory even in fixture mode.

    for src, name in (
        (d8_path, "directions.tif"),
        (acc_path, "accumulation.tif"),
        (conditioned_path, "conditioned.tif"),
    ):
        shutil.copyfile(src, output / name)
    rows, details, polygons, paths, snapped, original, centres = [], {}, {}, {}, {}, {}, {}
    with (
        rasterio.open(mosaic.dem) as grid,
        rasterio.open(output / "directions.tif") as d8,
        rasterio.open(output / "accumulation.tif") as acc,
        rasterio.open(output / "conditioned.tif") as hydro,
        rasterio.open(mosaic.source_index) as rank,
    ):
        for ds in (d8, acc, hydro, rank):
            check_grid(ds, grid)
        require(
            grid.transform.b == grid.transform.d == 0 and grid.transform.a == -grid.transform.e,
            "North-up square cells required",
        )
        raw = grid.read(1, masked=True).astype("float64").filled(np.nan)
        conditioned = hydro.read(1, masked=True).astype("float64").filled(np.nan)
        direction_raw = d8.read(1, masked=True)
        require(
            np.issubdtype(direction_raw.dtype, np.integer)
            and np.all(np.abs(direction_raw.compressed().astype("int64")) <= 8),
            "Invalid GRASS directions",
        )
        directions = direction_raw.filled(0).astype("int16")
        accumulation = acc.read(1, masked=True).astype("float64").filled(np.nan)
        source = rank.read(1)
        valid = (
            (~np.ma.getmaskarray(direction_raw))
            & np.isfinite(raw)
            & np.isfinite(conditioned)
            & np.isfinite(accumulation)
            & (source > 0)
        )
        for key, (input_xy, point) in outlets.items():
            original[key] = point
            row = dict.fromkeys(RECORD_FIELDS, "")
            row["catchment_id"] = key
            try:
                poly, line, snap, profile, metrics, warnings, status, detail = extract_point(
                    key,
                    point,
                    grid,
                    directions,
                    raw,
                    conditioned,
                    accumulation,
                    valid,
                    source,
                    tolerance,
                )
                polygons[key], paths[key], snapped[key], centres[key] = poly, line, snap, poly.centroid
                lon, lat = to_world.transform(snap.x, snap.y, errcheck=True)
                clon, clat = to_world.transform(poly.centroid.x, poly.centroid.y, errcheck=True)
                require(all(math.isfinite(v) for v in (lon, lat, clon, clat)), "Invalid coordinate transformation")
                profile_file = f"profile-{key}.csv"
                write_table(
                    output / profile_file,
                    PROFILE_FIELDS,
                    [{"distance_m": str(x), "elevation_m": str(z)} for x, z in profile],
                )
                row.update(
                    area_m2=str(poly.area),
                    centroid_lat_deg=str(clat),
                    centroid_lon_deg=str(clon),
                    outlet_lat_deg=str(lat),
                    outlet_lon_deg=str(lon),
                    length_m=str(metrics.length_m),
                    eas_m_per_m=str(metrics.eas_m_per_m),
                    qa_status=status,
                    warnings=";".join(warnings),
                    profile_file=profile_file,
                )
                details[key] = {"input_xy": input_xy, **detail}
            except (ValueError, RuntimeError) as exc:
                row.update(qa_status="BLOCKED", warnings=f"EXTRACTION_FAILED: {exc}")
                details[key] = {"input_xy": input_xy, "error": str(exc)}
            qa_primary = polygons.get(key) if "cell_count" in details[key] else None
            if ref_limits is not None:
                comparison, extra = reference_row(key, point, snapped.get(key), qa_primary, refs, ref_limits)
                ref_results.append(comparison)
                row["warnings"] = ";".join(filter(None, [row["warnings"], *extra]))
            if snap_limits is not None:
                trials, geometries, extra = snap_rows(
                    key,
                    point,
                    grid,
                    directions,
                    raw,
                    accumulation,
                    valid,
                    radii,
                    tolerance,
                    qa_primary,
                    details[key],
                    snap_limits,
                )
                trial_results.extend(trials)
                trial_geometries.extend(geometries)
                row["warnings"] = ";".join(filter(None, [row["warnings"], *extra]))
            rows.append(row)
        grid_info = {
            "shape": grid.shape,
            "transform": list(grid.transform),
            "crs_wkt": grid.crs.to_wkt(),
            "uncovered_cells": int(np.count_nonzero(source == 0)),
        }
    by_id = {r["catchment_id"]: r for r in rows}
    nesting = []
    for a, b in combinations(polygons, 2):
        ga, gb = polygons[a], polygons[b]
        if snapped[a].equals(snapped[b]):
            for key in (a, b):
                by_id[key]["qa_status"] = "BLOCKED"
                by_id[key]["warnings"] += ";DUPLICATE_SNAPPED_CELL"
        elif ga.covers(gb):
            nesting.append({"upstream": b, "downstream": a})
        elif gb.covers(ga):
            nesting.append({"upstream": a, "downstream": b})
        elif ga.intersection(gb).area > 1e-6:
            for key in (a, b):
                by_id[key]["qa_status"] = "BLOCKED"
                by_id[key]["warnings"] += ";NON_NESTED_OVERLAP"
    for relation in nesting:
        for key in relation.values():
            if "NESTED_FULL_AREA_DO_NOT_SUM" not in by_id[key]["warnings"]:
                by_id[key]["warnings"] += ";NESTED_FULL_AREA_DO_NOT_SUM"
    gpkg = output / "catchments.gpkg"
    for layer, geom, items in (
        ("full_catchments", "Unknown", polygons),
        ("mainstream_paths", "LineString", paths),
        ("original_outlets", "Point", original),
        ("snapped_outlets", "Point", snapped),
        ("centroids", "Point", centres),
    ):
        save_layer(gpkg, layer, geom, items.items(), crs)
    write_table(output / "characteristics.csv", RECORD_FIELDS, rows)
    write_diagnostics(output, crs, refs, qa_provenance, ref_results, trial_results, trial_geometries)
    # An empty review template is intentionally not pre-approved.
    manifest = {
        "schema": "issue7-catchment-run-v1",
        "routing": "synthetic_precomputed" if fixture_routing else "GRASS r.watershed -s",
        "synthetic_data": fixture_routing or synthetic_data,
        "ryan_main_expected": PIN,
        "bridge_sha256": sha256(Path(__file__)),
        "optional_qa": qa_provenance,
        "qa_diagnostics_sha256": sha256(Path(__file__).with_name("qa_diagnostics.py")),
        "config": config,
        "config_sha256": config_hash,
        "outlet_csv_sha256": outlet_hash,
        "fixture_input_hashes": fixture_hashes,
        "dem_priority_high_to_low": metadata,
        "grid": grid_info,
        "outlet_transform": to_grid.definition,
        "world_transform": to_world.definition,
        "details": details,
        "nested_full_catchments": nesting,
        "versions": {
            "python": platform.python_version(),
            "grass": grass_version,
            "proj": pyproj.proj_version_str,
            "rasterio": rasterio.__version__,
            "gdal": rasterio.__gdal_version__,
            "numpy": np.__version__,
            "shapely": shapely.__version__,
            "fiona": fiona.__version__,
            "pyproj": pyproj.__version__,
        },
        "files": {
            p.relative_to(output).as_posix(): sha256(p)
            for p in sorted(output.rglob("*"))
            if p.is_file() and "grass_project" not in p.parts
        },
    }
    require(all(sha256(p) == m["sha256"] for p, m in zip(dem_paths, metadata, strict=True)), "Source DEM changed")
    require(
        all(sha256(Path(p)) == h for m in metadata for p, h in m["associated_files"].items()),
        "Source DEM associated files changed",
    )
    require(sha256(config_path) == config_hash and sha256(outlets_path) == outlet_hash, "Source config/outlets changed")
    require(all(sha256(Path(p)) == h for p, h in fixture_hashes.items()), "Synthetic routing input changed")
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    write_table(
        output / "review_template.csv",
        REVIEW_FIELDS,
        [
            {
                "catchment_id": r["catchment_id"],
                "manifest_sha256": sha256(output / "manifest.json"),
                "reviewer": "",
                "review_evidence": "",
                "region": "",
                "region_evidence": "",
            }
            for r in rows
            if r["qa_status"] == "REVIEW_REQUIRED"
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--ryan-checkout",
        type=Path,
        required=True,
        help="Approved, clean Ryan Tools checkout at pinned revision on PYTHONPATH",
    )
    parser.add_argument("--fixture-routing", action="store_true", help="Synthetic fixture ONLY; no GRASS execution")
    args = parser.parse_args()
    checkout = args.ryan_checkout.absolute()
    head = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True).strip()
    require(head == PIN, f"Unqualified Ryan Tools revision {head}; expected {PIN}")
    require(
        not subprocess.check_output(
            ["git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=no"], text=True
        ).strip(),
        "Ryan checkout has modified tracked files",
    )
    import ryan_library

    require(
        Path(ryan_library.__file__).resolve().is_relative_to(checkout.resolve()),
        "Imported Ryan Tools does not come from verified checkout",
    )
    run(args.config, args.output, args.fixture_routing)
    print(f"Review candidate: {args.output}; not engineering-approved", file=sys.stderr)


if __name__ == "__main__":
    main()
