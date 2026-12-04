"""Run with QGIS Python, not the separate Ryan Tools environment; synthetic precomputed or native GRASS fixture."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from qgis.core import (
    Qgis,
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsPointXY,
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
)


def close(actual, expected, tol):
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=tol):
        raise AssertionError(f"{actual} != {expected} +/- {tol}")


def check(run: Path, grass_oracle: Path | None = None) -> dict:
    """Reopen GPKG and raster with actual QGIS providers; check independent analytic fixture."""

    def layer(name):
        result = QgsVectorLayer(f"{run / 'catchments.gpkg'}|layername={name}", name, "ogr")
        assert result.isValid()
        assert result.crs().authid() == "EPSG:32750"
        return {f["catchment_id"]: f.geometry() for f in result.getFeatures()}

    basins, lines, outlets, centroids = (
        layer(n)
        for n in (
            "full_catchments",
            "mainstream_paths",
            "snapped_outlets",
            "centroids",
        )
    )
    raw = QgsRasterLayer(str(run / "terrain/analysis_dem.tif"), "raw")
    rank = QgsRasterLayer(str(run / "terrain/terrain_source_index.tif"), "rank")
    assert raw.isValid() and rank.isValid()
    transform = QgsCoordinateTransform(raw.crs(), QgsCoordinateReferenceSystem("EPSG:4326"), QgsProject.instance())
    diag = {}
    d = math.sqrt(200)
    expected = {
        "DOWN": (
            600,
            20 + 2 * d,
            (20 + 6 * d) * 2 / (20 + 2 * d) ** 2,
            500000 + 250 / 6,
            7600100 - 260 / 6,
            [100, 101, 102, 103, 104],
        ),
        "UP": (400, 2 * d, 1 / d, 500040, 7600065, [102, 103, 104]),
    }

    nested_area = 400
    fallback_xy = (500055, 7600065)
    fallback_rank = 2
    routing = "synthetic precomputed; GRASS not executed"
    if grass_oracle is not None:
        receipt = json.loads(grass_oracle.read_text(encoding="utf-8"))
        assert type(receipt["synthetic_data"]) is bool and receipt["routing"] == "GRASS r.watershed -s"
        with (run / "manifest.json").open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == receipt["manifest_sha256"]
        expected = {}
        for key, item in receipt["catchments"].items():
            with (run / f"profile-{key}.csv").open(newline="", encoding="utf-8") as stream:
                heights = [float(row["elevation_m"]) for row in csv.DictReader(stream)]
            assert len(heights) == item["profile_samples"]
            expected[key] = (item["area_m2"], item["length_m"], item["eas_m_per_m"], *item["centroid_xy_m"], heights)
        nested_area = receipt["catchments"]["UP"]["area_m2"]
        fallback_xy = receipt.get("source_probe_xy_m", (500295, 7600225))
        fallback_rank = receipt.get("source_probe_rank", 2 if receipt["conditioned"] else 1)
        routing = "Actual GRASS r.watershed -s, " + (
            "synthetic terrain" if receipt["synthetic_data"] else "public reference terrain"
        )
    with (run / "characteristics.csv").open(newline="", encoding="utf-8") as f:
        rows = {r["catchment_id"]: r for r in csv.DictReader(f)}
    assert set(basins) == set(lines) == set(rows) == set(expected)
    for key, (area, length, slope, cx, cy, heights) in expected.items():
        geom, line = basins[key], lines[key]
        assert geom.isGeosValid()
        close(geom.area(), area, 1e-6)
        close(line.length(), length, 1e-7)
        close(geom.centroid().asPoint().x(), cx, 1e-7)
        close(geom.centroid().asPoint().y(), cy, 1e-7)
        close(centroids[key].asPoint().x(), cx, 1e-7)
        close(centroids[key].asPoint().y(), cy, 1e-7)
        vertices = list(line.vertices())
        first = QgsPointXY(vertices[0].x(), vertices[0].y())
        assert first == outlets[key].asPoint()
        assert len(vertices) == len(heights)
        integral, distance = 0.0, 0.0
        samples = []
        for p, height in zip(vertices, heights, strict=True):
            z, ok = raw.dataProvider().sample(QgsPointXY(p.x(), p.y()), 1)
            assert ok
            close(z, height, 1e-6)
            samples.append(z)
        for i in range(1, len(vertices)):
            step = vertices[i].distance(vertices[i - 1])
            integral += step * (samples[i] + samples[i - 1] - 2 * samples[0]) / 2
            distance += step
        close(2 * integral / distance**2, slope, 1e-10)
        close(float(rows[key]["eas_m_per_m"]), slope, 1e-10)
        for prefix, point in (("outlet", first), ("centroid", geom.centroid().asPoint())):
            world = transform.transform(point)
            close(world.x(), float(rows[key][f"{prefix}_lon_deg"]), 1e-8)
            close(world.y(), float(rows[key][f"{prefix}_lat_deg"]), 1e-8)
        diag[key] = {
            "area_m2": geom.area(),
            "length_m": line.length(),
            "eas_m_per_m": 2 * integral / distance**2,
            "centroid_xy": [cx, cy],
            "heights_m": samples,
        }
    close(basins["DOWN"].intersection(basins["UP"]).area(), nested_area, 1e-6)
    value, ok = rank.dataProvider().sample(QgsPointXY(*fallback_xy), 1)
    assert ok and value == fallback_rank
    return {
        "qgis": Qgis.QGIS_VERSION,
        "checks": diag,
        "nested_intersection_m2": nested_area,
        "fallback_cell_source": value,
        "routing": routing,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--grass-oracle", type=Path, help="Native synthetic replay QA/oracle.json")
    args = parser.parse_args()
    QgsApplication.setPrefixPath("/usr", True)  # Linux; use configured QGIS prefix on Windows.
    app = QgsApplication([], False)
    app.initQgis()
    print(json.dumps(check(args.run, args.grass_oracle), indent=2), flush=True)
    app.exitQgis()
