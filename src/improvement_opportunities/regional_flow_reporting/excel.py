"""Report-specific XLSX adapter with literal text, round-trip verification and no clobber."""

from __future__ import annotations

import json
import re
from importlib import import_module
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, cast
from zipfile import ZipFile

from .report import BLOCKED_STATUSES, REPORT_STATUS, VERSION, Cell, Report, Sheet, prepare, sha

NAME = "regional_flow_report.xlsx"
MANIFEST = "report_manifest.json"
HEADER_ROW = 4
MAX_ROWS = 1_048_576
MAX_COLUMNS = 16_384
# Relative precision allowance for Excel's approximately 15 significant digits.
REL_TOL = 1e-14


def dependencies() -> Any:
    """Keep the optional writer outside the repository-wide dependency set."""
    try:
        return import_module("openpyxl")
    except ImportError as exc:
        raise ValueError("XLSX export requires approved openpyxl 3.1.5; see the report README") from exc


def literal(value: Cell) -> Cell:
    if isinstance(value, str):
        if len(value.encode("utf-16-le")) // 2 > 32767 or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value):
            raise ValueError("text exceeds Excel's cell limit or contains illegal XML controls")
        return value or None
    return value


def put(cell: Any, value: Cell) -> None:
    """Do not let openpyxl infer formulas or error cells from untrusted source strings."""
    value = literal(value)
    cell.value = value
    if isinstance(value, str):
        cell.data_type = "s"


def expected_rows(sheet: Sheet) -> tuple[tuple[Cell, ...], ...]:
    return (sheet.columns, *sheet.rows)


def same(actual: Cell, expected: Cell) -> bool:
    expected = literal(expected)
    if isinstance(expected, bool):
        return isinstance(actual, bool) and actual == expected
    if isinstance(expected, (int, float)):
        return (
            isinstance(actual, (float, int))
            and not isinstance(actual, bool)
            and isclose(actual, expected, rel_tol=REL_TOL, abs_tol=0.0)
        )
    return actual == expected and (expected is not None or actual is None)


def write_workbook(report: Report, path: Path) -> str:
    """Create and independently reopen the source snapshot in a private staging directory."""
    if path.exists():
        raise FileExistsError(path)
    xlsx = dependencies()
    styles: Any = import_module("openpyxl.styles")
    utils: Any = import_module("openpyxl.utils")
    book = xlsx.Workbook()
    book.remove(book.active)
    book.properties.creator = "Regional Flow Reporting (experimental)"
    book.properties.title = "Regional flow comparison — engineering review required"
    for sheet in report.sheets:
        if len(sheet.rows) + HEADER_ROW > MAX_ROWS or len(sheet.columns) > MAX_COLUMNS:
            raise ValueError(f"{sheet.name}: exceeds Excel limits; no alternate format silently substituted")
        ws = book.create_sheet(sheet.name)
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = "C5" if len(sheet.columns) > 3 else "B5"
        ws.sheet_view.zoomScale = 85
        put(ws.cell(1, 1), sheet.name)
        ws.cell(1, 1).font = styles.Font(name="Calibri", size=14, bold=True, color="17324D")
        ws.row_dimensions[1].height = 22
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=min(len(sheet.columns), 6))
        put(ws.cell(2, 1), sheet.note)
        ws.cell(2, 1).font = styles.Font(name="Calibri", size=10, bold=True, color="9C0006")
        ws.cell(2, 1).alignment = styles.Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[2].height = 38
        ws.row_dimensions[HEADER_ROW].height = 36
        for col, label in enumerate(sheet.columns, 1):
            values = [r[col - 1] for r in sheet.rows]
            width = min(
                62, max(14, len(label) + 2, max((min(60, len(str(v))) for v in values if v is not None), default=0))
            )
            if label.startswith("Q_"):
                width = 19
            if label.startswith("status"):
                width = max(23, min(width, 30))
            ws.column_dimensions[utils.get_column_letter(col)].width = width
        for n, row in enumerate(expected_rows(sheet), HEADER_ROW):
            if len(row) != len(sheet.columns):
                raise ValueError(f"{sheet.name}: ragged presentation row")
            lines = 1
            for col, value in enumerate(row, 1):
                cell = ws.cell(n, col)
                put(cell, value)
                cell.font = styles.Font(name="Calibri", size=10, color="243746")
                cell.alignment = styles.Alignment(vertical="center", wrap_text=True)
                label = sheet.columns[col - 1]
                if n == HEADER_ROW:
                    cell.fill = styles.PatternFill("solid", fgColor="D9E5ED")
                    cell.font = styles.Font(name="Calibri", size=10, bold=True, color="17324D")
                elif isinstance(value, float):
                    # Display readable flow precision; never round stored numbers.
                    if value != 0.0 and abs(value) < 0.0001:
                        cell.number_format = "0.000000E+00"
                    elif label.startswith("Q_") or label.endswith("_m3s"):
                        cell.number_format = "#,##0.000"
                    else:
                        cell.number_format = "General"
                elif value is None and label.startswith("Q_"):
                    cell.fill = styles.PatternFill("solid", fgColor="FFF0CF")
                elif isinstance(value, str) and ("status" in label or value == REPORT_STATUS):
                    if value in {"CALCULATED_REVIEW", "EXTERNAL_RESULT_REVIEW", "DIAGNOSTIC_REVIEW"}:
                        cell.fill = styles.PatternFill("solid", fgColor="EAF0F4")
                    elif (
                        value in BLOCKED_STATUSES
                        or value.endswith("_REVIEW")
                        or value in {REPORT_STATUS, "UNAVAILABLE"}
                    ):
                        cell.fill = styles.PatternFill("solid", fgColor="FFF0CF")
                        cell.font = styles.Font(name="Calibri", size=10, bold=True, color="864600")
                if n > HEADER_ROW and isinstance(value, str):
                    width = ws.column_dimensions[utils.get_column_letter(col)].width
                    lines = max(
                        lines, sum(max(1, int(len(line) / max(1, width - 2)) + 1) for line in value.splitlines())
                    )
            if n > HEADER_ROW:
                ws.row_dimensions[n].height = min(240, max(15, lines * 13 + 3))
        ws.auto_filter.ref = (
            f"A{HEADER_ROW}:{utils.get_column_letter(len(sheet.columns))}{HEADER_ROW + len(sheet.rows)}"
        )
        ws.print_title_rows = f"1:{HEADER_ROW}"
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
    book.save(path)
    book.close()
    verify_workbook(report, path)
    return str(xlsx.__version__)


def verify_workbook(report: Report, path: Path) -> None:
    """Verify all headings and data, types, pane/filter structure, and absence of executable cells."""
    xlsx = dependencies()
    with ZipFile(path) as archive:
        if archive.testzip() is not None or any(name.startswith("xl/externalLinks/") for name in archive.namelist()):
            raise ValueError("invalid XLSX ZIP or external links")
    book = xlsx.load_workbook(path, data_only=False, keep_links=False)
    try:
        if book.sheetnames != [s.name for s in report.sheets]:
            raise ValueError("exported sheet names/order mismatch")
        for sheet in report.sheets:
            ws = book[sheet.name]
            if ws.max_row != len(sheet.rows) + HEADER_ROW or ws.max_column != len(sheet.columns):
                raise ValueError(f"{sheet.name}: exported dimensions mismatch")
            if not ws.freeze_panes or not ws.auto_filter.ref or ws.cell(2, 1).value != sheet.note:
                raise ValueError(f"{sheet.name}: missing review controls")
            for row in ws.iter_rows():
                for cell in row:
                    if cell.data_type in {"f", "e"} or getattr(cell, "hyperlink", None):
                        raise ValueError(f"{sheet.name}: unexpected formula, error or hyperlink")
            for n, row in enumerate(expected_rows(sheet), HEADER_ROW):
                for col, expected in enumerate(row, 1):
                    cell = ws.cell(n, col)
                    actual = cast(Cell, cell.value)
                    if not same(actual, expected):
                        raise ValueError(f"{sheet.name}!{cell.coordinate}: exported value/type mismatch")
    finally:
        book.close()


def export(source: Path, output: Path, comparison: Path | None = None) -> Path:
    """New output directory only. Manifest-last publication after successful round trip."""
    physical_output = output.resolve()
    inputs = [source.resolve(), *([comparison.resolve()] if comparison is not None else [])]
    if any(physical_output == p or p in physical_output.parents for p in inputs):
        raise ValueError("output must be outside all source run directories")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not output.parent.is_dir():
        raise ValueError("output parent directory must already exist")
    report = prepare(source, comparison)
    with TemporaryDirectory(prefix="regional-flow-report-") as temporary:
        staged = Path(temporary) / NAME
        writer_version = write_workbook(report, staged)
        data = staged.read_bytes()
        # Validate again before publication; no source updates may slip into the report.
        if prepare(source, comparison) != report:
            raise ValueError("source artifacts changed during export")
        manifest = {
            "report_version": VERSION,
            "engineering_status": REPORT_STATUS,
            "source_manifest_sha256": report.manifest_sha256,
            "source_output_hashes": report.source_hashes,
            "comparison_manifest_sha256": report.comparison_sha256,
            "source_status_counts": report.status_counts,
            "sheet_data_rows": {sheet.name: len(sheet.rows) for sheet in report.sheets},
            "writer": f"openpyxl {writer_version}",
            "roundtrip_relative_tolerance": REL_TOL,
            "outputs": {NAME: sha(data)},
            "native_excel_review": "NOT_PERFORMED",
        }
        output.mkdir(exist_ok=False)
        with (output / NAME).open("xb") as stream:
            stream.write(data)
        with (output / MANIFEST).open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(manifest, indent=2) + "\n")
    return output / NAME
