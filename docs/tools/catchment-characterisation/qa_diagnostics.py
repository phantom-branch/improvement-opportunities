"""Optional native review diagnostics; never select a reporting outlet or constrain routing."""

import json
import math
from dataclasses import asdict
from pathlib import Path

import fiona
import pyproj
import shapely
from ryan_library.orchestrators.tuflow.initialiser.catchments import delineate_outlet_catchments
from shapely.geometry import Point, mapping, shape

from improvement_opportunities.catchment_characterisation import comparison, safe_id, sha256, write_table
from improvement_opportunities.catchment_characterisation.comparison import compare_areas, exceeds_review_limits

AREA_FIELDS = (
    "reference_area_m2",
    "derived_area_m2",
    "intersection_m2",
    "union_m2",
    "extra_m2",
    "missed_m2",
    "symmetric_difference_m2",
    "area_difference_pct",
    "iou",
)
REFERENCE_FIELDS = (
    "catchment_id",
    "comparison_status",
    "physical_acceptance",
    *AREA_FIELDS,
    "original_distance_to_reference_m",
    "snapped_distance_to_reference_m",
    "reason",
)
SNAP_FIELDS = (
    "catchment_id",
    "radius_m",
    "is_primary_radius",
    "trial_status",
    "physical_acceptance",
    "row",
    "col",
    "snapped_e_m",
    "snapped_n_m",
    "shift_m",
    "cell_count",
    "area_m2",
    "baseline_area_m2",
    "area_difference_pct",
    "iou",
    "comparison_status",
    "reason",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, name, *, maximum=None):
    require(type(value) in (float, int), f"{name} must be a JSON number")
    require(math.isfinite(value) and value >= 0 and (maximum is None or value <= maximum), f"Invalid {name}")
    return float(value)


def settings(value, fields, name):
    require(isinstance(value, dict) and set(value) == set(fields), f"{name}: expected exactly {', '.join(fields)}")
    return value


def text(value, name):
    require(isinstance(value, str) and bool(value.strip()), f"{name}: nonempty evidence/text required")
    return value


def limits(config):
    return {
        "max_abs_area_difference_pct": number(config["max_abs_area_difference_pct"], "max_abs_area_difference_pct"),
        "min_iou": number(config["min_iou"], "min_iou", maximum=1),
    }


def _snapshot(path):
    require(path.is_file() and path.suffix.lower() == ".gpkg", "Reference must be a local GeoPackage snapshot")
    require(
        not any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal")),
        "Reference GeoPackage must be a closed, consistent snapshot (no SQLite journal/WAL)",
    )
    return sha256(path)


def prepare(config, base, crs, outlet_ids, primary_radius):
    """Read reference polygons before routing, but do not expose them to the routing API."""
    ref_config = config.get("reference_comparison")
    snap_config = config.get("snap_sensitivity")
    refs, provenance, radii = {}, {}, []
    ref_limits, snap_limits = None, None
    if "reference_comparison" in config:
        ref_config = settings(
            ref_config,
            ("path", "layer", "id_field", "source", "max_abs_area_difference_pct", "min_iou"),
            "reference_comparison",
        )
        ref_limits = limits(ref_config)
        path = (base / text(ref_config["path"], "reference path")).absolute()
        layer = text(ref_config["layer"], "reference layer")
        field = text(ref_config["id_field"], "reference ID field")
        source = text(ref_config["source"], "reference source")
        digest = _snapshot(path)
        require(layer in fiona.listlayers(path), "Reference layer not found")
        with fiona.open(path, layer=layer) as dataset:
            require(
                bool(dataset.crs_wkt) and pyproj.CRS.from_wkt(dataset.crs_wkt) == crs,
                "Reference CRS must match analysis projected metre CRS; prepare reviewed transform separately",
            )
            require(field in dataset.schema["properties"], "Reference ID field not found")
            for feature in dataset:
                value = feature["properties"][field]
                require(isinstance(value, str), "Reference IDs must be text")
                key = safe_id(value)
                require(key in outlet_ids, f"Reference ID {key} not in reporting outlets")
                require(key not in refs, f"Duplicate reference ID {key}; supply one reviewed full polygon per outlet")
                require(feature["geometry"] is not None, f"Null reference geometry: {key}")
                geom = shape(feature["geometry"])
                require(
                    geom.geom_type in ("Polygon", "MultiPolygon")
                    and not geom.has_z
                    and geom.is_valid
                    and not geom.is_empty
                    and math.isfinite(geom.area)
                    and geom.area > 0,
                    f"Invalid 2D reference polygon: {key}",
                )
                refs[key] = geom
        require(refs, "Reference layer contains no polygons")
        require(_snapshot(path) == digest, "Reference changed during read")
        provenance["reference"] = {
            "path": str(path),
            "layer": layer,
            "id_field": field,
            "source": source,
            "sha256": digest,
            "crs_wkt": crs.to_wkt(),
            "review_limits": ref_limits,
            "reference_ids": sorted(refs),
        }
    if "snap_sensitivity" in config:
        snap_config = settings(
            snap_config, ("radii_m", "evidence", "max_abs_area_difference_pct", "min_iou"), "snap_sensitivity"
        )
        snap_limits = limits(snap_config)
        evidence = text(snap_config["evidence"], "snap diagnostic evidence")
        values = snap_config["radii_m"]
        require(isinstance(values, list) and 1 <= len(values) <= 8, "Specify 1-8 diagnostic snap radii")
        radii = [number(value, "radius_m") for value in values]
        require(len(set(radii)) == len(radii), "Duplicate diagnostic snap radii")
        require(any(radius != primary_radius for radius in radii), "At least one radius must differ from primary")
        radii = sorted(set(radii) | {primary_radius})
        provenance["snap"] = {
            "radii_m": radii,
            "primary_radius_m": primary_radius,
            "evidence": evidence,
            "review_limits": snap_limits,
            "selection": "Ryan point API; trial radii only; not exhaustive candidate enumeration",
        }
    return refs, provenance, ref_limits, radii, snap_limits


def _compare(reference, derived):
    # GEOS intersection, all values from the same projected metre CRS. Small
    # floating overshoots are explicitly bounded, not silent topology repair.
    intersection = reference.intersection(derived).area
    smaller = min(reference.area, derived.area)
    if intersection > smaller and math.isclose(intersection, smaller, rel_tol=1e-12, abs_tol=1e-8):
        intersection = smaller
    return compare_areas(reference.area, derived.area, intersection)


def reference_row(key, point, snap, primary, refs, review_limits):
    """Optional post-delineation comparison; results remain engineering-unverified."""
    row = {"catchment_id": key, "physical_acceptance": "UNVERIFIED"}
    warnings = []
    ref = refs.get(key)
    if ref is None:
        row.update(comparison_status="NO_REFERENCE", reason="No supplied reference for this outlet")
        return row, ["REFERENCE_NOT_PROVIDED"]
    row["reference_area_m2"] = ref.area
    row["original_distance_to_reference_m"] = point.distance(ref)
    if primary is None:
        row.update(comparison_status="BASELINE_UNAVAILABLE", reason="Primary extraction did not return geometry")
        return row, ["REFERENCE_COMPARISON_UNAVAILABLE"]
    row["snapped_distance_to_reference_m"] = snap.distance(ref)
    try:
        result = _compare(ref, primary)
        row.update(asdict(result))
        if exceeds_review_limits(result, **review_limits):
            warnings.append("REFERENCE_AREA_OR_OVERLAP_REVIEW")
        if not ref.covers(point) or not ref.covers(snap):
            warnings.append("OUTLET_OUTSIDE_REFERENCE_REVIEW")
        row["comparison_status"] = "DISCREPANCY_REVIEW" if warnings else "WITHIN_DECLARED_LIMITS"
    except (ValueError, shapely.errors.GEOSException) as exc:
        row.update(comparison_status="COMPARISON_FAILED", reason=str(exc))
        warnings.append("REFERENCE_COMPARISON_UNAVAILABLE")
    return row, warnings


def _area_trial(point, grid, directions, raw, accumulation, valid, radius):
    """Use strict maintained point API, no second delineation or alternative path algorithm."""
    (full,) = delineate_outlet_catchments(
        directions,
        raw,
        accumulation,
        [point],
        transform=grid.transform,
        valid_cells=valid,
        snap_distance_m=radius,
        allow_partial=False,
    )
    require(full.status == "complete", "Incomplete diagnostic basin")
    row, col = full.outlet
    x, y = grid.transform * (col + 0.5, row + 0.5)
    snap = Point(x, y)
    shift = point.distance(snap)
    require(shift <= radius + 1e-8, "Diagnostic actual shift exceeds radius")
    cell_area = abs(grid.transform.a * grid.transform.e)
    count = round(full.area_m2 / cell_area)
    require(
        count > 0
        and math.isclose(full.area_m2, count * cell_area, rel_tol=1e-9, abs_tol=1e-6)
        and math.isclose(full.polygon.area, full.area_m2, rel_tol=1e-9, abs_tol=1e-6)
        and math.isclose(float(accumulation[row, col]), count, rel_tol=0, abs_tol=1e-6),
        "Diagnostic positive accumulation / full area mismatch",
    )
    return full.polygon, snap, (row, col), count


def snap_rows(
    key, point, grid, directions, raw, accumulation, valid, radii, primary_radius, primary, detail, review_limits
):
    """Compare requested radius scenarios to the fixed primary; never adopt a trial."""
    rows, geometries, warnings = [], [], []
    distinct_cells = set()
    if primary is None:
        warnings.append("SNAP_PRIMARY_AREA_UNAVAILABLE")
    for radius in radii:
        row = {
            "catchment_id": key,
            "radius_m": radius,
            "is_primary_radius": radius == primary_radius,
            "physical_acceptance": "UNVERIFIED",
        }
        if primary is not None:
            row["baseline_area_m2"] = primary.area
        try:
            if radius == primary_radius and primary is not None:
                geom, snap = primary, Point(*detail["snapped_xy_m"])
                cell, count = tuple(detail["snapped_cell_row_col"]), detail["cell_count"]
            else:
                geom, snap, cell, count = _area_trial(point, grid, directions, raw, accumulation, valid, radius)
            distinct_cells.add(cell)
            row.update(
                trial_status="COMPLETE_AREA_ONLY",
                row=cell[0],
                col=cell[1],
                snapped_e_m=snap.x,
                snapped_n_m=snap.y,
                shift_m=point.distance(snap),
                cell_count=count,
                area_m2=geom.area,
            )
            geometries.append((key, radius, geom, snap))
        except (ValueError, RuntimeError, shapely.errors.GEOSException) as exc:
            row.update(trial_status="BLOCKED", comparison_status="UNAVAILABLE", reason=str(exc))
            if "SNAP_TRIAL_BLOCKED_REVIEW" not in warnings:
                warnings.append("SNAP_TRIAL_BLOCKED_REVIEW")
            rows.append(row)
            continue
        if primary is not None:
            try:
                comparison = _compare(primary, geom)
                row.update(area_difference_pct=comparison.area_difference_pct, iou=comparison.iou)
                if exceeds_review_limits(comparison, **review_limits):
                    row["comparison_status"] = "DISCREPANCY_REVIEW"
                    if "SNAP_AREA_OR_OVERLAP_REVIEW" not in warnings:
                        warnings.append("SNAP_AREA_OR_OVERLAP_REVIEW")
                else:
                    row["comparison_status"] = "WITHIN_DECLARED_LIMITS"
            except (ValueError, shapely.errors.GEOSException) as exc:
                row.update(comparison_status="COMPARISON_FAILED", reason=str(exc))
                if "SNAP_COMPARISON_UNAVAILABLE" not in warnings:
                    warnings.append("SNAP_COMPARISON_UNAVAILABLE")
        else:
            row["comparison_status"] = "BASELINE_UNAVAILABLE"
        rows.append(row)
    if len(distinct_cells) > 1:
        warnings.append("SNAP_DISTINCT_CELLS_REVIEW")
    return rows, geometries, warnings


def write_diagnostics(output, crs, refs, provenance, ref_rows, trial_rows, geometries):
    """Keep trial geometries in a separate diagnostic GPKG; manifest hashes seal all evidence."""
    if not provenance:
        return
    if "reference" in provenance:
        write_table(
            output / "reference_comparison.csv",
            REFERENCE_FIELDS,
            [{k: str(v) for k, v in row.items()} for row in ref_rows],
        )
        source = provenance["reference"]
        require(_snapshot(Path(source["path"])) == source["sha256"], "Reference changed during run")
    if "snap" in provenance:
        write_table(
            output / "snap_sensitivity.csv", SNAP_FIELDS, [{k: str(v) for k, v in row.items()} for row in trial_rows]
        )
    gpkg = output / "qa_review.gpkg"
    if refs:
        with fiona.open(
            gpkg,
            "w",
            driver="GPKG",
            layer="reference_polygons",
            crs_wkt=crs.to_wkt(),
            schema={"geometry": "Unknown", "properties": {"catchment_id": "str"}},
        ) as sink:
            for key, geom in refs.items():
                sink.write({"geometry": mapping(geom), "properties": {"catchment_id": key}})
    if geometries:
        for layer, geom_type, index in (("trial_basins", "Unknown", 2), ("trial_outlets", "Point", 3)):
            with fiona.open(
                gpkg,
                "w",
                driver="GPKG",
                layer=layer,
                crs_wkt=crs.to_wkt(),
                schema={"geometry": geom_type, "properties": {"catchment_id": "str", "radius_m": "float"}},
            ) as sink:
                for item in geometries:
                    sink.write(
                        {"geometry": mapping(item[index]), "properties": {"catchment_id": item[0], "radius_m": item[1]}}
                    )
    (output / "qa_diagnostics.json").write_text(
        json.dumps(
            {
                "physical_acceptance": "UNVERIFIED",
                "provenance": provenance,
                "comparison_module_sha256": sha256(Path(comparison.__file__)),
            },
            indent=2,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )
