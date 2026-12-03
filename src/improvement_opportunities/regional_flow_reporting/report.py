"""Read frozen PR #5/#19 artifacts and construct an auditable report; no hydrology maths."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import cast

VERSION = "0.1.0-review"
METHODS = ("FLAVELL_PILBARA_2000", "FLAVELL_PILBARA_2006", "ARR_RFFE")
ARIS = (2, 5, 10, 20, 50, 100)
AEPS = (50, 20, 10, 5, 2, 1)
ARI_BASIS = "partial-series ARI; Poisson AEP (assumption); nominal label not exact"
RFFE_BASIS = "annual probability reported by RFFE reviewer"
SOURCE = "Flavell (2012), doi:10.7158/W11-865.2012.16.1"
SOURCE_STATUS = "experimental; no design acceptance"
REPORT_STATUS = "EXPERIMENTAL — ENGINEERING REVIEW REQUIRED; NO DESIGN ACCEPTANCE"
COMPARISON = "PILBARA_RFFP_WORKBOOK_MAX"
CATCHMENT_FIELDS = tuple(
    "catchment_id region region_evidence area_km2 centroid_lat_deg centroid_lon_deg outlet_lat_deg outlet_lon_deg "
    "coordinate_crs mainstream_length_km eas_m_per_km slope_method geometry_source slope_source mar_mm "
    "rain_12h_50ari_mm rain_24h_50ari_mm rainfall_source".split()
)
FLOW_FIELDS = tuple(
    "catchment_id method source_ari_years nominal_aep_percent aep_percent aep_convention flow_m3s lower_m3s upper_m3s "
    "status reason warnings source request_id".split()
)
COMPARISON_FIELDS = tuple(
    "catchment_id comparison source_ari_years nominal_aep_percent aep_percent aep_convention flow_2000_m3s "
    "flow_2006_m3s combined_flow_m3s controlling_method comparison_status reason engineering_status status_2000 "
    "status_2006 reason_2000 reason_2006 warnings_2000 warnings_2006 comparison_warnings source_row_2000 source_row_2006 "
    "source_manifest_sha256 source_flow_csv_sha256 input_sha256".split()
)
FILES = (
    "catchments.csv",
    "flow_comparison.csv",
    "calculation_records.json",
    "input_catchments.csv",
    "rffe_request_manifest.csv",
    "rffe_review_template.csv",
)
RESULT_STATUSES = {"CALCULATED_REVIEW", "EXTRAPOLATED_REVIEW", "EXTERNAL_RESULT_REVIEW"}
BLOCKED_STATUSES = {
    "MISSING_INPUT",
    "INVALID_INPUT",
    "INVALID_RESULT",
    "INVALID_NUMERIC_RESULT",
    "UNSUITABLE_REGION",
    "UNSUITABLE_SLOPE",
    "OUTSIDE_SAMPLE",
    "OUTSIDE_FACTOR_TABLE",
    "NON_MONOTONIC",
    "RFFE_INPUT_UNAVAILABLE",
    "RFFE_NOT_IMPORTED",
}
Cell = str | int | float | bool | None
Row = dict[str, str]


@dataclass(frozen=True)
class Sheet:
    """A fixed heading, ordered columns and typed source snapshots."""

    name: str
    note: str
    columns: tuple[str, ...]
    rows: tuple[tuple[Cell, ...], ...]


@dataclass(frozen=True)
class Report:
    sheets: tuple[Sheet, ...]
    manifest_sha256: str
    comparison_sha256: str | None
    source_hashes: dict[str, str]
    status_counts: dict[str, int]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def obj(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected JSON object")
    return cast(dict[str, object], value)


def decode_json(data: bytes) -> object:
    def unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject(value: str) -> object:
        raise ValueError(f"non-finite JSON token: {value}")

    return json.loads(data, object_pairs_hook=unique, parse_constant=reject)


def valid_hash(value: object) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError("missing or invalid SHA-256")
    return value


def read_bound(
    directory: Path, manifest_name: str, names: tuple[str, ...]
) -> tuple[dict[str, object], str, dict[str, bytes]]:
    raw = (directory / manifest_name).read_bytes()
    manifest = obj(decode_json(raw), manifest_name)
    hashes = obj(manifest.get("outputs"), "outputs")
    if set(hashes) != set(names):
        raise ValueError(f"{manifest_name}: unsupported output set")
    data = {name: (directory / name).read_bytes() for name in names}
    for name, content in data.items():
        if sha(content) != valid_hash(hashes[name]):
            raise ValueError(f"hash mismatch: {name}")
    return manifest, sha(raw), data


def rows_from(data: bytes, fields: tuple[str, ...]) -> list[Row]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if not reader.fieldnames or len(reader.fieldnames) != len(fields) or set(reader.fieldnames) != set(fields):
        raise ValueError(f"unsupported CSV schema; expected {fields}")
    rows: list[Row] = []
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"ragged CSV record {reader.line_num}")
        rows.append(row)
    return rows


def number(value: str, name: str, *, optional: bool = False) -> float | None:
    if not value and optional:
        return None
    try:
        x = float(value)
    except ValueError as exc:
        raise ValueError(f"invalid {name}: {value!r}") from exc
    if not isfinite(x):
        raise ValueError(f"non-finite {name}")
    return x


def raw_number(value: str, name: str) -> Cell:
    """Invalid input attributes remain visible as text rather than disappearing or becoming zero."""
    try:
        return number(value, name, optional=True)
    except ValueError:
        return value


def text_cell(value: str) -> Cell:
    return value if value else None


def tab(name: str, note: str, columns: tuple[str, ...], rows: list[tuple[Cell, ...]]) -> Sheet:
    return Sheet(name, note, columns, tuple(rows))


def flatten(value: object, prefix: str = "") -> list[tuple[str, Cell]]:
    """JSON-pointer paths retain nesting, array order and empty containers."""
    if isinstance(value, dict):
        mapping = cast(dict[str, object], value)
        if not mapping:
            return [(prefix, "{}")]
        return [
            item
            for k, v in mapping.items()
            for item in flatten(v, prefix + "/" + k.replace("~", "~0").replace("/", "~1"))
        ]
    if isinstance(value, list):
        if not value:
            return [(prefix, "[]")]
        return [item for i, v in enumerate(cast(list[object], value)) for item in flatten(v, f"{prefix}/{i}")]
    if value is None or isinstance(value, (str, bool, int)):
        return [(prefix, value)]
    if isinstance(value, float) and isfinite(value):
        return [(prefix, value)]
    raise ValueError(f"unsupported JSON scalar: {prefix}")


def check_counts(manifest: dict[str, object], rows: list[Row], status: str) -> dict[str, int]:
    counts = dict(Counter(row[status] for row in rows))
    if manifest.get("rows") != len(rows) or manifest.get("status_counts") != counts:
        raise ValueError("manifest row/status counts do not match records")
    return counts


def flow_number(row: Row, field: str) -> float | None:
    value = number(row[field], field, optional=True)
    if value is not None and value <= 0:
        raise ValueError(f"non-positive {field}")
    return value


def check_flows(rows: list[Row], ids: list[str]) -> dict[tuple[str, str, int], tuple[int, Row]]:
    index: dict[tuple[str, str, int], tuple[int, Row]] = {}
    for n, row in enumerate(rows, 1):
        cid, method, status = row["catchment_id"], row["method"], row["status"]
        if cid not in ids or method not in METHODS or status not in RESULT_STATUSES | BLOCKED_STATUSES:
            raise ValueError("unknown catchment, method or status")
        nominal = number(row["nominal_aep_percent"], "nominal AEP")
        annual = number(row["aep_percent"], "annual AEP")
        if nominal not in AEPS or annual is None or not 0 < annual <= 100:
            raise ValueError("unsupported event/AEP")
        assert nominal is not None
        if method == "ARR_RFFE":
            event = int(nominal)
            if row["source_ari_years"] or annual != nominal or row["aep_convention"] != RFFE_BASIS:
                raise ValueError("RFFE event basis mismatch")
            if status not in {"RFFE_INPUT_UNAVAILABLE", "RFFE_NOT_IMPORTED", "EXTERNAL_RESULT_REVIEW"}:
                raise ValueError("RFFE status mismatch")
        else:
            ari = number(row["source_ari_years"], "source ARI")
            if ari not in ARIS or row["aep_convention"] != ARI_BASIS or row["source"] != SOURCE:
                raise ValueError("Flavell event basis/source mismatch")
            assert ari is not None
            event = int(ari)
            if nominal != AEPS[ARIS.index(event)] or annual == nominal or row["request_id"]:
                raise ValueError("Flavell nominal event mismatch")
            if status in {"RFFE_INPUT_UNAVAILABLE", "RFFE_NOT_IMPORTED", "EXTERNAL_RESULT_REVIEW"}:
                raise ValueError("Flavell status mismatch")
        key = cid, method, event
        if key in index:
            raise ValueError(f"duplicate event: {key}")
        value, lo, hi = (flow_number(row, field) for field in ("flow_m3s", "lower_m3s", "upper_m3s"))
        if (status in RESULT_STATUSES) != (value is not None):
            raise ValueError("flow/status mismatch")
        if (lo is None) != (hi is None) or (lo is not None and (hi is None or value is None or not lo <= value <= hi)):
            raise ValueError("invalid uncertainty bounds")
        if method != "ARR_RFFE" and lo is not None:
            raise ValueError("unexpected Flavell bounds")
        if status in BLOCKED_STATUSES and not row["reason"]:
            raise ValueError("blocked flow lacks reason")
        if not row["source"]:
            raise ValueError("missing flow source")
        index[key] = n, row
    expected = {(cid, m, e) for cid in ids for m in METHODS for e in (AEPS if m == "ARR_RFFE" else ARIS)}
    if set(index) != expected:
        raise ValueError("incomplete event grid; missing events must be explicit source rows")
    for ari in ARIS:
        if (
            len(
                {
                    number(index[cid, method, ari][1]["aep_percent"], "annual AEP")
                    for cid in ids
                    for method in METHODS[:2]
                }
            )
            != 1
        ):
            raise ValueError("inconsistent Flavell annual AEP for identical source ARI")
    return index


def source_text_matches(raw: object, csv_value: str) -> bool:
    """Respect PR #5 CSV escaping without rewriting source text in the workbook."""
    return isinstance(raw, str) and (
        raw == csv_value or (raw.lstrip().startswith(("=", "+", "-", "@")) and "'" + raw == csv_value)
    )


def trace_sheet(data: bytes, catchments: list[Row], index: dict[tuple[str, str, int], tuple[int, Row]]) -> Sheet:
    by_id = {row["catchment_id"]: row for row in catchments}
    ids = list(by_id)
    records = decode_json(data)
    if not isinstance(records, list):
        raise ValueError("calculation trace must be an array")
    present: set[tuple[str, str]] = set()
    output: list[tuple[Cell, ...]] = []
    for i, raw in enumerate(cast(list[object], records), 1):
        record = obj(raw, "trace")
        cid, method = record.get("catchment_id"), record.get("method")
        if not isinstance(cid, str) or not isinstance(method, str) or cid not in ids or method not in METHODS[:2]:
            raise ValueError("unknown trace identity")
        if (cid, method) in present:
            raise ValueError("duplicate trace key")
        present.add((cid, method))
        trace_input = obj(record.get("input"), "trace input")
        if set(trace_input) != set(CATCHMENT_FIELDS) or any(
            not source_text_matches(trace_input[field], by_id[cid][field]) for field in CATCHMENT_FIELDS
        ):
            raise ValueError("trace/catchment input mismatch")
        warnings = record.get("warnings")
        if not isinstance(warnings, list) or not all(isinstance(w, str) for w in cast(list[object], warnings)):
            raise ValueError("invalid trace warning list")
        warning_text = " | ".join(cast(list[str], warnings))
        blocked = obj(record.get("blocked_events"), "blocked events")
        flows = obj(record.get("flows_m3s_by_ari"), "trace flows")
        if set(flows) - {str(a) for a in ARIS} or record.get("source") != SOURCE:
            raise ValueError("unsupported trace event/source")
        for ari in ARIS:
            row = index[cid, method, ari][1]
            trace_value = flows.get(str(ari))
            if isinstance(trace_value, bool) or trace_value != flow_number(row, "flow_m3s"):
                raise ValueError("flow/trace mismatch")
            status, reason = record.get("status"), record.get("reason")
            if row["status"] == "OUTSIDE_FACTOR_TABLE" and flows and str(ari) in blocked and trace_value is None:
                status, reason = "OUTSIDE_FACTOR_TABLE", blocked[str(ari)]
            if row["status"] != status or not source_text_matches(reason, row["reason"]):
                raise ValueError("flow/trace status or reason mismatch")
            if not source_text_matches(warning_text, row["warnings"]):
                raise ValueError("flow/trace warning mismatch")
        for path, value in flatten(record):
            output.append((i, cid, method, path, value, type(value).__name__))
    if present != {(cid, m) for cid in ids for m in METHODS[:2]}:
        raise ValueError("incomplete calculation traces")
    return tab(
        "Calculation Trace",
        "Calculation records JSON; one-based record number and JSON pointer; raw inputs and intermediates.",
        ("source_trace_record", "catchment_id", "method", "json_pointer", "value", "value_type"),
        output,
    )


METHOD_LABELS = {
    METHODS[0]: "Flavell (2000)",
    METHODS[1]: "Flavell (2006)",
    METHODS[2]: "RFFE",
    COMPARISON: "RFFP max (diagnostic)",
}

# Explicit display labels, without changing the source status codes.
STATUS_LABELS = {
    "CALCULATED_REVIEW": "Calculated; review",
    "EXTRAPOLATED_REVIEW": "Extrapolated; review",
    "EXTERNAL_RESULT_REVIEW": "Imported; review",
    "DIAGNOSTIC_REVIEW": "Diagnostic only",
    "MISSING_INPUT": "Missing input",
    "INVALID_INPUT": "Invalid input",
    "INVALID_RESULT": "Invalid result",
    "INVALID_NUMERIC_RESULT": "Invalid numeric result",
    "UNSUITABLE_REGION": "Unsuitable region",
    "UNSUITABLE_SLOPE": "Unsuitable slope",
    "OUTSIDE_SAMPLE": "Outside sample",
    "OUTSIDE_FACTOR_TABLE": "Outside factor table",
    "NON_MONOTONIC": "Non-monotonic results",
    "RFFE_INPUT_UNAVAILABLE": "RFFE input unavailable",
    "RFFE_NOT_IMPORTED": "RFFE not imported",
    "UNAVAILABLE": "Unavailable",
    "READY_FOR_REVIEW": "Ready for review",
}


def summary_review(values: tuple[Cell, ...], statuses: tuple[str, ...], warning: bool) -> str:
    """Compact diagnostic coverage; no engineering conclusion or substitution."""
    available = sum(v is not None for v in values)
    labels = list(dict.fromkeys(STATUS_LABELS.get(status, status) for status in statuses))
    if available == len(values):
        summary_text = "; ".join(labels)
    elif available == 0:
        summary_text = "No results: " + "; ".join(labels)
    else:
        summary_text = f"{available}/{len(values)} available: " + "; ".join(labels)
    if warning:
        summary_text += "; see warnings"
    return summary_text


def summary(
    ids: list[str],
    index: dict[tuple[str, str, int], tuple[int, Row]],
    *,
    rffe: bool,
    comparison: Sheet | None = None,
) -> Sheet:
    events = AEPS if rffe else ARIS
    methods = METHODS[2:] if rffe else METHODS[:2]
    output: list[tuple[Cell, ...]] = []
    comp_index: dict[tuple[Cell, Cell], dict[str, Cell]] = {}
    if comparison is not None:
        for record in comparison.rows:
            data = dict(zip(comparison.columns, record, strict=True))
            comp_index[data["catchment_id"], data["source_ari_years"]] = data
    for cid in ids:
        for method in methods:
            children = [index[cid, method, e] for e in events]
            values = tuple(flow_number(row, "flow_m3s") for _, row in children)
            statuses = tuple(row["status"] for _, row in children)
            output.append(
                (
                    cid,
                    method,
                    *values,
                    summary_review(values, statuses, any(row["warnings"] for _, row in children)),
                    *statuses,
                    "Flows",
                    ", ".join(str(n) for n, _ in children),
                )
            )
        if comparison is not None:
            comparisons = [comp_index[cid, e] for e in events]
            values = tuple(row["combined_flow_m3s"] for row in comparisons)
            statuses = tuple(str(row["comparison_status"]) for row in comparisons)
            output.append(
                (
                    cid,
                    COMPARISON,
                    *values,
                    summary_review(values, statuses, True),
                    *statuses,
                    "Optional RFFP Max",
                    ", ".join(str(row["source_csv_record"]) for row in comparisons),
                )
            )
    suffix = "annual_AEP_pct" if rffe else "source_ARI_yr"
    return tab(
        "RFFE Summary" if rffe else "Flavell Summary",
        "Annual AEP (%). Peak flow (m³/s). Review only. Blank = unavailable. Expand + for audit details."
        if rffe
        else "Source ARI (years), NOT exact annual AEP. Peak flow (m³/s). Review only. Blank = unavailable. RFFP max is diagnostic only. Expand + for audit.",
        (
            "catchment_id",
            "method",
            *(f"Q_{e}_{suffix}_m3s" for e in events),
            "summary_review",
            *(f"status_{e}_{suffix}" for e in events),
            "source_table",
            "flow_csv_records",
        ),
        output,
    )


def comparison_tab(
    directory: Path,
    source_manifest: dict[str, object],
    source_sha: str,
    index: dict[tuple[str, str, int], tuple[int, Row]],
) -> tuple[Sheet, dict[str, object], str]:
    name = "pilbara_rffp_comparison.csv"
    manifest, comparison_sha, files = read_bound(directory, "comparison_manifest.json", (name,))
    if (
        manifest.get("comparison_version") != VERSION
        or manifest.get("comparison") != COMPARISON
        or manifest.get("source_workflow_version") != VERSION
        or manifest.get("engineering_status") != "INPUT_ENGINEERING_REVIEW_UNVERIFIED"
        or manifest.get("units") != "m3/s"
        or manifest.get("source_manifest_sha256") != source_sha
        or manifest.get("source_output_hashes") != source_manifest.get("outputs")
        or manifest.get("source_input_sha256") != source_manifest.get("input_sha256")
        or manifest.get("source_allow_extrapolation") != source_manifest.get("allow_extrapolation")
    ):
        raise ValueError("unsupported or mismatched comparison manifest")
    rows = rows_from(files[name], COMPARISON_FIELDS)
    check_counts(manifest, rows, "comparison_status")
    seen: set[tuple[str, int]] = set()
    output: list[tuple[Cell, ...]] = []
    numeric_fields = {
        "source_ari_years",
        "nominal_aep_percent",
        "aep_percent",
        "flow_2000_m3s",
        "flow_2006_m3s",
        "combined_flow_m3s",
        "source_row_2000",
        "source_row_2006",
    }
    for n, row in enumerate(rows, 1):
        cid = row["catchment_id"]
        ari = number(row["source_ari_years"], "ARI")
        if ari not in ARIS or row["comparison"] != COMPARISON or row["aep_convention"] != ARI_BASIS:
            raise ValueError("unsupported comparison event")
        e = int(ari)
        if (cid, e) in seen or (cid, METHODS[0], e) not in index:
            raise ValueError("duplicate or unknown comparison identity")
        seen.add((cid, e))
        if (
            row["source_manifest_sha256"] != source_sha
            or row["source_flow_csv_sha256"] != obj(source_manifest["outputs"], "outputs")["flow_comparison.csv"]
            or row["input_sha256"] != source_manifest["input_sha256"]
            or row["engineering_status"] != "INPUT_ENGINEERING_REVIEW_UNVERIFIED"
        ):
            raise ValueError("comparison row provenance mismatch")
        if number(row["nominal_aep_percent"], "nominal AEP") != AEPS[ARIS.index(e)]:
            raise ValueError("comparison nominal event mismatch")
        for suffix, method in zip(("2000", "2006"), METHODS[:2], strict=True):
            child_number, child = index[cid, method, e]
            if number(row[f"source_row_{suffix}"], "child record") != child_number:
                raise ValueError("comparison child pointer mismatch")
            if any(row[f"{field}_{suffix}"] != child[field] for field in ("status", "reason", "warnings")):
                raise ValueError("comparison child metadata mismatch")
            value = flow_number(row, f"flow_{suffix}_m3s")
            if value is not None and (
                value != flow_number(child, "flow_m3s") or child["status"] != "CALCULATED_REVIEW"
            ):
                raise ValueError("comparison child flow mismatch")
        selected = flow_number(row, "combined_flow_m3s")
        status = row["comparison_status"]
        if status not in {"UNAVAILABLE", "DIAGNOSTIC_REVIEW"} or (selected is not None) != (
            status == "DIAGNOSTIC_REVIEW"
        ):
            raise ValueError("comparison status/flow mismatch")
        if status == "UNAVAILABLE" and (not row["reason"] or row["controlling_method"]):
            raise ValueError("unavailable comparison missing reason or unexpected controller")
        if status == "DIAGNOSTIC_REVIEW":
            if (
                row["controlling_method"] not in {*METHODS[:2], "BOTH"}
                or not row["flow_2000_m3s"]
                or not row["flow_2006_m3s"]
            ):
                raise ValueError("comparison lacks eligible child/controller")
            if number(row["aep_percent"], "comparison AEP") != number(
                index[cid, METHODS[0], e][1]["aep_percent"], "source AEP"
            ):
                raise ValueError("comparison annual AEP mismatch")
            # Check the declared controller pointer, not the maximum rule (owned by PR #19).
            controlled = ("2000", "2006") if row["controlling_method"] == "BOTH" else (row["controlling_method"][-4:],)
            if any(selected != flow_number(row, f"flow_{suffix}_m3s") for suffix in controlled):
                raise ValueError("comparison declared controller/value mismatch")
        output.append(
            (
                n,
                *(
                    number(row[f], f, optional=True) if f in numeric_fields else text_cell(row[f])
                    for f in COMPARISON_FIELDS
                ),
            )
        )
    if seen != {(cid, event) for cid, method, event in index if method == METHODS[0]}:
        raise ValueError("incomplete comparison grid")
    return (
        tab(
            "Optional RFFP Max",
            "Copied diagnostic workbook convention only; NOT a published method or design selection.",
            ("source_csv_record", *COMPARISON_FIELDS),
            output,
        ),
        manifest,
        comparison_sha,
    )


def prepare(source: Path, comparison: Path | None = None) -> Report:
    """Validate and read exact frozen source bytes; never change files or query external services."""
    manifest, manifest_sha, files = read_bound(source, "run_manifest.json", FILES)
    if (
        manifest.get("workflow_version") != VERSION
        or manifest.get("engineering_status") != SOURCE_STATUS
        or manifest.get("source_reference") != SOURCE
        or not isinstance(manifest.get("allow_extrapolation"), bool)
    ):
        raise ValueError("unsupported run manifest version or source")
    valid_hash(manifest.get("input_sha256"))
    if manifest.get("rffe_import_sha256") is not None:
        valid_hash(manifest["rffe_import_sha256"])
    catchments = rows_from(files["catchments.csv"], CATCHMENT_FIELDS)
    ids = [r["catchment_id"] for r in catchments]
    if (
        not ids
        or any(not cid for cid in ids)
        or len({cid.casefold() for cid in ids}) != len(ids)
        or manifest.get("catchments") != len(ids)
    ):
        raise ValueError("missing, duplicate or inconsistent catchment identities")
    flows = rows_from(files["flow_comparison.csv"], FLOW_FIELDS)
    counts = check_counts(manifest, flows, "status")
    index = check_flows(flows, ids)
    flow_numeric = {"source_ari_years", "nominal_aep_percent", "aep_percent", "flow_m3s", "lower_m3s", "upper_m3s"}
    catch_numeric = {f for f in CATCHMENT_FIELDS if f.endswith(("_km2", "_deg", "_km", "_m_per_km", "_mm"))}
    notes: list[tuple[Cell, ...]] = [
        ("Engineering status", REPORT_STATUS),
        (
            "Start here",
            "Flavell Summary and RFFE Summary show peak flows and one review column. Catchments lists core input attributes.",
        ),
        ("Probability basis", "Flavell source ARI and RFFE annual AEP are not exact equivalents."),
        ("Missing values", "Amber blank flow cells mean unavailable, not zero. See status/reason in Flows."),
        (
            "Audit detail",
            "Use the + outline above grouped columns to expand original event statuses, sources and record IDs. All worksheets remain visible.",
        ),
        (
            "Traceability",
            "CSV record numbers are one-based, header excluded; JSON record numbers are one-based. Source files retain exact method and status codes.",
        ),
        ("Authority", "Frozen CSV/JSON and source manifests are authoritative; Excel is presentation only."),
        (
            "Comparison",
            "Optional maximum not supplied"
            if comparison is None
            else "Supplied diagnostic comparison only; no design recommendation.",
        ),
        (
            "Source verification",
            "Artifact SHA-256, supported schema, identities, rows and statuses checked. Not engineering acceptance.",
        ),
        ("Catchments", len(ids)),
        ("Flow rows", len(flows)),
    ]
    notes.extend(
        (f"Flow status: {STATUS_LABELS.get(status, status)}", count) for status, count in sorted(counts.items())
    )
    notes.extend(
        (
            f"Rows with warnings: {METHOD_LABELS[method]}",
            sum(bool(r["warnings"]) for r in flows if r["method"] == method),
        )
        for method in METHODS
    )
    sheets = [
        summary(ids, index, rffe=False),
        summary(ids, index, rffe=True),
        tab(
            "Flows",
            "Peak flow and reported bounds in m3/s; AEP columns are percentages (0-100), not fractions. No recomputation.",
            ("source_csv_record", *FLOW_FIELDS),
            [
                (n, *(number(r[f], f, optional=True) if f in flow_numeric else text_cell(r[f]) for f in FLOW_FIELDS))
                for n, r in enumerate(flows, 1)
            ],
        ),
        tab(
            "Catchments",
            "Original input fields and provenance. Invalid numeric input text retained; review source status.",
            ("source_csv_record", *CATCHMENT_FIELDS),
            [
                (n, *(raw_number(r[f], f) if f in catch_numeric else text_cell(r[f]) for f in CATCHMENT_FIELDS))
                for n, r in enumerate(catchments, 1)
            ],
        ),
        trace_sheet(files["calculation_records.json"], catchments, index),
    ]
    request_fields = ("catchment_id", "request_id", "status", "reason")
    requests = rows_from(files["rffe_request_manifest.csv"], request_fields)
    if len(requests) != len(ids) or {r["catchment_id"] for r in requests} != set(ids):
        raise ValueError("RFFE request manifest coverage mismatch")
    by_request = {r["catchment_id"]: r for r in requests}
    ready: set[str] = set()
    for cid, entry in by_request.items():
        if entry["status"] == "READY_FOR_REVIEW":
            valid_hash(entry["request_id"])
            if entry["reason"]:
                raise ValueError("ready RFFE request has unexpected reason")
            ready.add(cid)
        elif entry["status"] != "UNAVAILABLE" or entry["request_id"] or not entry["reason"]:
            raise ValueError("invalid RFFE request status")
    for r in flows:
        if r["method"] == "ARR_RFFE":
            entry = by_request[r["catchment_id"]]
            if r["request_id"] != entry["request_id"] or (
                (entry["status"] == "UNAVAILABLE") != (r["status"] == "RFFE_INPUT_UNAVAILABLE")
            ):
                raise ValueError("RFFE request identity/status mismatch")
    rffe_inputs = rows_from(
        files["input_catchments.csv"], ("Catchment", "AreaKm2", "OutletX", "OutletY", "CentroidX", "CentroidY")
    )
    if len(rffe_inputs) != len(ready) or {r["Catchment"] for r in rffe_inputs} != ready:
        raise ValueError("RFFE input coverage mismatch")
    templates = rows_from(
        files["rffe_review_template.csv"],
        ("catchment_id", "request_id", "aep_percent", "flow_m3s", "lower_m3s", "upper_m3s", "source"),
    )
    if (
        len(templates) != len(ready) * len(AEPS)
        or {(r["catchment_id"], r["aep_percent"]) for r in templates}
        != {(cid, str(aep)) for cid in ready for aep in AEPS}
        or any(
            r["request_id"] != by_request[r["catchment_id"]]["request_id"]
            or any(r[f] for f in ("flow_m3s", "lower_m3s", "upper_m3s", "source"))
            for r in templates
        )
    ):
        raise ValueError("RFFE review template identity or coverage mismatch")
    sheets.append(
        tab(
            "RFFE Requests",
            "Request identifiers and reasons; no retrieval or independent service validation.",
            ("source_csv_record", *request_fields),
            [(n, *(text_cell(r[f]) for f in request_fields)) for n, r in enumerate(requests, 1)],
        )
    )
    provenance: list[tuple[Cell, ...]] = [
        ("run_manifest.json", "/sha256", manifest_sha),
        *(("run_manifest.json", key, value) for key, value in flatten(manifest)),
    ]
    comparison_sha = None
    if comparison is not None:
        compare, cm, comparison_sha = comparison_tab(comparison, manifest, manifest_sha, index)
        sheets[0] = summary(ids, index, rffe=False, comparison=compare)
        sheets.insert(4, compare)
        provenance.extend(
            [
                ("comparison_manifest.json", "/sha256", comparison_sha),
                *(("comparison_manifest.json", key, value) for key, value in flatten(cm)),
            ]
        )
    # The report opens directly on the compact peak-flow table.
    sheets.insert(2, tab("Review", REPORT_STATUS, ("item", "evidence_or_count"), notes))
    sheets.sort(
        key=lambda sheet: (
            "Flavell Summary",
            "RFFE Summary",
            "Review",
            "Catchments",
            "Flows",
            "Optional RFFP Max",
            "Calculation Trace",
            "RFFE Requests",
        ).index(sheet.name)
    )
    sheets.append(
        tab(
            "Provenance",
            "Manifest fields and source digests; retain original artifacts with the workbook.",
            ("manifest", "json_pointer", "value"),
            provenance,
        )
    )
    return Report(
        tuple(sheets), manifest_sha, comparison_sha, {name: sha(data) for name, data in files.items()}, counts
    )
