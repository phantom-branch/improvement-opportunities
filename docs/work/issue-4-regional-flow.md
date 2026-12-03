# Work item — IMP-053 regional flow estimation workflow

- Issue: [#4](https://github.com/phantom-branch/improvement-opportunities/issues/4), implementation follow-on explicitly assigned 3 December 2026.
- Status: bounded **review candidate**, not engineering accepted.
- Target: improvement-opportunities; proposed downstream Ryan Tools only after acceptance and owner approval.
- Base: improvement-opportunities main `1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797`. Local branch `feat/issue-4-regional-flow-workflow`; GitHub ref creation returned 403 (integration reports push=false). No remote branch/PR/main changes. No remote publication.
- Owned paths: `src/improvement_opportunities/regional_flow/`, `tests/regional_flow/`, `tests/fixtures/regional-flow/`, `docs/tools/regional-flow.md`, this work record. No shared config/index/register edits, no new runtime dependencies. PR #2 register and #3 RORB pilot reviewed and independent.
- Purpose: give engineers repeatable first-pass flow comparisons at reporting outlets, with input QA and clear traceability; reduce repeated spreadsheet transcription. Portable offline input-table workflow; native terrain, delineation, extraction and external service acceptance remain separate. Do not represent a full DEM-to-results automation as accepted.
- Acceptance scope: compare existing sources/workbook, implement both reviewed Pilbara variants, verify applicability/missing inputs, produce a comparison CSV and RFFE handoff, independent fixtures, tests, no-clone usage and evidence. Other regional methods/development remain out of scope.

## Discovery and reuse

Current main refs verified 2026-12-03: improvement-opportunities above, [ryan-tools 575409ad](https://github.com/Chain-Frost/ryan-tools/commit/575409ad2a3f0be69ebdd052b54b8fd4aeec2480); 2 and 24 open PRs returned, respectively. Relevant ryan-tools open PRs: [#382 routing QA](https://github.com/Chain-Frost/ryan-tools/pull/382), [#376 terrain](https://github.com/Chain-Frost/ryan-tools/pull/376), [#384 reprojection](https://github.com/Chain-Frost/ryan-tools/pull/384), [#370 WA data acquisition](https://github.com/Chain-Frost/ryan-tools/pull/370), [#366 independent flood-frequency modelling](https://github.com/Chain-Frost/ryan-tools/pull/366), plus [#386 RORB documentation](https://github.com/Chain-Frost/ryan-tools/pull/386). Spatial IFD #351 is merged at inspected main. No Flavell Python results returned by main code search (not proof no other tools exist). Reuse choices and precise upstream handoffs are in the [tool README](../tools/regional-flow.md). No code copied from upstream. The existing workbook is reused as a **reference comparator**, not distributed.

### Primary source and Excel workbook inspection

- Flavell, D. (2012), *Design flood estimation in Western Australia*, Australian Journal of Water Resources 16(1), 1–20, [DOI](https://doi.org/10.7158/W11-865.2012.16.1), §§2.2, 3, 4.1–4.3, printed pp.4–7. Supplied PDF SHA-256 `757d6ccffd2d60251d12ee21ec482f67cf85c3545fe7542c12b1cceeeff06fb2`. Equations, individual numerical coefficients, factor nodes and sample limits independently read from paper and compared to actual workbook. Earlier issue #4 catalogue maps other source methods; none are enabled here.
- [Regional Method Flow v2.xlsx](https://github.com/Chain-Frost/excel-resources/blob/main/workbooks/Regional%20Method%20Flow%20v2.xlsx), Git blob `261fa48e84f14c367cd2a97bddc4f83d0205af77`, actual LFS SHA-256 `8867d72b4a28512d77642cc660e11157b3e05394fcd4f2a343f9800645d1f1a1`, 826473 bytes. Downloaded public LFS object through GitHub media URL, verified hash, inspected actual cells with openpyxl 3.1.5, read-only formulas and separately cached values; no change to workbook or redistribution of its content. No native Excel recalculation. Sheet names below are source locators; no real catchment identifiers/input values retained.
- [ARR RFFE tool](https://rffe.arr-software.org/), [limits](https://rffe.arr-software.org/limits.html), [ARR Data Hub](https://data.arr-software.org/). Context and integration only, not live validation.
- Public-source data and paper redistribution rights must be reviewed before publishing. No third-party PDF, Excel workbook, upstream source, proprietary asset or project data included. Numerical parameters are source-referenced method facts in the private review candidate.

| Workbook evidence | Source comparison and implementation disposition |
| --- | --- |
| RFFP2000 Pilbara!G18:I18, L18:N18 | Eq.1–3 match source incl. reciprocal shape when L²/A < 1. |
| RFFP2000 Pilbara!O18, R18 | Eq.4 and Eq.5 maximum agrees with source; explicit intermediate branches retained. |
| RFFP2000 Pilbara!K5:Q10, J18:K18, P18:Q18 | Table 3 published factors 0.1–100000 km² agree. Workbook computes log10(area) and log10(factor): confirms adopted piecewise log–log interpolation of source's unspecified-axis log interpolation instruction. Workbook J5:J10 adds 0.01 km² beyond source; excluded, no factor extrapolation. |
| RFFP2006 Pilbara!I18:L18, I5:O10, G18:H18, M18:N18 | Eq.8–13 and Table 4 agree, same log–log convention; workbook H5:H10 adds 0.01 node; excluded. No shape in final regressions. |
| RFFP2006 Pilbara!B3:D9; B4 | Workbook reuses 2000 ranges and reports 15 gauges; source §4.2.1 specifies 16 gauges and same factors investigated, not numerical bounds. 2000 ranges used as explicit conservative screening proxy for 2006, not represented as its measured calibration limits. 2000 is author-preferred (§4.3). |
| RFFP2006 Pilbara!Q18:V18 | Separate workbook maximum across both versions is not Eq.8–13 or a prescribed universal combination; deliberately not adopted. |
| Catchments!C3:D3 and D5, F:G | Slope % ×10 yields m/km. Signed source latitude converted to positive south for negative fractional exponents; retain original signed degrees, CRS, exact coordinates. Workbook labels some coordinate axes inconsistently; use explicit lon/lat names. |
| RRM, IFM, RFFP Goldfields, RFFE, IFD, FFs, Summary | Existing overlapping spreadsheet content, not qualified/ported. Distinct method-specific inputs and future review. |

### Source-specific decisions

Both methods use X=A√Se with A km² and Se m/km; centroid latitude positive degrees south, longitude positive degrees east. 2000 Eqs.1–3 use F=max(L²/A,A/L²), Eq.4 no F, Eq.5 Q10 × (13.21 A^0.61)/(8.74 A^0.60), Q20 larger branch. Eqs.6/7 and 12/13 use the corresponding area-dependent factor × correct method's Q20. 2006 Eqs.8–11 use no shape. Piecewise log–log interpolation at published nodes, no extrapolation. Formula structure and exponent trace retained per run. No rainfall multiplier.

The 2000 sample (§4.1.1): A 52.5–7983 km²; L 25.1–375 km; Se 0.84–10.1 m/km; LAT 21.13–23.74 S, LONG 116.61–119.81 E; X 166.7–10971.2; shape 2.10–6.89; MAR 200–350 mm; 12h/50y 138–234 mm and 24h/50y 168.9–279.3 mm. Ranges are empirical sample envelopes rather than physical thresholds. Default outside envelope skip; explicit sensitivity opt-in allowed for otherwise vetted typical catchments. Sample bounds and lookup bounds separate. For 2006 check shared regression input bounds, not length/shape; optional rainfall diagnostic. Missing optional rainfall warns, not assumed. No automatic Pilbara polygon, geographic membership is engineer-confirmed. Geographic coordinates require signed southern latitude/eastern longitude in EPSG:4326; paper datum unknown, not fabricated.

Source §2.2 partial-series ARI, not exactly 100/ARI annual exceedance. Show nominal 50/20/10/5/2/1% and conditional Poisson annual probability, explicit assumption; preserve exact ARI and do not recalculate arbitrary AEP event. RFFE imported annual AEP distinct. Monotonicity checked without sorting/replacing source flows. No silent zero or extrapolation. Source uncertainty, gauge quality, prediction errors and limitations in paper remain applicable; computed flows are not uncertainty bounds or design selections.

## Verification

| Check | Independent basis / tolerance | Actual evidence |
| --- | --- | --- |
| Excel workbook consistency | Six populated complete cached rows per method, all six discharges; same numeric inputs and formula basis. Allow relative 1e-10 or absolute 1e-7 m³/s, only arithmetic parity. | 36 comparisons 2000, max abs 8.6402e-12 m³/s, max relative 2.6894e-14; 36 comparisons 2006, max abs 4.2064e-12, max relative 2.0396e-14. Explicit review/extrapolation for arithmetic equivalence only. No blocked rows. These are cached values, not native recalculation or independent engineering validation. |
| Independent source benchmarks | Decimal arithmetic directly from paper prior to implementation test; table node/midpoint, both Q20 branches, reciprocal shape; frozen synthetic fixture 30 expected flow values, 9 decimals. | pytest compares with 1e-7 absolute or 1e-10 relative; all passed. See fixture README. |
| Lookup/applicability | All published nodes, both table bounds, missing/malformed values, opposite hemisphere, invalid CRS, wrong slope, missing evidence, sample envelope, distinct 2006 optional input, shape inversion, factor refusal, probability, finite/positive values. | Portable automated assertions pass. |
| Workflow | Exact input/output and RFFE schemas, nullable results, request hash stale-match checks, import interval, partial reviewed results, no overwrite, safe IDs, Excel CSV guard, output manifest hashes. | Portable tests pass. |
| CLI reproducibility | Independent example runs Python 3.12 and 3.13; compare comparison CSV bytes. | Byte-identical; 126 rows; 42 calculated review, 42 RFFE not imported, 12 outside sample, 18 missing input, 12 unsuitable region. Counts are synthetic only. |
| Upstream EAS analytic source | Linear profile nonuniform chainage should yield 2 m/km; inspect reverse and depressed outlet. | Ran actual pinned EAS.py calc_slope_ea imported via runpy (Shapely installed in isolated scratch target after missing dependency). Analytical 2.0 m/km; reversed chainage -2.0; depressed intermediate elevation produced 1.666666667 m/km from minimum-elevation normalisation vs 1.0 m/km using outlet reference. Do not auto-adopt on depressed profiles; native review necessary. |
| Native GIS/RFFE/ARR | Reviewed full upstream contributing area, actual network access with authorisation, raw response schema and data version. | Not performed; no native QGIS/GRASS/TUFLOW, external data requests or signed-off project validation. |
| Historical project manual check | Independent holdout with approved data; compare upstream characteristics, conventions and numeric results separately. | Reserved for engineer after freeze; not provided or used. |

### Commands

Python 3.12.16 Linux, project checkout at recorded main plus scoped work. Ruff 0.16.6 (pinned), pytest 9.2.0, strict Pyright 1.1.414 (configured target Python 3.11), build 1.6.1, openpyxl 3.1.5 only for reference inspection.

- `python -m pip install -e .` succeeded.
- `python -m ruff format --check .` succeeded (24 files already formatted).
- `python -m ruff check .` succeeded.
- `python -m pyright` succeeded, no errors or warnings.
- `python -m pytest -q` succeeded: **30 passed**, including framework smoke test. One unrelated installed anyio plugin deprecation warning. No skips.
- `python -m build --no-isolation` succeeded (wheel and sdist); review wheel only delivered with separate tests/fixtures/docs. Fresh disposable Python 3.12 venv: `pip install --no-index --no-deps <review-wheel>` succeeded; CLI smoke from extracted no-clone bundle succeeded and reproduced comparison CSV byte-for-byte. Feature-only tests in the no-clone bundle: 29 passed. Patch checked against separate, clean worktree at recorded base.
- `python -m improvement_opportunities.regional_flow --inputs tests/fixtures/regional-flow/synthetic_catchments.csv --output <new-3.12-folder>` succeeded.
- `PYTHONPATH=src python3.13 -m improvement_opportunities.regional_flow --inputs tests/fixtures/regional-flow/synthetic_catchments.csv --output <new-3.13-folder>` succeeded. Only CLI smoke on 3.13. Python 3.11, Windows and Python 3.14/3.15 not executed; compatibility target only. GitHub CI not triggered.

## Completion / promotion

Deliverable: focused local source branch, documented standard table schema, review-only 2000/2006 methods, offline RFFE input export and reviewed-result import, synthetic dataset/benchmarks, trace/CSV outputs, tests, wheel and uncommitted-to-remote review bundle. The workbook is available and verified; no duplicate upstream calculation code, no new hydrology GIS or downloader routine. Native integration not proven. Repo integration reports read-only and rejected branch creation: source branch/PR cannot be published from this session. Owner can inspect supplied patch and run approved environment; grant integration write access or have authorised local Codex apply the patch to verified current main and open PR for review. Keep issue open. Do not merge or publish to either repository or prepare promotion PR without Ryan's approval, source/licence review and engineering acceptance. Actual Excel summary is Excel-readable CSV (no formatted XLSX in this bounded implementation).


## Windows patch integration review ? 3 December 2026

- Owner-authorised patch application and draft review only; Issue #4 remains open. New branch `feat/issue-4-regional-flow-review`, based on verified current main `1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797`. Patch passed `git apply --check` and was applied with `git am`; no conflicts or shared-file edits. PRs #2 and #3 remain independent.
- Isolated local Windows checkout used because mapped-network file reads produced a bad-file-descriptor collection error. No source or Ryan Tools environment changed. Development dependencies installed in a review virtual environment.
- Actual local verification: Python 3.14.7; pytest 9.2.0: `python -m pytest -q` **30 passed**; Ruff 0.16.6: `python -m ruff format --check .` (24 files formatted) and `python -m ruff check .` pass; Pyright 1.1.414: `python -m pyright` zero errors/warnings; `python -m build` produced sdist and wheel using build 1.6.1; `git diff --check` passes.
- Documented CLI synthetic run succeeds: 126 rows, 42 CALCULATED_REVIEW, 42 RFFE_NOT_IMPORTED, 12 OUTSIDE_SAMPLE, 18 MISSING_INPUT, 12 UNSUITABLE_REGION. Compared every CSV field with the supplied example: text/status fields agree; floating-point serialization differs slightly on Windows/Python 3.14, so byte identity is not claimed. Every numeric difference meets the documented 1e-7 absolute or 1e-10 relative tolerance.
- Only Python 3.14 is installed locally. Python 3.11 remains the hosted CI baseline; 3.15 and native GIS/ARR/live RFFE/Excel acceptance were not run. Earlier package evidence remains historical, not rerun acceptance. Full engineering qualification and source/data-rights review remain outstanding.
- Existing authentication cannot push to the target repository. A fork under the authenticated account provides the branch for a draft PR targeting the original main; this does not change target main. No merge, release, package-index upload or Ryan Tools promotion is authorised or performed.
