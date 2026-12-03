"""Read-only ancillary reference checks using retained sources and the actual pinned wheel.

Expected displayed numbers are transcribed independently from the public ARR pages
and ARR Book 2 v4.2 Table 2.4.2; CSV pattern rows are compared to raw tokens.
No new service requests, no project inputs, no calibration or deployment approval.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import date
from decimal import Decimal
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from typing import Protocol, cast

from improvement_opportunities.rainfall_inputs import Event, Location, Receipt
from improvement_opportunities.rainfall_inputs.ancillary import exact_event_cell, read_arr_point_layers

AS_OF = date(2026, 12, 3)
POINT = Location(-29.573, 152.648, "EPSG:4283", "point")
PUBLIC_URL = "https://data.arr-software.org/?All=on&lat_coord=-29.573&lon_coord=152.648"
PIN = "PyTUFLOW 1.3.1 @ 0121101650fd8e931af8d09cadb23bd43f6fefbd"
FULL_HASH = "ccbcf3a9a9966ce511d753d30ea175fa21e5f23aea17df67becf1213ed5cab68"
HASHES = {
    "baseline.json": "2481b795fa075fafbbf687290608fc1b614d69a89fab158a36feffc6c6fe8284",
    "climate.json": "88c7a873dc84e369d569b6efbb839c60905b86ebb05c14b56f8e0f7073e30a42",
    "point.csv": "56a148fea729bcd7bb19cde4293814863aad9ea515a1c2984bfa8cb26acb45d4",
    "areal.csv": "43c7ce57e20f0813cf99e7f44144c4a7a55f6ae03839da1269afcf8b7c4b3541",
}
ARF_EXPECTED = (0.327, 0.241, 0.448, 0.36, 0.00096, 0.48, -0.21, 0.012, -0.0013)
AEPS = (50, 20, 10, 5, 2, 1)
RATIOS = (0.1, 0.057, 0.09, 0.166, 0.132, 0.455)
BURST_ILS = (16.3, 17.2, 14.8, 8.9, 9.6, "Use PB TP")
PATTERN_IDS = (26262, 44942, 26262, 25594, 26262, 43252)


class _Pattern(Protocol):
    event_id: int
    timestep: float
    increments: list[float]
    source: str
    region: str


def _receipt(dataset: str, key: str, version: str, units: str, digest: str, provider: str) -> Receipt:
    known = provider == "2026v1"
    return Receipt(
        dataset,
        key,
        version,
        provider,
        PUBLIC_URL,
        "ARR source data © Commonwealth of Australia (Geoscience Australia), CC BY 4.0",
        POINT,
        date(2026, 11, 28) if known else None,
        date(2026, 12, 1) if known else AS_OF,
        digest,
        PIN,
        (
            "Retained public point, no new provider request",
            "GDA94 numeric convention assumed; scalar datum unconfirmed",
            "Layer version independently compared with displayed metadata; not embedded in JSON",
            "Unversioned extracts have unknown acquisition date; do not combine as same snapshot",
        ),
        units,
        False,
    )


def _load_layers(
    path: Path, requested: dict[str, tuple[str, str, str, str]], digest: str
) -> dict[str, dict[str, object]]:
    receipts = [
        _receipt(dataset, source, version, units, digest, provider)
        for dataset, (source, version, provider, units) in requested.items()
    ]
    return read_arr_point_layers(
        path, receipts, requested, location=POINT, as_of=AS_OF, max_age_days=30, reference_only=True
    )


def _check_patterns(path: Path, patterns: list[_Pattern], *, duration: int, source: str) -> list[int]:
    # Independently filter the raw published CSV tokens, not the reader's dataframe.
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))[1:]
    selected = [
        row
        for row in rows
        if row[1] == str(duration)
        and row[3].strip() == "East Coast (South)"
        and row[4].strip() == ("rare" if source == "point" else "100")
    ]
    assert len(selected) == len(patterns) == 10
    expected = {int(row[0]): row for row in selected}
    assert len(expected) == 10 and {p.event_id for p in patterns} == set(expected)
    for pattern in patterns:
        row = expected[pattern.event_id]
        step = Decimal(row[2])
        count = Decimal(duration) / step
        assert count == count.to_integral_value()
        values = [Decimal(x) for x in row[5:] if x.strip()]
        assert len(values) == int(count)
        assert all(v >= 0 for v in values)
        # Each original increment is rounded to 0.01%; maximum accumulated
        # rounding error is half that quantum per increment.
        assert abs(sum(values) - Decimal(100)) <= Decimal("0.005") * count
        assert pattern.source == source and pattern.region == "East Coast (South)"
        assert pattern.timestep == float(step) and pattern.increments == [float(v) for v in values]
    return sorted(expected)


def replay(full: Path, cached: Path, output: Path) -> None:
    assert sha256(full.read_bytes()).hexdigest() == FULL_HASH
    for name, digest in HASHES.items():
        assert sha256((cached / name).read_bytes()).hexdigest() == digest
    api = import_module("pytuflow.arr.api_client")
    temporal = import_module("pytuflow.arr.temporal_patterns")
    complete = import_module("pytuflow.arr.complete_storm")
    # Versioned public capture: exact source layers only; no mixing with legacy
    # BurstIL or the separate default 2030 IFD table.
    full_layers = _load_layers(
        full,
        {
            "preburst": ("RecPreburst", "2026_v1 NSW", "2026v1", "ratio"),
            "burst_loss": ("BurstLossesNew", "2026_v1", "2026v1", "mm or Use PB TP"),
            "pattern": ("RecPreburstTP", "2026_v1 NSW", "2026v1", "event ID; ratio; min; weights"),
        },
        FULL_HASH,
    )
    pb_table = cast("dict[str, object]", full_layers["pattern"]["pattern_table"])
    for aep, ratio, loss, pattern_id in zip(AEPS, RATIOS, BURST_ILS, PATTERN_IDS, strict=True):
        event = Event(60, aep, "AEP_percent")
        assert exact_event_cell(full_layers["preburst"], event) == ratio
        assert exact_event_cell(full_layers["burst_loss"], event) == loss
        pattern_cell = exact_event_cell(pb_table, event)
        assert pattern_cell == {"event_id": pattern_id, "preburst_ratio": ratio}
    response = api.ArrApiResponse(json.loads(full.read_bytes()))
    # 2030 default 60-min 1% point depth ONLY from separately published HTML:
    # 88.3 mm * 0.455 = 40.1765 mm (displayed independently as 40.2 mm).
    # Demonstrates reader calculation, not a site package assembled across captures.
    preburst = complete.recommended_preburst(
        response, 60, "1%", 1, output_notation="aep", point_depth=88.3, percentile="recommended"
    )
    assert preburst.event_id == 43252 and preburst.timestep == 5
    assert len(preburst.increments) == 76 and abs(sum(preburst.increments) - 100) < 1e-10
    assert abs(preburst.depth - 40.1765) < 1e-10 and round(preburst.depth, 1) == 40.2
    rows = cast("list[dict[str, object]]", full_layers["pattern"]["selected_patterns"])
    candidates = [r for r in rows if r["Event ID"] == 43252 and r["Duration"] == 60 and r["AEP"] == 1]
    assert len(candidates) == 1
    row = candidates[0]
    assert row["Preburst Duration"] == 380 and row["Preburst Depth"] == 40.2
    raw = [Decimal(str(row[f"Inc_{i}"])) for i in range(76)]
    assert all(x >= 0 for x in raw) and sum(raw) > 0
    assert all(
        abs(actual - float(x * 100 / sum(raw))) < 1e-10 for actual, x in zip(preburst.increments, raw, strict=True)
    )

    # Separate unversioned upstream baseline extract, compared to primary
    # ARR guideline and public HTML; still reference-only.
    baseline_layers = _load_layers(
        cached / "baseline.json",
        {
            "arf": ("ARFParams", "2016_v1 (display comparison)", "unversioned", "equation coefficients a-i"),
            "loss": ("NewStormLosses", "2026_v1 (display comparison)", "unversioned", "IL:mm;CL:mm/h"),
            "superseded_loss": ("StormLosses", "superseded (display comparison)", "unversioned", "IL:mm;CL:mm/h"),
        },
        HASHES["baseline.json"],
    )
    arf = baseline_layers["arf"]
    assert arf["Zone"] == "East Coast North"
    assert tuple(float(str(arf[key])) for key in "abcdefghi") == ARF_EXPECTED
    loss = baseline_layers["loss"]
    assert loss["Region"] == "Northern Rivers"
    expected_losses = [
        ("1%", "75%", 20, 1.0),
        ("2%", "75%", 20, 1.25),
        ("5%", "75%", 20, 1.65),
        ("10%", "75%", 20, 2.0),
        ("20%", "50%", 20, 2.2),
        ("50%", "50%", 20, 2.75),
    ]
    rows = cast("list[dict[str, object]]", loss["losses"])
    assert [
        (r["AEP"], r["Preburst"], r["Storm Initial Loss (mm)"], r["Continuing Loss (mm/h)"]) for r in rows
    ] == expected_losses
    old = baseline_layers["superseded_loss"]
    assert (old["ID"], old["Storm Initial Losses (mm)"], old["Storm Continuing Losses (mm/h)"]) == (20172, 66, 4.4)
    # Existing local TP reader, no URLs. The 100 km² selection is an illustrative
    # test area, not the actual catchment associated with the public point.
    tp = temporal.TemporalPatternSet.from_files(
        str(cached / "point.csv"), str(cached / "areal.csv"), catchment_area=100
    )
    point = _check_patterns(
        cached / "point.csv",
        cast("list[_Pattern]", tp.patterns(60, "1%", output_notation="aep")),
        duration=60,
        source="point",
    )
    areal = _check_patterns(
        cached / "areal.csv",
        cast("list[_Pattern]", tp.patterns(720, "1%", output_notation="aep")),
        duration=720,
        source="areal",
    )

    # The climate extract has NO coordinates, version or retrieval timestamp;
    # verify upstream accessor only, never assign the public point to this file.
    climate_root = json.loads((cached / "climate.json").read_bytes())
    assert climate_root["input_data"] == {} and "datahub_version" not in climate_root
    climate = api.ArrApiResponse(climate_root)
    hours, factors = climate.climate_change_rainfall_factors(2050, "SSP2")
    assert hours == [1, 1.5, 2, 3, 4.5, 6, 9, 12, 18, 24]
    assert factors == [1.27, 1.24, 1.23, 1.21, 1.19, 1.18, 1.17, 1.16, 1.15, 1.14]
    il, cl = climate.climate_change_loss_factors(2050, "SSP2")
    assert (il, cl) == (1.03, 1.06)
    # No claim that the identical displayed numbers identify the climate file's location.

    evidence = {
        "status": "reference_only",
        "review_date": AS_OF.isoformat(),
        "reader": PIN,
        "reader_wheel_sha256": "b223a803d5c900b85c50855fc18128855dde016ac60e191de63043b440538fc3",
        "ryan_tools_commit": "575409ad2a3f0be69ebdd052b54b8fd4aeec2480",
        "source_sha256": {"results(2).json": FULL_HASH, **HASHES},
        "public_html_source": PUBLIC_URL,
        "public_html_time_accessed_display": "03 December 2026 03:03AM (timezone unspecified)",
        "arf_source": "ARR Book 2 v4.2 Table 2.4.2, printed p65",
        "versioned_reference": {
            "provider_version": "2026v1",
            "retrieval_date": "2026-11-28",
            "capture_utc": "2026-11-28T12:18:59Z",
            "received_date": "2026-12-01",
            "coordinate_convention": "EPSG:4283 assumed, not confirmed",
            "layer_versions": {
                "RecPreburst": "2026_v1 NSW",
                "BurstLossesNew": "2026_v1",
                "RecPreburstTP": "2026_v1 NSW",
            },
            "lat": POINT.latitude,
            "lon": POINT.longitude,
            "datum_verified": False,
            "duration_min": 60,
            "aeps_percent": AEPS,
            "preburst_ratios": RATIOS,
            "burst_loss_mm_or_marker": BURST_ILS,
            "preburst_pattern_ids": PATTERN_IDS,
            "preburst_replay": {
                "event_id": 43252,
                "duration_min": 380,
                "timestep_min": 5,
                "increments": 76,
                "current_2030_point_depth_mm": 88.3,
                "computed_depth_mm": 40.1765,
                "display_depth_mm": 40.2,
            },
        },
        "unversioned_baseline": {
            "location_echo": [POINT.latitude, POINT.longitude],
            "retrieval_date": None,
            "arf_zone": "East Coast North",
            "arf_coefficients": ARF_EXPECTED,
            "storm_loss_region": "Northern Rivers",
            "storm_loss_columns": ["AEP percent", "preburst percentile", "storm IL mm", "CL mm/h"],
            "storm_loss_rows": expected_losses,
            "superseded_storm_loss": [66, 4.4],
            "provider_version": None,
            "layer_versions_as_displayed": {"ARFParams": "2016_v1", "NewStormLosses": "2026_v1"},
        },
        "regional_tp_reference": {
            "region": "East Coast (South)",
            "location": None,
            "provider_version": None,
            "retrieval_date": None,
            "point_duration_min": 60,
            "areal_duration_min": 720,
            "aep_percent": 1,
            "increment_units": "percent",
            "point_tp_ids": point,
            "areal_tp_ids": areal,
            "test_area_km2": 100,
        },
        "unlocated_climate_diagnostic": {
            "location": None,
            "provider_version": None,
            "retrieval_date": None,
            "scenario": "SSP2-4.5",
            "year": 2050,
            "factor_axis_hours": hours,
            "factor_axis_note": "Reader maps open-ended <1 and >24 hour labels to 1 and 24; not exact duration claims",
            "factor_units": "dimensionless multiplier",
            "rainfall_factors": factors,
            "il_factor": il,
            "cl_factor": cl,
        },
        "licence": "ARR data © Commonwealth of Australia (Geoscience Australia), CC BY 4.0; see source notices",
        "limitations": [
            "Not a combined site package; distinct captures.",
            "No new rainfall service request or region geometry verification.",
            "No WA, legacy ARR87 archival or MAR retrieval qualification.",
        ],
    }
    raw_output = (json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    with output.open("xb") as stream:
        stream.write(raw_output)
    print("PASS: 60-min 6 AEPs preburst ratios, burst IL/marker, pattern ID+ratio; 76 preburst increments")
    print("PASS: 9 ARF coefficients, 6 storm loss rows, superseded loss pair; 20 design TP rows")
    print("PASS: 10 rainfall and 2 loss factors (unlocated reference diagnostic only)")
    print(f"Evidence SHA-256: {sha256(raw_output).hexdigest()}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(
            "Usage: python replay_ancillary_reference.py <results(2).json> <ryan arr_cached dir> <new-evidence.json>"
        )
    replay(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
