"""Public reference facts and actual GIS-reader replay, entirely offline.

The raster/geometry are deliberately synthetic and temporary. The public JSON
contains numerical transcriptions only; no archive or station response.
"""

from __future__ import annotations

import json
from datetime import date
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

from improvement_opportunities.rainfall_inputs import Event, Location, Receipt
from improvement_opportunities.rainfall_inputs.climatology import (
    MARContext,
    qualify_point_mar,
    read_mar_catchment,
)
from improvement_opportunities.rainfall_inputs.legacy_arr87 import ARR87Curve, qualify_arr87_curves

AS_OF = date(2026, 12, 3)
REFERENCE = Path(__file__).with_name("legacy-climatology-reference.json")


def replay_public() -> None:
    data = json.loads(REFERENCE.read_bytes())
    raw_hash = sha256(REFERENCE.read_bytes()).hexdigest()
    legacy = data["arr87"]
    loc = Location(legacy["sampled_latitude"], legacy["sampled_longitude"], "EPSG:4283", "point")
    r = Receipt(
        "ARR1987_polynomial",
        "BoM ARR87 coefficients",
        "ARR1987",
        "unversioned",
        legacy["source"],
        data["licence"],
        loc,
        None,
        AS_OF,
        raw_hash,
        "transcribed public worked example",
        ("Datum convention assumed only; not a retained source response.",),
        "ln(mm/h) coefficients A-G; ln(hours)",
        False,
    )
    event = Event(legacy["duration_min"], legacy["ari_year"], "ARI_year")
    result = qualify_arr87_curves(
        [ARR87Curve(legacy["ari_year"], tuple(legacy["coefficients_A_to_G"]))],
        r,
        REFERENCE,
        requested=loc,
        events=[event],
        required_provider_version="unversioned",
        as_of=AS_OF,
        max_age_days=0,
        reference_only=True,
    )
    intensity = result.rows[0].intensity_mm_per_hour
    assert abs(intensity - legacy["published_intensity_mm_per_hour"]) < 5e-10
    assert round(intensity) == legacy["published_rounded_intensity_mm_per_hour"]
    assert result.status == "reference_only"

    mar = data["mar"]
    loc = Location(mar["latitude"], mar["longitude"], "EPSG:4283", "point")
    ctx = MARContext(
        "BoM annual mean rainfall",
        "available record 1898-2020",
        "unversioned",
        "mm",
        mar["record_first_year"],
        mar["record_last_year"],
        "station_available_record",
        "station",
        loc,
        mar["station_id"],
    )
    r = Receipt(
        "MAR",
        ctx.source_key,
        ctx.data_version,
        ctx.provider_version,
        mar["source"],
        data["licence"],
        loc,
        None,
        AS_OF,
        raw_hash,
        "transcribed BoM station display",
        ("Station datum unconfirmed, years equivalent not complete calendar years.",),
        ctx.source_unit,
        False,
    )
    station = qualify_point_mar(
        mar["published_annual_mean_mm"],
        r,
        REFERENCE,
        actual=ctx,
        required=ctx,
        as_of=AS_OF,
        max_age_days=0,
        station_years_equivalent=mar["years_equivalent"],
        reference_only=True,
    )
    # Independent published Annual column, not the sum of rounded monthly means.
    assert station.mean_annual_rainfall_mm_per_year == 236.4
    assert round(sum(mar["monthly_means_mm"]), 1) == 236.5
    assert station.station_years_equivalent == 116 and station.status == "reference_only"
    print(f"PASS public ARR87 6 min 100-year: {intensity:.9f} mm/h; displayed 182; reference-only")
    print("PASS station 012046: 236.4 mm/year (published Annual; monthly displayed sum 236.5), reference-only")
    print(f"Transcription SHA-256: {raw_hash}")


def replay_grid() -> None:
    np = import_module("numpy")
    rio = import_module("rasterio")
    fiona = import_module("fiona")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        grid = root / "mean.tif"
        geometry = root / "catchment.gpkg"
        bad_grid = root / "missing.tif"
        outside = root / "outside.gpkg"

        # Two 0.05 degree cells in one latitude strip. Catchment includes all
        # of the first and half of the second. Southern row outside catchment
        # is NoData. Independent analytic weights ratio 2:1, mean 200.
        def write_grid(path: Path, second: float, crs: str = "EPSG:4283") -> None:
            with rio.open(
                path,
                "w",
                driver="GTiff",
                width=2,
                height=2,
                count=1,
                dtype="float64",
                crs=crs,
                transform=rio.transform.from_origin(120, -30, 0.05, 0.05),
                nodata=-9999,
            ) as ds:
                ds.write(np.array([[100, second], [-9999, -9999]], dtype="float64"), 1)

        def write_geometry(path: Path, east: float) -> None:
            with fiona.open(
                path,
                "w",
                driver="GPKG",
                layer="catchment",
                crs="EPSG:4283",
                schema={"geometry": "Polygon", "properties": {"id": "int"}},
            ) as ds:
                ds.write(
                    {
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": [[(120, -30), (120, -30.05), (east, -30.05), (east, -30), (120, -30)]],
                        },
                        "properties": {"id": 1},
                    }
                )

        write_grid(grid, 400)
        write_grid(bad_grid, -9999)
        write_geometry(geometry, 120.075)
        write_geometry(outside, 120.125)

        def run(raster: Path, polygon: Path) -> float:
            site = Location(-30.025, 120.0375, "EPSG:4283", "catchment", sha256(polygon.read_bytes()).hexdigest())
            ctx = MARContext(
                "synthetic annual mean",
                "1991-2020",
                "synthetic-v1",
                "mm/year",
                1991,
                2020,
                "fixed_calendar_years",
                "catchment_mean",
                site,
                geometry_layer="catchment",
            )
            r = Receipt(
                "MAR",
                ctx.source_key,
                ctx.data_version,
                ctx.provider_version,
                "https://example.invalid",
                "synthetic only",
                site,
                AS_OF,
                AS_OF,
                sha256(raster.read_bytes()).hexdigest(),
                "Ryan Tools #351 pinned 575409ad + Rasterio/Fiona",
                ("synthetic unchanged native cells",),
                ctx.source_unit,
                True,
            )
            result = read_mar_catchment(
                raster,
                polygon,
                r,
                actual=ctx,
                required=ctx,
                as_of=AS_OF,
                max_age_days=0,
                reference_only=True,
            )
            assert result.catchment_area_m2 is not None and result.covered_area_m2 is not None
            assert abs(result.covered_area_m2 / result.catchment_area_m2 - 1) < 1e-6
            return result.mean_annual_rainfall_mm_per_year

        mean = run(grid, geometry)
        assert abs(mean - 200) < 1e-6
        wrong_crs = root / "wrong-crs.tif"
        write_grid(wrong_crs, 400, "EPSG:4326")
        scaled = root / "scaled.tif"
        write_grid(scaled, 400)
        with rio.open(scaled, "r+") as dataset:
            dataset.scales = (0.1,)
        wrong_unit = root / "wrong-unit.tif"
        write_grid(wrong_unit, 400)
        with rio.open(wrong_unit, "r+") as dataset:
            dataset.set_band_unit(1, "mm/h")
        for raster, polygon, expected in (
            (bad_grid, geometry, "NoData"),
            (grid, outside, "cover the entire catchment"),
            (wrong_crs, geometry, "CRS differs"),
            (scaled, geometry, "scale or offset"),
            (wrong_unit, geometry, "units differ"),
        ):
            try:
                run(raster, polygon)
            except ValueError as exc:
                assert expected in str(exc), str(exc)
                print(f"PASS rejected {expected}")
            else:
                raise AssertionError(f"Accepted invalid {expected}")
        print(f"PASS actual raster + ellipsoidal catchment weights: {mean:.9f} mm/year vs analytic 200")
        print(f"GIS libraries: Rasterio {rio.__version__}; Fiona {fiona.__version__}; NumPy {np.__version__}")


if __name__ == "__main__":
    replay_public()
    replay_grid()
