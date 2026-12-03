"""Replay public Perth display facts through the actual optional PyRORB parser.

The temporary CSVs are derived transcriptions, not BoM exports. This isolates
format/normalization and checks published depth/intensity/coefficient consistency
without fetching anything or proving native WA grid/ARR equivalence.
"""

from __future__ import annotations

import csv
import json
from datetime import date, datetime
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, TypedDict

from improvement_opportunities.rainfall_inputs import Event, IFDContext, Location, Receipt
from improvement_opportunities.rainfall_inputs.bom_point import BoMPointResult, read_bom_point_csv

REFERENCE = Path(__file__).with_name("perth-bom-point-reference.json")
AS_OF = date(2026, 12, 3)
READER = "PyRORB source a7fccacf1b964a598680803f47dcac208789b1bf"
SYSTEM = "BoM Design Rainfall System (2016 methodology)"


class Table(TypedDict):
    name: str
    source_url: str
    issued: str
    request: list[str]
    node: list[str]
    probabilities: list[str]
    durations_min: list[int]
    depth_mm: list[list[str]]
    intensity_mm_h: list[list[str]]
    coefficients_1_percent: list[str]


class Reference(TypedDict):
    attribution: str
    tables: list[Table]


def _half_quantum(token: str) -> Decimal:
    """Half the last displayed decimal digit, including trailing zeroes."""
    exponent = Decimal(token).as_tuple().exponent
    assert isinstance(exponent, int)
    return Decimal(1).scaleb(exponent) / 2


def _csv(path: Path, table: Table, unit: Literal["mm", "mm/h"], kind: str) -> None:
    title = "IFD" if kind == "ifd" else "All"
    dimension = "Depth" if unit == "mm" else "Intensity"
    values = table["depth_mm"] if unit == "mm" else table["intensity_mm_h"]
    # The source shape is the upstream parser's documented synthetic dialect.
    # EY display subset is NOT an original all-design export.
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerows(
            [
                ["TRANSCRIBED PUBLIC DISPLAY: REFERENCE ONLY; NOT A PROVIDER CSV"],
                [f"{title} Design Rainfall {dimension} ({unit})"],
                ["Issued:", table["issued"]],
                ["Location Label:", table["name"]],
                ["Requested coordinate:", "Latitude", *table["request"][:1], "Longitude", table["request"][1]],
                [
                    "Nearest grid cell:",
                    "Latitude",
                    f"{table['node'][0][1:]} (S)",
                    "Longitude",
                    f"{table['node'][1]} (E)",
                ],
                ["Duration", "Duration in min", *table["probabilities"]],
            ]
        )
        for minute, values_row in zip(table["durations_min"], values, strict=True):
            writer.writerow([f"{minute} min", minute, *values_row])


def _replay(path: Path, table: Table, unit: Literal["mm", "mm/h"], attribution: str) -> BoMPointResult:
    is_ey = table["probabilities"][0].endswith("EY")
    kind = "all_design" if is_ey else "ifd"
    _csv(path, table, unit, kind)
    request = Location(float(table["request"][0]), float(table["request"][1]), "EPSG:4326", "point")
    node = Location(float(table["node"][0]), float(table["node"][1]), "EPSG:4326", "point")
    context = IFDContext("BoM2016", f"BoM2016/CSV/{kind}", "2016", SYSTEM, unit, "1961-1990", False, "point", node)
    receipt = Receipt(
        "IFD",
        context.source_key,
        context.data_version,
        context.provider_version,
        table["source_url"],
        attribution,
        node,
        None,
        AS_OF,
        sha256(path.read_bytes()).hexdigest(),
        READER,
        (
            "Derived display transcription; not original bytes or a full provider table.",
            f"Parent transcription SHA-256 {sha256(REFERENCE.read_bytes()).hexdigest()}.",
            "DMS decimal conversion to eight decimal places; geographic datum assumed, not verified.",
            "Separate issue dates; no winter, climate or ARF adjustment.",
        ),
        unit,
        False,
    )
    events = tuple(
        Event(duration, float(label.removesuffix("EY").removesuffix("%")), "EY" if is_ey else "AEP_percent")
        for duration in table["durations_min"]
        for label in table["probabilities"]
    )
    return read_bom_point_csv(
        path,
        receipt,
        context,
        events,
        requested=request,
        issued_on=datetime.strptime(table["issued"], "%d %B %Y").date(),
        as_of=AS_OF,
        max_age_days=0,
        reference_only=True,
    )


def _coefficient_comparison(table: Table, duration: int, depth: str, intensity: str) -> None:
    """Independent BoM2016 help formula, with printed coefficient uncertainty."""
    coefficients = table["coefficients_1_percent"]
    with localcontext() as ctx:
        ctx.prec = 50
        x = Decimal(duration).ln()
        y = sum((Decimal(c) * x**i for i, c in enumerate(coefficients)), Decimal(0))
        bound = sum((_half_quantum(c) * abs(x) ** i for i, c in enumerate(coefficients)), Decimal(0))
        low, high = (y - bound).exp(), (y + bound).exp()
        for token, multiplier in ((depth, Decimal(1)), (intensity, Decimal(duration) / 60)):
            observed = Decimal(token)
            assert low <= (observed + _half_quantum(token)) * multiplier
            assert high >= (observed - _half_quantum(token)) * multiplier


def main() -> None:
    fixture: Reference = json.loads(REFERENCE.read_bytes())
    pair_count = coefficient_count = 0
    largest_residual = Decimal(0)
    max_fraction = Decimal(0)
    with TemporaryDirectory(prefix="issue9-perth-") as tmp:
        folder = Path(tmp)
        for i, table in enumerate(fixture["tables"]):
            d = _replay(folder / f"{i}-depth.csv", table, "mm", fixture["attribution"])
            r = _replay(folder / f"{i}-intensity.csv", table, "mm/h", fixture["attribution"])
            assert d.normalized.reference_only and r.normalized.reference_only
            assert d.normalized.context.location == r.normalized.context.location
            assert d.original_labels == r.original_labels
            print(f"  derived depth SHA-256 {d.normalized.receipt.raw_sha256}")
            print(f"  derived intensity SHA-256 {r.normalized.receipt.raw_sha256}")
            for j, duration in enumerate(table["durations_min"]):
                hours = Decimal(duration) / 60
                for k, label in enumerate(table["probabilities"]):
                    idx = j * len(table["probabilities"]) + k
                    depth = table["depth_mm"][j][k]
                    intensity = table["intensity_mm_h"][j][k]
                    assert d.original_labels[idx] == label
                    d_row, r_row = d.normalized.rows[idx], r.normalized.rows[idx]
                    assert d_row.event == r_row.event
                    assert d_row.value == float(depth) and r_row.value == float(intensity)
                    # Float conversion check separately from rounded display uncertainty.
                    assert abs(r_row.depth_mm - float(Decimal(intensity) * hours)) <= 1e-10
                    residual = abs(Decimal(depth) - Decimal(intensity) * hours)
                    rounding_budget = _half_quantum(depth) + hours * _half_quantum(intensity)
                    assert residual <= rounding_budget, (table["name"], duration, label, residual, rounding_budget)
                    largest_residual = max(largest_residual, residual)
                    max_fraction = max(max_fraction, residual / rounding_budget)
                    pair_count += 1
                    if label == "1%" and table["coefficients_1_percent"]:
                        _coefficient_comparison(table, duration, depth, intensity)
                        coefficient_count += 1
            print(
                f"{table['name']}: {d.issued_on}, node={d.normalized.context.location}, {len(d.normalized.rows)} event pairs"
            )
    north, south, ey = fixture["tables"]
    assert north["node"] != south["node"] == ey["node"]
    assert north["depth_mm"][3][2] == "139" and south["depth_mm"][3][2] == "138"
    # Same south node but different native frequencies (and issue dates).
    assert south["depth_mm"][3][:2] == ["56.0", "72.9"] and ey["depth_mm"][0][1:] == ["62.1", "74.4"]
    assert pair_count == 33 and coefficient_count == 8
    print(
        f"Reference only: {pair_count} depth/intensity pairs, {coefficient_count} coefficient checks; "
        f"max |D-I*T|={largest_residual} mm, maximum fraction of displayed rounding budget={max_fraction:.6f}"
    )


if __name__ == "__main__":
    main()
