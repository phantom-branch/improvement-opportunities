"""Offline native BoM grid replay; original public NSW files plus synthetic defects.

Requires actual Ryan #351 GIS dependencies, not standard portable CI.
"""

from __future__ import annotations

import csv
import json
import sys
from dataclasses import replace
from datetime import date
from decimal import Decimal
from hashlib import sha256
from importlib import import_module
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

from improvement_opportunities.rainfall_inputs import Event, IFDContext, Location, Receipt
from improvement_opportunities.rainfall_inputs.bom_grid import (
    PROJECTION_SHA256,
    SOURCE_KEY,
    SYSTEM,
    NativeGridRegistration,
    NativeGridResult,
    NativeGridSource,
    read_bom_catchment_grids,
)

# Independent upstream projected-area (EPSG:3577) results at the pinned
# 575409ad native-event-summary.csv, NOT results from the wrapper under test.
# Uses the original ASCII reader's float32 decoding, as in upstream evidence.
CASES = (
    (
        60,
        1,
        "catchment_depth_60min_01000aep.txt.asc",
        "1591a5b1a47098312f1cff51d46e8a6facc086e93a5b1d0242f3368415845870",
        74.30557339976518,
    ),
    (
        120,
        1,
        "catchment_depth_120min_01000aep.txt.asc",
        "7253d0d1bc7da7e13700fdfac177c078cb61be6e127a6c1c2f737d44e29b3d6d",
        94.30809833489293,
    ),
    (
        60,
        10,
        "catchment_depth_60min_10000aep.txt.asc",
        "d2996b5dd0b1e6932a4f34696c6fc69c412719748b612c6c623d693e61d0dd37",
        48.88671091521203,
    ),
)
GEOMETRY_SHA = "8c377b295735cdce5c5955b3f5df459d35d9f80a19da876d6fe5ceb726e65907"
AS_OF = date(2026, 12, 3)
READER = "ryan-tools@575409ad2a3f0be69ebdd052b54b8fd4aeec2480"


def _context(location: Location) -> IFDContext:
    return IFDContext(
        "BoM2016", SOURCE_KEY, "2016", SYSTEM, "mm", "1961-1990", False, "catchment_mean_point_depth", location
    )


def _source(event: Event, path: Path, location: Location, digest: str, *, synthetic: bool) -> NativeGridSource:
    receipt = Receipt(
        "IFD",
        SOURCE_KEY,
        "2016",
        SYSTEM,
        "https://www.bom.gov.au/water/designRainfalls/revised-ifd/",
        "Synthetic values only" if synthetic else "© Commonwealth of Australia 2016, Bureau of Meteorology; CC BY 4.0",
        location,
        None,
        AS_OF if synthetic else date(2026, 12, 1),
        digest,
        READER,
        (
            "Deliberately synthetic grid; reference-only."
            if synthetic
            else "Original BoM archive members in authorised test data b7fca698; GDA94 projection verified.",
            "No ARF, climate or winter adjustment; anchor is not a point sample.",
        ),
        "mm",
        not synthetic,
    )
    return NativeGridSource(event, path, receipt)


def public_reference(root: Path, output: Path) -> None:
    geom = root / "catchment-26775986" / "ahgf-26775986-gda94.json"
    assert sha256(geom.read_bytes()).hexdigest() == GEOMETRY_SHA
    projection = root / "bom2016" / "IFD2016_projection _epsg4283.prj"
    assert sha256(projection.read_bytes()).hexdigest() == PROJECTION_SHA256
    # Public representative anchor from the original named feature; no point
    # sampling, coordinate transformation or resampling is performed.
    loc = Location(-29.5805554645, 152.62250014900002, "EPSG:4283", "catchment", GEOMETRY_SHA)
    events = tuple(Event(d, a, "AEP_percent") for d, a, *_ in CASES)
    sources = [
        _source(event, root / "bom2016" / name, loc, digest, synthetic=False)
        for event, (_, _, name, digest, _) in zip(events, CASES, strict=True)
    ]
    result = read_bom_catchment_grids(
        sources,
        _context(loc),
        events,
        capture_id="pinned-nsw-bom2016-extent",
        projection_path=projection,
        geometry_path=geom,
        geometry_layer="ahgf-26775986-gda94",
        geometry_provenance="Original service-returned GDA94 Geofabric V3.3 HydroID 26775986, "
        "OBJECTID 1981208, 2026-12-01; © Commonwealth of Australia (BoM) 2022, CC BY 4.0; "
        "https://www.arcgis.com/home/item.html?id=cffa074a84f042dfa910fa9049a786e0",
        as_of=AS_OF,
        max_age_days=30,
        reference_only=True,
    )
    assert result.registration == NativeGridRegistration("-29.4875", "152.5875", 6, 6, "0.025", "EPSG:4283")
    assert result.contributing_cells == 5
    assert isclose(result.catchment_area_m2, 7167168.17373, rel_tol=1e-6)
    assert isclose(result.covered_area_m2, result.catchment_area_m2, rel_tol=1e-6)
    for row, (_, _, _, _, expected) in zip(result.rows, CASES, strict=True):
        assert isclose(row.depth_mm, expected, rel_tol=1e-6)
        print(f"NSW {row.event}: {row.depth_mm:.12f} mm, independent {expected:.12f} mm")
    print(f"Area: {result.catchment_area_m2:.6f} / {result.covered_area_m2:.6f} m²; five contributing cells")
    print(f"Reference manifest SHA-256: {result.write_manifest(output)}")


def full_reference(root: Path, summary: Path) -> None:
    """Recheck the 250 exact annual-AEP members against original independent results."""
    assert (
        sha256(summary.read_bytes()).hexdigest() == "c647d61d928f6ecb77324c9a58aae779288cc7ef9710e305a97f65414e5c94b9"
    )
    members = root / "bom2016-members.json"
    assert (
        sha256(members.read_bytes()).hexdigest() == "0ccd212955d13c459fb0989deb6be4068421aa6894a849d3c726531cddf0bb57"
    )
    member_rows: list[dict[str, str]] = json.loads(members.read_bytes())["files"]
    digests = {row["name"]: row["sha256"] for row in member_rows}
    with summary.open(encoding="utf-8", newline="") as stream:
        records = tuple(csv.DictReader(stream))
    assert len(records) == 325
    loc = Location(-29.5805554645, 152.62250014900002, "EPSG:4283", "catchment", GEOMETRY_SHA)
    # Independent native filename rule: integer code = 1000 * exact annual AEP percentage.
    expected: list[float] = []
    sources: list[NativeGridSource] = []
    for record in records:
        aep = Decimal(record["aep_percent"])
        if aep not in {Decimal(x) for x in ("50", "20", "10", "5", "2", "1", "0.5", "0.2", "0.1", "0.05")}:
            continue
        duration = int(record["duration_min"])
        name = f"catchment_depth_{duration}min_{int(aep * 1000):05d}aep.txt.asc"
        ev = Event(duration, float(aep), "AEP_percent")
        sources.append(_source(ev, root / "bom2016" / name, loc, digests[name], synthetic=False))
        expected.append(float(record["independent_bom_mean_mm"]))
    events = tuple(src.event for src in sources)
    assert len(events) == len(set(events)) == 250
    result = read_bom_catchment_grids(
        sources,
        _context(loc),
        events,
        capture_id="pinned-nsw-full-annual-events",
        projection_path=root / "bom2016" / "IFD2016_projection _epsg4283.prj",
        geometry_path=root / "catchment-26775986" / "ahgf-26775986-gda94.json",
        geometry_layer="ahgf-26775986-gda94",
        geometry_provenance="Same original public Geofabric reference as three-event replay",
        as_of=AS_OF,
        max_age_days=30,
        reference_only=True,
    )
    errors = [abs(row.depth_mm - oracle) for row, oracle in zip(result.rows, expected, strict=True)]
    assert all(isclose(row.depth_mm, oracle, rel_tol=1e-6) for row, oracle in zip(result.rows, expected, strict=True))
    print(f"Full native batch: 250/250 independent annual-AEP mean comparisons, max abs error {max(errors):.12g} mm")


def synthetic_checks(projection: Path) -> None:
    fiona = import_module("fiona")
    shape = import_module("shapely.geometry")
    with TemporaryDirectory(prefix="issue9-native-grid-") as temp:
        folder = Path(temp)
        geom = folder / "polygon.gpkg"
        # One full western cell and half the eastern cell, same latitude band:
        # ellipsoid area ratio is analytically 2:1. Southern cells excluded.
        with fiona.open(
            geom,
            "w",
            driver="GPKG",
            layer="catchment",
            crs="EPSG:4283",
            schema={"geometry": "Polygon", "properties": {"id": "int"}},
        ) as collection:
            collection.write(
                {"geometry": shape.mapping(shape.box(120, -30.025, 120.0375, -30)), "properties": {"id": 1}}
            )
        loc = Location(-30.0125, 120.01875, "EPSG:4283", "catchment", sha256(geom.read_bytes()).hexdigest())
        events = (Event(60, 1, "AEP_percent"), Event(120, 1, "AEP_percent"))
        paths = tuple(folder / c[2] for c in CASES[:2])

        def write_ascii(path: Path, values: str, *, west: str = "120", cell: str = "0.025") -> None:
            path.write_text(
                f"ncols 2\nnrows 2\nxllcorner {west}\nyllcorner -30.05\ncellsize {cell}\n"
                f"NODATA_value -9999\n{values}\n-9999 -9999\n",
                encoding="ascii",
            )

        def read() -> NativeGridResult:
            srcs = [
                _source(ev, p, loc, sha256(p.read_bytes()).hexdigest(), synthetic=True)
                for ev, p in zip(events, paths, strict=True)
            ]
            return read_bom_catchment_grids(
                srcs,
                _context(loc),
                events,
                capture_id="synthetic-only",
                projection_path=projection,
                geometry_path=geom,
                geometry_layer="catchment",
                geometry_provenance="Invented rectangle: full west cell and half east cell",
                as_of=AS_OF,
                max_age_days=0,
                reference_only=True,
            )

        write_ascii(paths[0], "30 60")
        write_ascii(paths[1], "60 120")
        result = read()
        assert result.contributing_cells == 2
        assert isclose(result.rows[0].depth_mm, 40, rel_tol=1e-6)
        assert isclose(result.rows[1].depth_mm, 80, rel_tol=1e-6)
        assert isclose(result.rows[1].intensity_mm_per_hour, 40, rel_tol=1e-6)
        print("Synthetic: exact analytic 40/80 mm depth and 40/40 mm/h, southern NoData ignored")
        for values, west, cell, expected in (
            ("30 -9999", "120", "0.025", "NoData"),
            ("60 120", "120.025", "0.025", "registration"),
            ("60 120", "120.001", "0.025", "registered"),
            ("60 120", "120", "0.05", "registered"),
        ):
            write_ascii(paths[1], values, west=west, cell=cell)
            try:
                read()
            except ValueError as exc:
                assert expected in str(exc), (expected, str(exc))
                print(f"Rejected: {exc}")
            else:
                raise AssertionError(f"Accepted invalid source: {expected}")
        write_ascii(paths[1], "60 120")
        # Whole polygon moved beyond the native tile; no clipped substitute.
        other = folder / "outside.gpkg"
        with fiona.open(
            other,
            "w",
            driver="GPKG",
            layer="catchment",
            crs="EPSG:4283",
            schema={"geometry": "Polygon", "properties": {"id": "int"}},
        ) as collection:
            collection.write(
                {"geometry": shape.mapping(shape.box(120, -30.025, 120.075, -30)), "properties": {"id": 2}}
            )
        wrong = replace(loc, geometry_sha256=sha256(other.read_bytes()).hexdigest())
        try:
            read_bom_catchment_grids(
                [
                    _source(ev, p, wrong, sha256(p.read_bytes()).hexdigest(), synthetic=True)
                    for ev, p in zip(events, paths, strict=True)
                ],
                _context(wrong),
                events,
                capture_id="synthetic-outside",
                projection_path=projection,
                geometry_path=other,
                geometry_layer="catchment",
                geometry_provenance="Invented partially covered polygon",
                as_of=AS_OF,
                max_age_days=0,
                reference_only=True,
            )
        except ValueError as exc:
            assert "cover the entire catchment" in str(exc)
            print(f"Rejected: {exc}")
        else:
            raise AssertionError("Accepted incomplete catchment coverage")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit(
            "Usage: python replay_bom_catchment_grids.py <retained-fixture-root> <new-manifest.json> [pinned-upstream-summary.csv]"
        )
    root = Path(sys.argv[1])
    public_reference(root, Path(sys.argv[2]))
    synthetic_checks(root / "bom2016" / "IFD2016_projection _epsg4283.prj")
    if len(sys.argv) == 4:
        full_reference(root, Path(sys.argv[3]))
