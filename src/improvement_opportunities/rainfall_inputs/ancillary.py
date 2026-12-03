"""Read exact saved ARR ancillary layers through the existing PyTUFLOW reader.

No network, interpolation, rainfall adjustments or regional-method selection.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import date
from decimal import Decimal, InvalidOperation
from importlib import import_module
from math import isfinite
from pathlib import Path
from typing import Protocol, cast

from .qualification import Event, Location, Receipt, verify_receipts


class _Response(Protocol):
    def layer(self, name: str, required: bool = False) -> object: ...


def read_arr_point_layers(
    raw_path: Path,
    receipts: Sequence[Receipt],
    required: Mapping[str, tuple[str, str, str, str]],
    *,
    location: Location,
    as_of: date,
    max_age_days: int,
    reference_only: bool = False,
) -> dict[str, dict[str, object]]:
    """Return requested, nonempty raw layer mappings from one verified snapshot.

    Required dataset -> (exact layer key, layer version, provider version, units).
    Layer metadata/units and request datum are operator-attested; root provider
    version and numeric coordinate echo are independently checked. Unversioned
    snapshots may only be replayed as references. A returned mapping is not
    engineering approval; use the source-specific maintained consumer.
    """
    if not required or {r.dataset for r in receipts} != set(required):
        raise ValueError("Exactly the required dataset receipts must be supplied")
    if location.role not in ("point", "centroid") or location.geometry_sha256 is not None:
        raise ValueError("Only scalar point/centroid responses are supported")
    verified = verify_receipts(
        [(r, raw_path) for r in receipts],
        required,
        location=location,
        as_of=as_of,
        max_age_days=max_age_days,
        reference_only=reference_only,
    )
    if len({r.raw_sha256 for r in verified}) != 1 or len({r.provider_version for r in verified}) != 1:
        raise ValueError("Cannot combine distinct ARR response snapshots")
    raw = verified[0].verify(raw_path, as_of=as_of, max_age_days=max_age_days, reference_only=reference_only)
    root: object = json.loads(raw)
    obj = _mapping(root, "ARR response")
    version = verified[0].provider_version
    if version == "unversioned":
        if not reference_only or "datahub_version" in obj:
            raise ValueError("Unversioned snapshot requires explicit reference-only mode")
    elif obj.get("datahub_version") != version:
        raise ValueError("ARR response provider version mismatch")
    inputs = _mapping(obj.get("input_data"), "ARR input_data")
    if inputs.get("Centroid_Used") != "True Centroid":
        raise ValueError("Unsupported or ambiguous ARR sampling role")
    if _decimal(inputs.get("Latitude"), "latitude") != Decimal(str(location.latitude)) or _decimal(
        inputs.get("Longitude"), "longitude"
    ) != Decimal(str(location.longitude)):
        raise ValueError("ARR response coordinates do not match declared location")
    _mapping(obj.get("layers"), "ARR layers")
    try:
        module = import_module("pytuflow.arr.api_client")
    except ImportError as exc:
        raise RuntimeError("Use an approved PyTUFLOW ARR-capable installation for offline layer replay") from exc
    response = cast("_Response", module.ArrApiResponse(obj))
    return {r.dataset: _mapping(response.layer(r.source_key), r.source_key) for r in verified}


def _mapping(value: object, name: str) -> dict[str, object]:
    if not isinstance(value, dict) or not value:
        raise ValueError(f"Missing, empty or invalid {name}")
    result = cast("dict[object, object]", value)
    if any(not isinstance(key, str) for key in result):
        raise ValueError(f"Invalid keys in {name}")
    return cast("dict[str, object]", result)


def _decimal(value: object, name: str) -> Decimal:
    if type(value) not in (str, int, float):
        raise ValueError(f"Invalid {name}")
    try:
        parsed = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid {name}") from exc
    if not parsed.is_finite():
        raise ValueError(f"Invalid {name}")
    return parsed


def _array(value: object, name: str) -> list[object]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"Missing or invalid {name}")
    return cast("list[object]", value)


def exact_event_cell(table: Mapping[str, object], event: Event) -> object:
    """QA-only exact duration/AEP lookup on an upstream ARR split table.

    Returns the original provider value (e.g. a ratio, numeric IL, or the
    'Use PB TP' marker), not a computed or substituted loss. Validate its
    meaning and units using the specific source layer before consumption.
    """
    if event.frequency_kind != "AEP_percent":
        raise ValueError("An explicit annual AEP percent event is required")
    durations = [_decimal(x, "duration") for x in _array(table.get("index"), "duration axis")]
    aeps = [_decimal(x, "AEP") for x in _array(table.get("columns"), "AEP axis")]
    if any(d <= 0 or d != d.to_integral_value() for d in durations) or any(not 0 < a <= 100 for a in aeps):
        raise ValueError("Invalid duration or AEP axis")
    if len(set(durations)) != len(durations) or len(set(aeps)) != len(aeps):
        raise ValueError("Duplicate duration or AEP labels")
    rows = [_array(x, "event row") for x in _array(table.get("data"), "data")]
    if len(rows) != len(durations) or any(len(row) != len(aeps) for row in rows):
        raise ValueError("Event table dimensions do not match axes")
    try:
        i = durations.index(Decimal(event.duration_min))
        j = aeps.index(Decimal(str(event.frequency)))
    except ValueError as exc:
        raise ValueError("Missing exact duration or AEP") from exc
    value = rows[i][j]
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValueError("Missing event value")
    if isinstance(value, bool) or (isinstance(value, float) and not isfinite(value)):
        raise ValueError("Invalid event value")
    return value
