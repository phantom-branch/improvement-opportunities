"""Independently reopen optional QA outputs with native QGIS providers."""

import argparse
import csv
import json
import math
from pathlib import Path

from qgis.core import Qgis, QgsApplication, QgsVectorLayer


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-7), (a, b)


def check(run: Path) -> dict:
    def read(name):
        with (run / name).open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def layer(file, name, keys):
        vector = QgsVectorLayer(f"{run / file}|layername={name}", name, "ogr")
        assert vector.isValid()
        assert vector.crs().isValid() and vector.crs().isGeographic() is False
        result = {}
        for feature in vector.getFeatures():
            geom = feature.geometry()
            assert geom.isGeosValid()
            result[tuple(feature[k] for k in keys)] = geom
        assert len(result) == vector.featureCount()
        return result, vector.crs()

    primary, crs = layer("catchments.gpkg", "full_catchments", ["catchment_id"])
    original, _ = layer("catchments.gpkg", "original_outlets", ["catchment_id"])
    snapped, _ = layer("catchments.gpkg", "snapped_outlets", ["catchment_id"])
    receipt = {"qgis": Qgis.QGIS_VERSION, "reference_rows": 0, "trial_rows": 0}

    def compare(ref, derived, row):
        shared = ref.intersection(derived).area()
        total = ref.combine(derived).area()
        close(float(row["area_difference_pct"]), 100 * (derived.area() / ref.area() - 1))
        close(float(row["iou"]), shared / total)
        return shared, total

    if (run / "reference_comparison.csv").exists():
        refs, ref_crs = layer("qa_review.gpkg", "reference_polygons", ["catchment_id"])
        assert ref_crs == crs
        for row in read("reference_comparison.csv"):
            key = (row["catchment_id"],)
            if row["comparison_status"] == "NO_REFERENCE":
                assert key not in refs
                continue
            ref = refs[key]
            close(ref.area(), float(row["reference_area_m2"]))
            close(ref.distance(original[key]), float(row["original_distance_to_reference_m"]))
            if row["comparison_status"] == "BASELINE_UNAVAILABLE":
                assert not row["derived_area_m2"]
                continue
            assert row["comparison_status"] in ("DISCREPANCY_REVIEW", "WITHIN_DECLARED_LIMITS")
            shared, total = compare(ref, primary[key], row)
            close(float(row["intersection_m2"]), shared)
            close(float(row["union_m2"]), total)
            close(float(row["extra_m2"]), primary[key].difference(ref).area())
            close(float(row["missed_m2"]), ref.difference(primary[key]).area())
            close(float(row["symmetric_difference_m2"]), primary[key].symDifference(ref).area())
            close(float(row["snapped_distance_to_reference_m"]), ref.distance(snapped[key]))
            receipt["reference_rows"] += 1
    if (run / "snap_sensitivity.csv").exists():
        rows = read("snap_sensitivity.csv")
        complete = [r for r in rows if r["trial_status"] == "COMPLETE_AREA_ONLY"]
        if complete:
            basins, trial_crs = layer("qa_review.gpkg", "trial_basins", ["catchment_id", "radius_m"])
            points, point_crs = layer("qa_review.gpkg", "trial_outlets", ["catchment_id", "radius_m"])
            assert trial_crs == point_crs == crs
            assert set(basins) == set(points) == {(r["catchment_id"], float(r["radius_m"])) for r in complete}
            for row in complete:
                primary_key = (row["catchment_id"],)
                key = (*primary_key, float(row["radius_m"]))
                geom, point = basins[key], points[key]
                close(geom.area(), float(row["area_m2"]))
                close(point.asPoint().x(), float(row["snapped_e_m"]))
                close(point.asPoint().y(), float(row["snapped_n_m"]))
                close(original[primary_key].distance(point), float(row["shift_m"]))
                assert float(row["shift_m"]) <= key[1] + 1e-8
                if row["comparison_status"] != "BASELINE_UNAVAILABLE":
                    compare(primary[primary_key], geom, row)
                assert row["physical_acceptance"] == "UNVERIFIED"
                receipt["trial_rows"] += 1
        receipt["blocked_trials"] = len(rows) - len(complete)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    QgsApplication.setPrefixPath("/usr", True)
    app = QgsApplication([], False)
    app.initQgis()
    print(json.dumps(check(args.run), indent=2), flush=True)
    app.exitQgis()
