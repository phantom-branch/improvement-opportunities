"""Optional offline comparison using pinned Ryan Tools and its original public fixtures."""

from __future__ import annotations

import sys
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path

from improvement_opportunities.rainfall_inputs import Event, IFDContext, Location, Receipt, read_arr_bom_point

# Independently transcribed north-west native ASCII tokens, before running
# the adapter. Exact numerical equality expected for these selected cells only.
CASES = (
    (
        60,
        1,
        "catchment_depth_60min_01000aep.txt.asc",
        "1591a5b1a47098312f1cff51d46e8a6facc086e93a5b1d0242f3368415845870",
        74.0,
    ),
    (
        120,
        1,
        "catchment_depth_120min_01000aep.txt.asc",
        "7253d0d1bc7da7e13700fdfac177c078cb61be6e127a6c1c2f737d44e29b3d6d",
        94.1,
    ),
    (
        60,
        10,
        "catchment_depth_60min_10000aep.txt.asc",
        "d2996b5dd0b1e6932a4f34696c6fc69c412719748b612c6c623d693e61d0dd37",
        49.1,
    ),
)


def replay(root: Path, output: Path) -> None:
    location = Location(-29.4875, 152.5875, "EPSG:4283", "point")
    context = IFDContext(
        "BoM2016", "AllIFDDatasets/BoM IFD Depths", "2016", "2026v1", "mm", "1961-1990", False, "point", location
    )
    path = root / "arr-native-centres" / "r00_c00.json"
    receipt = Receipt(
        "IFD",
        context.source_key,
        "2016",
        "2026v1",
        "https://data.arr-software.org/?lat_coord=-29.4875&lon_coord=152.5875&type=json&AllIFDDatasets=1",
        "BoM design rainfall © Commonwealth of Australia 2016, Bureau of Meteorology; ARR © Commonwealth of Australia (Geoscience Australia); CC BY 4.0",
        location,
        date(2026, 12, 1),
        date(2026, 12, 1),
        "bf0e357cbdd4195a9cc65235f728c5f65a2c1990b7910d154e704055faaf1bc9",
        "ryan-tools@575409ad2a3f0be69ebdd052b54b8fd4aeec2480",
        (
            "Original published test-data capture; UTC recorded 2026-12-01T06:19:30Z",
            "Scalar ARR datum unconfirmed; provisional untransformed GDA94 numeric coordinates",
            "Provider metadata identifies native depths in mm; not adjusted by ARF or climate",
            "Test-data commit b7fca6986abb870564452c6ed8f886461e2e8a10",
        ),
        "mm",
        False,
    )
    events = tuple(Event(duration, aep, "AEP_percent") for duration, aep, *_ in CASES)
    result = read_arr_bom_point(
        path, receipt, context, events, as_of=date(2026, 12, 3), max_age_days=30, reference_only=True
    )
    for row, (_, _, name, digest, expected) in zip(result.rows, CASES, strict=True):
        original = (root / "bom2016" / name).read_bytes()
        assert sha256(original).hexdigest() == digest
        lines = original.decode("ascii").splitlines()
        # Inspect original header, no new raster reader or spatial algorithm.
        assert lines[:6] == [
            "ncols         6",
            "nrows         6",
            "xllcorner     152.575",
            "yllcorner     -29.625",
            "cellsize      0.025",
            "NODATA_value  -9999",
        ]
        assert float(lines[6].split()[0]) == expected
        assert row.depth_mm == expected
        print(f"{row.event.duration_min} min / {row.event.frequency:g}%: ARR {row.depth_mm:g} mm, BoM {expected:g} mm")
    # Negative provider tests with actual reader, not mocks: corrupt the
    # source schema, coordinates and event coverage; rehash so the parser
    # rather than checksum gate has to reject it. Use temporary files only.
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        for raw, label in (
            (b'{"datahub_version":"2026v1","input_data":{},"layers":{}}', "missing coordinates"),
            (
                b'{"datahub_version":"2026v1","input_data":{"Latitude":-29.4875,"Longitude":152.5875},"layers":{}}',
                "missing table",
            ),
            (
                b'{"datahub_version":"2026v1","input_data":{"Latitude":-29.4,"Longitude":152.5875},"layers":{}}',
                "wrong coordinates",
            ),
            (
                b'{"datahub_version":"2026v1","input_data":{"Latitude":-29.4875,"Longitude":152.5875},"layers":{"AllIFDDatasets":{"BoM IFD Depths":{"index":[60],"columns":[1],"data":[[]]}}}}',
                "malformed table",
            ),
        ):
            bad = Path(td) / "bad.json"
            bad.write_bytes(raw)
            try:
                read_arr_bom_point(
                    bad,
                    replace(receipt, raw_sha256=sha256(raw).hexdigest()),
                    context,
                    events,
                    as_of=date(2026, 12, 3),
                    max_age_days=30,
                    reference_only=True,
                )
            except ValueError:
                print(f"Rejected: {label}")
            else:
                raise AssertionError(f"Accepted invalid provider response: {label}")
    print(f"Manifest SHA-256: {result.write_manifest(output)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python replay_native_reference.py <retained-fixture-directory> <new-manifest.json>")
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
