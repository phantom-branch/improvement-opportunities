"""Audit raw source receipts and exact rainfall event inputs from existing readers."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal
from importlib import import_module
from math import isfinite
from pathlib import Path
from typing import Literal, Protocol, cast


@dataclass(frozen=True)
class Location:
    """Explicit sampling location; area consumers also require a geometry identity."""

    latitude: float
    longitude: float
    crs: Literal["EPSG:4283", "EPSG:4326", "EPSG:7844"]
    role: Literal["point", "centroid", "outlet", "representative", "catchment"]
    geometry_sha256: str | None = None

    def __post_init__(self) -> None:
        if (
            type(self.latitude) not in (int, float)
            or type(self.longitude) not in (int, float)
            or not -90 <= self.latitude <= 90
            or not -180 <= self.longitude <= 180
        ):
            raise ValueError("Invalid signed decimal-degree coordinates")
        if self.crs not in ("EPSG:4283", "EPSG:4326", "EPSG:7844"):
            raise ValueError("Explicit geographic datum required")
        if self.role not in ("point", "centroid", "outlet", "representative", "catchment"):
            raise ValueError("Invalid sampling role")
        if self.role == "catchment" and self.geometry_sha256 is None:
            raise ValueError("Catchment sample requires geometry fingerprint")
        if self.geometry_sha256 is not None:
            _check_digest(self.geometry_sha256)


def _check_digest(digest: str) -> None:
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Expected lowercase SHA-256 hex digest")


@dataclass(frozen=True)
class Receipt:
    """Operator-attested source metadata; raw bytes remain in the source cache/export.

    A receipt date is NOT treated as a retrieval date; neither is a snapshot name
    treated as a provider version. Local paths are deliberately not serialized.
    """

    dataset: str
    source_key: str
    data_version: str
    provider_version: str
    source_url: str
    licence: str
    location: Location
    retrieved_on: date | None
    received_on: date
    raw_sha256: str
    adapter: str
    assumptions: tuple[str, ...]
    units: str
    location_verified: bool

    def __post_init__(self) -> None:
        for field in (
            self.dataset,
            self.source_key,
            self.data_version,
            self.provider_version,
            self.source_url,
            self.licence,
            self.adapter,
            self.units,
        ):
            if not field.strip():
                raise ValueError("Missing source metadata")
        if not self.source_url.startswith("https://"):
            raise ValueError("Source must have an HTTPS reference")
        if not self.assumptions or any(not note.strip() for note in self.assumptions):
            raise ValueError("Record sampling, units and processing assumptions")
        if type(self.location_verified) is not bool:
            raise ValueError("Explicit location qualification required")
        _check_digest(self.raw_sha256)
        if self.retrieved_on is not None and self.retrieved_on > self.received_on:
            raise ValueError("Retrieval date is later than receipt date")

    def verify(self, path: Path, *, as_of: date, max_age_days: int, reference_only: bool = False) -> bytes:
        """Require original bytes and caller-selected freshness policy; no network fallback."""
        if type(max_age_days) is not int or max_age_days < 0:
            raise ValueError("Invalid freshness policy")
        if self.received_on > as_of:
            raise ValueError("Receipt date is in the future")
        if self.retrieved_on is None:
            if not reference_only:
                raise ValueError("Unknown retrieval date; reference-only replay permitted")
        elif (as_of - self.retrieved_on).days > max_age_days and not reference_only:
            raise ValueError("Stale source: select a newer verified snapshot")
        if not self.location_verified and not reference_only:
            raise ValueError("Unqualified sampling location; reference-only replay permitted")
        raw = path.read_bytes()
        if not raw or hashlib.sha256(raw).hexdigest() != self.raw_sha256:
            raise ValueError("Empty source or source SHA-256 mismatch")
        return raw


def verify_receipts(
    sources: Sequence[tuple[Receipt, Path]],
    required: Mapping[str, tuple[str, str, str, str]],
    *,
    location: Location,
    as_of: date,
    max_age_days: int,
    reference_only: bool = False,
) -> tuple[Receipt, ...]:
    """Check ancillary dataset availability, versions, location and raw integrity.

    required maps dataset to (source_key, data_version, provider_version, units). This does not parse
    losses, TPs, climate factors, etc., or approve their engineering application.
    """
    receipts: dict[str, Receipt] = {}
    for receipt, path in sources:
        if receipt.dataset in receipts:
            raise ValueError(f"Duplicate dataset receipt: {receipt.dataset}")
        if receipt.location != location:
            raise ValueError(f"Location mismatch: {receipt.dataset}")
        receipt.verify(path, as_of=as_of, max_age_days=max_age_days, reference_only=reference_only)
        receipts[receipt.dataset] = receipt
    for dataset, expected in required.items():
        if dataset not in receipts:
            raise ValueError(f"Missing required dataset: {dataset}")
        receipt = receipts[dataset]
        if (receipt.source_key, receipt.data_version, receipt.provider_version, receipt.units) != expected:
            raise ValueError(f"Source/version/unit mismatch: {dataset}")
    return tuple(receipts[name] for name in sorted(receipts))


@dataclass(frozen=True)
class Event:
    """Exact event semantics, never infer equivalence between ARI, AEP and EY."""

    duration_min: int
    frequency: float
    frequency_kind: Literal["AEP_percent", "ARI_year", "EY"]

    def __post_init__(self) -> None:
        if type(self.duration_min) is not int or self.duration_min <= 0:
            raise ValueError("Duration must be a positive integer in minutes")
        if type(self.frequency) not in (float, int) or not isfinite(self.frequency) or self.frequency <= 0:
            raise ValueError("Frequency must be positive and finite")
        if self.frequency_kind not in ("AEP_percent", "ARI_year", "EY"):
            raise ValueError("Specify exact frequency semantics")
        if self.frequency_kind == "AEP_percent" and self.frequency > 100:
            raise ValueError("AEP percent outside (0, 100]")


@dataclass(frozen=True)
class IFDContext:
    """Required source identity and amendment state for a downstream method."""

    product: Literal["ARR1987", "BoM2016", "ARR_current"]
    source_key: str
    data_version: str
    provider_version: str
    source_unit: Literal["mm", "mm/h"]
    climate_basis: str
    climate_adjusted: bool
    spatial_basis: Literal["point", "catchment_mean_point_depth", "arf_adjusted"]
    location: Location

    def __post_init__(self) -> None:
        if self.product not in ("ARR1987", "BoM2016", "ARR_current"):
            raise ValueError("Unknown IFD product")
        if any(not v.strip() for v in (self.source_key, self.data_version, self.provider_version, self.climate_basis)):
            raise ValueError("Explicit product version, source and climate basis required")
        if self.source_unit not in ("mm", "mm/h"):
            raise ValueError("Explicit source depth or intensity unit required")
        if type(self.climate_adjusted) is not bool:
            raise ValueError("Explicit climate adjustment state required")
        if self.spatial_basis not in ("point", "catchment_mean_point_depth", "arf_adjusted"):
            raise ValueError("Unknown point/areal basis")
        if self.spatial_basis != "point" and self.location.role != "catchment":
            raise ValueError("Areal rainfall requires catchment geometry identity")
        if self.spatial_basis == "point" and self.location.role == "catchment":
            raise ValueError("Point rainfall cannot represent a catchment mean")
        if self.product == "ARR1987" and (self.climate_adjusted or self.spatial_basis != "point"):
            raise ValueError("Legacy regional-method rainfall requires historical point values")
        if (
            self.product == "ARR_current"
            and not self.climate_adjusted
            and not (self.climate_basis == "1961-1990" or self.climate_basis.startswith("native:"))
        ):
            raise ValueError("Current/future ARR IFD requires explicit climate-adjusted state")
        if self.product == "BoM2016" and self.climate_basis != "1961-1990":
            raise ValueError("Native BoM2016 nominal basis must be 1961-1990")
        if self.product == "BoM2016" and self.climate_adjusted:
            raise ValueError("Do not label adjusted rainfall as native BoM2016")


def check_adjustments(context: IFDContext, *, apply_climate: bool, apply_arf: bool) -> None:
    """Guard only; no climate or ARF calculation and no implied applicability."""
    if context.product == "ARR1987" and (apply_climate or apply_arf):
        raise ValueError("Do not modify legacy method inputs")
    if apply_climate and context.climate_adjusted:
        raise ValueError("Duplicate climate adjustment")
    if apply_arf and context.spatial_basis == "arf_adjusted":
        raise ValueError("Duplicate ARF adjustment")


@dataclass(frozen=True)
class IFDRow:
    event: Event
    value: float
    unit: Literal["mm", "mm/h"]

    def __post_init__(self) -> None:
        if self.unit not in ("mm", "mm/h"):
            raise ValueError("IFD value must explicitly be depth mm or intensity mm/h")
        if type(self.value) not in (float, int) or not isfinite(self.value) or self.value <= 0:
            raise ValueError("IFD value must be positive and finite")

    @property
    def depth_mm(self) -> float:
        return self.value if self.unit == "mm" else self.value * (self.event.duration_min / 60)

    @property
    def intensity_mm_per_hour(self) -> float:
        return self.depth_mm * (60 / self.event.duration_min)


@dataclass(frozen=True)
class IFDResult:
    """Normalized exact event subset and its original source receipt."""

    context: IFDContext
    receipt: Receipt
    rows: tuple[IFDRow, ...]
    as_of: date
    max_age_days: int
    reference_only: bool

    def manifest(self) -> dict[str, object]:
        """Serializable evidence including both raw and normalized numerical identity."""
        records = [
            {
                "event": asdict(row.event),
                "original_value": row.value,
                "original_unit": row.unit,
                "depth_mm": row.depth_mm,
                "intensity_mm_per_hour": row.intensity_mm_per_hour,
            }
            for row in self.rows
        ]
        result: dict[str, object] = {
            "schema_version": 1,
            "context": asdict(self.context),
            "receipt": asdict(self.receipt),
            "as_of": self.as_of.isoformat(),
            "max_age_days": self.max_age_days,
            "reference_only": self.reference_only,
            "status": "reference_only" if self.reference_only else "input_checks_passed_not_engineering_approved",
            "records": records,
        }
        return cast("dict[str, object]", json.loads(json.dumps(result, default=str)))

    def write_manifest(self, path: Path) -> str:
        """Exclusive-create deterministic JSON; return SHA-256 of written bytes."""
        raw = (json.dumps(self.manifest(), sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
        with path.open("xb") as stream:
            stream.write(raw)
        return hashlib.sha256(raw).hexdigest()


def normalize_ifd(
    rows: Iterable[IFDRow],
    receipt: Receipt,
    raw_path: Path,
    *,
    actual: IFDContext,
    required: IFDContext,
    events: Sequence[Event],
    as_of: date,
    max_age_days: int,
    reference_only: bool = False,
) -> IFDResult:
    """Check declared upstream rows and select exact requested events.

    Generic handoff for existing BoM CSV/grid, legacy or ARR readers. Caller
    must obtain rows from the receipt bytes and verify provider metadata; hash
    alone cannot authenticate a source or establish the accuracy of a parser.
    """
    if actual != required:
        raise ValueError("Required IFD source/version/location/basis differs from supplied input")
    if receipt.dataset != "IFD" or (
        receipt.source_key,
        receipt.data_version,
        receipt.provider_version,
        receipt.location,
    ) != (actual.source_key, actual.data_version, actual.provider_version, actual.location):
        raise ValueError("IFD receipt does not match the declared context")
    if receipt.units != actual.source_unit:
        raise ValueError("Source receipt unit mismatch")
    receipt.verify(raw_path, as_of=as_of, max_age_days=max_age_days, reference_only=reference_only)
    if not events or len(set(events)) != len(events):
        raise ValueError("Required events must be nonempty and unique")
    indexed: dict[Event, IFDRow] = {}
    for row in rows:
        if row.unit != actual.source_unit:
            raise ValueError("Source unit mismatch")
        if row.event in indexed:
            raise ValueError(f"Duplicate source event: {row.event}")
        if actual.product == "ARR1987" and row.event.frequency_kind != "ARI_year":
            raise ValueError("Legacy IFD handoff requires ARI years, not modern AEP")
        if actual.product != "ARR1987" and row.event.frequency_kind == "ARI_year":
            raise ValueError("Current rainfall handoff requires native AEP or EY")
        if not isfinite(row.depth_mm) or not isfinite(row.intensity_mm_per_hour):
            raise ValueError("Invalid normalized rainfall")
        indexed[row.event] = row
    if not indexed:
        raise ValueError("Empty IFD input")
    missing = [event for event in events if event not in indexed]
    if missing:
        raise ValueError(f"Missing exact events: {missing}")
    return IFDResult(actual, receipt, tuple(indexed[event] for event in events), as_of, max_age_days, reference_only)


class _IFDTable(Protocol):
    durations_min: tuple[int, ...]
    aeps_percent: tuple[float, ...]

    def depth(self, duration_min: int, aep_percent: float) -> float: ...


def read_arr_bom_point(
    raw_path: Path,
    receipt: Receipt,
    required: IFDContext,
    events: Sequence[Event],
    *,
    as_of: date,
    max_age_days: int,
    reference_only: bool = False,
) -> IFDResult:
    """Read retained ARR BoM2016 point JSON via Ryan Tools #351, never fetch.

    Exact source metadata verified for 2026v1. The JSON lacks baseline, units
    and scalar datum. Caller must retain companion provider metadata and
    explicitly document the assumed datum; no spatial equivalence asserted.
    """
    if (
        required.product,
        required.source_key,
        required.data_version,
        required.provider_version,
        required.source_unit,
        required.climate_basis,
        required.climate_adjusted,
        required.spatial_basis,
    ) != ("BoM2016", "AllIFDDatasets/BoM IFD Depths", "2016", "2026v1", "mm", "1961-1990", False, "point"):
        raise ValueError("Only retained ARR 2026v1 native BoM point depths are supported by this adapter")
    if required.location.crs not in ("EPSG:4283", "EPSG:4326"):
        raise ValueError("Ryan Tools scalar request convention must be GDA94 or WGS84")
    if required.location.role not in ("point", "centroid"):
        raise ValueError("Point adapter does not support outlet/representative/catchment queries")
    raw = receipt.verify(raw_path, as_of=as_of, max_age_days=max_age_days, reference_only=reference_only)
    root: object = json.loads(raw)
    if not isinstance(root, dict):
        raise ValueError("Invalid ARR response object")
    obj = cast("dict[str, object]", root)
    if obj.get("datahub_version") != required.provider_version:
        raise ValueError("ARR response provider version mismatch")
    # Do not reimplement the existing provider reader, transport or cache.
    try:
        module = import_module("ryan_library.functions.hydrology.spatial_ifd")
    except ImportError as exc:
        raise RuntimeError("Install an approved Ryan Tools #351-compatible environment for point replay") from exc
    point = module.Point(Decimal(str(required.location.latitude)), Decimal(str(required.location.longitude)))
    source = module.IFDSource(("AllIFDDatasets", "BoM IFD Depths"), receipt.raw_sha256, required.location.crs)
    table = cast("_IFDTable", module.parse_ifd(raw, point, source))
    rows = (
        IFDRow(Event(d, a, "AEP_percent"), table.depth(d, a), "mm")
        for d in table.durations_min
        for a in table.aeps_percent
    )
    return normalize_ifd(
        rows,
        receipt,
        raw_path,
        actual=required,
        required=required,
        events=events,
        as_of=as_of,
        max_age_days=max_age_days,
        reference_only=reference_only,
    )
