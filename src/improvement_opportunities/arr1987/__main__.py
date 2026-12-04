"""Run offline ARR1987 screening on explicitly reviewed synthetic or local inputs."""

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from typing import cast

from .catalogue import METHODS, VERSION
from .screening import Quantity, Review, screen


def object_fields(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    return cast(dict[str, object], value)


def text_field(row: dict[str, object], field: str) -> str:
    value = row.get(field, "")
    if not isinstance(value, str):
        raise ValueError(f"{field} must be text")
    return value


def parse_review(value: object) -> Review:
    """Decode the screening-only sidecar; absent evidence remains absent."""
    row = object_fields(value, "review")
    fields = (
        "catchment_id",
        "region_status",
        "region_evidence",
        "physical_class",
        "physical_status",
        "physical_evidence",
        "geometry_source",
        "slope_method",
        "slope_source",
        "mar_basis",
        "mar_source",
        "ifd_basis",
        "ifd_source",
        "ifd_qualification",
    )
    if set(row) - set(fields) - {"regions", "quantities"}:
        raise ValueError("Unknown review field")
    regions = row.get("regions", [])
    if not isinstance(regions, list) or any(not isinstance(r, str) for r in cast(list[object], regions)):
        raise ValueError("regions must be a list of region IDs")
    quantities: dict[str, Quantity] = {}
    for name, raw in object_fields(row.get("quantities", {}), "quantities").items():
        q = object_fields(raw, name)
        if set(q) != {"value", "unit"}:
            raise ValueError(f"{name}: require value and explicit unit")
        quantities[name] = Quantity(q["value"], text_field(q, "unit"))
    return Review(
        catchment_id=text_field(row, "catchment_id"),
        regions=tuple(cast(list[str], regions)),
        region_status=text_field(row, "region_status"),
        region_evidence=text_field(row, "region_evidence"),
        physical_class=text_field(row, "physical_class"),
        physical_status=text_field(row, "physical_status"),
        physical_evidence=text_field(row, "physical_evidence"),
        geometry_source=text_field(row, "geometry_source"),
        slope_method=text_field(row, "slope_method"),
        slope_source=text_field(row, "slope_source"),
        quantities=quantities,
        mar_basis=text_field(row, "mar_basis"),
        mar_source=text_field(row, "mar_source"),
        ifd_basis=text_field(row, "ifd_basis"),
        ifd_source=text_field(row, "ifd_source"),
        ifd_qualification=text_field(row, "ifd_qualification"),
    )


def unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"Duplicate JSON field: {name}")
        result[name] = value
    return result


def reject_constant(token: str) -> object:
    raise ValueError(f"Invalid non-finite JSON constant: {token}")


def screen_file(source: Path, output: Path) -> None:
    """Read once; validate before exclusive publication. No source overwrite."""
    raw = source.read_bytes()
    payload: object = json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
    if not isinstance(payload, list) or not payload:
        raise ValueError("Require nonempty array of screening requests")
    records: list[object] = []
    comparison: list[object] = []
    keys: set[tuple[str, str, int, str]] = set()
    for request in cast(list[object], payload):
        row = object_fields(request, "request")
        if set(row) != {"review", "method", "frequency", "frequency_kind"}:
            raise ValueError("Require review, method, frequency, frequency_kind")
        frequency = row["frequency"]
        if not isinstance(frequency, int) or isinstance(frequency, bool):
            raise ValueError("frequency must be an integer")
        review = parse_review(row["review"])
        method = text_field(row, "method")
        kind = text_field(row, "frequency_kind")
        key = (review.catchment_id.casefold(), method, frequency, kind)
        if key in keys:
            raise ValueError(f"Duplicate screening event: {key}")
        keys.add(key)
        record = screen(review, method, frequency, kind)
        records.append(asdict(record))
        comparison.append(record.comparison_row())
    data = (
        json.dumps(
            {
                "version": VERSION,
                "engineering_status": "NO NUMERICAL METHOD APPROVED",
                "input_sha256": hashlib.sha256(raw).hexdigest(),
                "records": records,
                "comparison_rows": comparison,
            },
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(data)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", action="store_true", help="list method identifiers and source locators")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.catalogue:
        if args.input is not None or args.output is not None:
            parser.error("--catalogue is separate from --input/--output")
        for method in METHODS.values():
            print(f"{method.identifier}: {method.region}, {method.physical_class}; {method.source_locator}; BLOCKED")
        return
    if args.input is None or args.output is None:
        parser.error("--input and --output are required")
    try:
        screen_file(args.input, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
