# Regional flow Excel reporting (experimental)

**For engineering review only.** This is a presentation layer for completed, offline regional-flow runs; it does not perform hydrological regressions, change the source inputs, contact RFFE/ARR, choose a design flow or establish engineering acceptance.

## Supported source contract

- PR [#5](https://github.com/phantom-branch/improvement-opportunities/pull/5), reviewed head `cf0d2c33d722a2b35d146565d16908239f6b4159`, workflow `0.1.0-review`. Supply a complete directory containing `run_manifest.json` and its six bound CSV/JSON outputs. Keep all of them with the report. The input and RFFE-import hashes are recorded by the producer; those original files are not recovered or independently authenticated by this tool.
- Optional PR [#19](https://github.com/phantom-branch/improvement-opportunities/pull/19), head `472874eecedc9c4c07a6836e7b8f44075ad4aa5b`, comparison `0.1.0-review`. Supply a complete `comparison_manifest.json` and its bound comparison CSV for exactly the same run. The diagnostic maximum is copied, not recalculated. Omit the option if there is no qualified comparison. No replacement flow or method recommendation is generated.
- The upstream PRs are not merged prerequisites of this standalone snapshot reader. Recheck their final schema and retest integration before promotion. A future schema/version, incomplete grid or inconsistent trace fails explicitly instead of being guessed.

## Installation and use

Python 3.11–3.15 is the compatibility target. An authorised engineer can use a reviewed wheel or download the review branch ZIP from GitHub (no repository clone needed). Extract it to a local approved workspace, create/activate an approved Python environment, then run from the extracted root:

```powershell
python -m pip install .
python -m pip install openpyxl==3.1.5
```

Or install an owner-approved built wheel instead of `pip install .`. The report writer requires separately installed openpyxl (MIT; 3.1.5 tested); the source validation is standard-library-only. No global project dependency, CI change or shared Excel exporter change is required. Use organisational approval for external packages and distribution.

Run (paths shown in PowerShell, one line):

```powershell
python -m improvement_opportunities.regional_flow_reporting --source "C:\review\flow-run" --output "C:\review\flow-report"
```

Optional diagnostic maximum:

```powershell
python -m improvement_opportunities.regional_flow_reporting --source "C:\review\flow-run" --comparison "C:\review\comparison-run" --output "C:\review\flow-report-with-max"
```

The output parent must already exist; the output directory must not exist and must be outside the source directories. Any missing/corrupt/unsupported source, inconsistent counts or schema, unavailable writer or incompatible cell causes a nonzero exit. Validation and workbook round trip take place before publication. An interrupted publication may leave an incomplete output directory; **no report is complete without its report manifest and matching XLSX hash**. Never clear an existing directory automatically. Choose a new output path.

### Try the bundled synthetic example

From the archive root:

```powershell
python -m improvement_opportunities.regional_flow_reporting --source tests/fixtures/regional-flow-reporting/run --comparison tests/fixtures/regional-flow-reporting/comparison --output local-report-example
```

A generated example workbook and manifest are already available under [the example fixture](../../tests/fixtures/regional-flow-reporting/example/). The synthetic values are invented test cases, not project or service data. For developer validation, install the dev extra and run:

```powershell
python -m pip install -e ".[dev]"
python -m pip install openpyxl==3.1.5
python -m pytest tests/regional_flow_reporting
```

The four workbook-specific tests skip on environments without the optional writer. The remaining source contract and file safety tests still run. Do not interpret skipped workbook tests as XLSX qualification.

## Workbook layout and audit contract

All worksheets are snapshots, **not a spreadsheet calculation model**. No formulas or executable hyperlinks; all source strings are literal. Flow units are m³/s; numeric percentages use 0–100 (e.g. 50 means 50%, not 0.50). Report layout version `0.1.1-review` opens on **Flavell Summary**. Each summary defaults to nine visible columns: Catchment, Method, six event flows and a concise Review column. The optional diagnostic RFFP maximum appears as a third Flavell row where supplied, without changing its meaning. Friendly method/status labels and unit-labelled headings replace source-code-style text in the main view. Flows of at least 1 m³/s display to one decimal (stored precision unchanged); detail sheets show three decimals. Smaller values use finer or scientific display. Amber blanks remain genuinely unavailable, not zeros. Thin separators distinguish catchments.

**Expand audit details:** click the + above a grouped column range (or use the Excel outline level buttons). Original event status codes, identifiers, probability fields, evidence sources, warnings and record pointers remain present in the workbook, not deleted. All sheets remain visible. On expanding, use the formula bar or AutoFit row height for lengthy audit text; default print areas cover the compact view. Filters and frozen headings are available. The canonical machine-readable fields and source codes remain in the source CSV/JSON, and the friendly labels are display-only aliases; use the expanded code columns/trace and original files for exact audit.

| Sheet | Content and source pointer |
|---|---|
| Flavell Summary | Flavell 2000/2006 peak flows at source partial-series ARIs 2, 5, 10, 20, 50 and 100 years; optional diagnostic RFFP maximum; one review column; grouped event statuses and one-based source table/record pointers |
| RFFE Summary | Separately presented annual AEPs 50, 20, 10, 5, 2, 1%; imported results only, review and grouped event statuses/pointers |
| Review | Engineering review status, counts, missing-value/probability rules, warning counts and audit instructions |
| Optional RFFP Max | Optional PR #19 diagnostic comparison CSV, both child flows/statuses/warnings, controller, reason, source row numbers/hashes. No recommendation or uncertainty bound implied |
| Flows | Every source record, including exact source ARI, nominal AEP label, producer's converted/reported annual AEP, basis, flow, lower/upper bounds if present, review status, reason, warning, reference and RFFE request ID |
| Catchments | Eight visible columns: catchment, region, area, mainstream, EAS, MAR, 12 h and 24 h rainfall. Coordinate/CRS, region evidence, slope method and source evidence in expandable columns; invalid numeric input text stays text |
| Calculation Trace | Every JSON leaf under its one-based calculation record and JSON Pointer path; raw inputs, intermediate values, coefficients, blocked events, warning/status and source. Empty string renders blank; value type distinguishes string/null; empty arrays/objects recorded as `[]`/`{}` |
| RFFE Requests | Original request status, ID and reason; request inputs and review template stay with source CSVs |
| Provenance | Run and optional comparison manifest fields, SHA-256 values, original references and probability note |

The source row number is **one-based data record number (header excluded)**, not worksheet row or necessarily physical CSV line. Flow records join to calculation trace by catchment and Flavell method; optional comparison records retain the two source flow record numbers. Blank numeric cells represent unavailable values, with explicit source status and reason; no zero substitution. Invalid catchment input text remains visible. An RFFE missing confidence interval stays blank; no inferred bounds.

Flavell source ARIs are partial-series recurrence intervals. Their nominal labels (e.g. 2 years → nominal 50%) are not equal to the annual probabilities computed by PR #5 under its Poisson assumption (2 years → approximately 39.3469%). RFFE is reported at annual AEP. Do not use the nominal labels to imply equivalent probability. The report copies values and conventions, not hydrologic calculations. Primary method reference retained in source: Flavell (2012), DOI [10.7158/W11-865.2012.16.1](https://doi.org/10.7158/W11-865.2012.16.1); comparison workbook/version and cell references retained from PR #19. No third-party workbook content is copied.

The separate `report_manifest.json` records the exact workbook SHA-256, source/optional comparison manifest hashes, all source output hashes, source status counts, sheet data-row counts, writer version, and round-trip tolerance. No client or confidential inputs should ever be committed or attached to a public review.

## Validation and limitations

- Reads exact bytes once, verifies each source artifact SHA-256, versions, exact CSV headers, identity/grid/status/row counts, Flavell event-basis consistency, trace-flow/catchment/status/warning agreement, RFFE request/template coverage, comparison provenance and source pointer/declared controller agreement. Does not repeat PR #5 equations, recompute the #19 maximum, establish genuine provider provenance or validate engineering suitability.
- Reopens the staged XLSX, verifies all header/data cell values and types, sheet dimensions, frozen panes, filters, absence of formulas/errors/hyperlinks/external workbook links, and ZIP integrity. Numerics compare at relative tolerance 1e-14, zero absolute tolerance (including very small coefficients); Excel uses approximately 15 significant digits. Excel display rounding does not change stored values. All stored original fields (including the grouped raw IDs/status codes) and blank-vs-zero match exactly; source bytes are authoritative for exact decimal precision and original empty text. Reject over-limit or illegal text and sheets rather than truncating/falling back. Semantic reproduction is required, not byte-identical XLSX ZIP timestamps.
- No native Windows Excel execution in development environment. Before approval open the bundled sample **and a locally authorised project run** in native Excel, check no repair warning, each filter/frozen heading, outline expand/collapse and preserved raw audit fields, visible review flag, readable column wrapping, trace pointers, numeric precision, event basis and blanks; compare against the authoritative CSV/JSON and record Excel version, date, reviewer and exceptions. Do not upload local results to public GitHub.
- This work does not qualify the upstream methods, RFFE service, catchment delineation, GIS/EAS inputs, region classification or project results. Do not merge or promote until approved by Ryan.

See [Issue #10 work record](../work/issue-10-regional-flow-reporting.md) for reuse assessment and test evidence.
