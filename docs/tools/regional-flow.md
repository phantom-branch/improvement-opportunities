# Regional flow estimation — review candidate

**Experimental. Calculation-only Pilbara RFFP 2000 and 2006; offline from a reviewed catchment input CSV. Not approved for engineering design, live collection or production.** Issue [#4](https://github.com/phantom-branch/improvement-opportunities/issues/4). Target: improvement-opportunities until Ryan approves promotion.

## Quick start (no repository clone required)

Use the approved office Python 3.11–3.15 environment; this workflow has no runtime dependencies beyond standard Python. Obtain the review ZIP from the authorised owner, extract to a separate review directory. Do not run as administrator. The wheel is for review only, not a published package; do not upload to package indexes.

In PowerShell or a terminal opened in the extracted folder:

```powershell
python --version
python -m pip install --no-index --no-deps ./wheel/improvement_opportunities-0.1.0-py3-none-any.whl
python -m improvement_opportunities.regional_flow --help
python -m improvement_opportunities.regional_flow --inputs tests/fixtures/regional-flow/synthetic_catchments.csv --output trial_01
```

Alternatively, without installing, set the module search path for the terminal, using the included `src`:
PowerShell: `$env:PYTHONPATH = (Resolve-Path ./src).Path`; bash: `export PYTHONPATH="$PWD/src"`.

For an approved environment with pytest already available, run `python -m pytest -q tests/regional_flow`. Verify install location with `python -c "import improvement_opportunities.regional_flow as m; print(m.__file__)"`. Do not silently replace your production Ryan Tools environment. If this review package is not authorised, use an approved disposable virtual environment with explicit local permission.

For an existing repository checkout, `python -m pip install -e ".[dev]"`, then use the same workflow commands. No shared configuration was modified. See [work record](../work/issue-4-regional-flow.md) for references, validation and limitations.

## Project execution

1. Delineate or review the full upstream catchment for each reporting outlet using existing verified GIS workflows (see below). Export characteristic values into a copy of `tests/fixtures/regional-flow/synthetic_catchments.csv`; replace all synthetic rows with your own, retaining exact headers. Use approved local paths. Do not share project data on a public repository.
2. Record data units, lineage and region evidence. Run the tool using the absolute or relative path to your table and a **new** folder:
   ```powershell
   python -m improvement_opportunities.regional_flow --inputs project_catchments.csv --output regional_01
   ```
3. Inspect `flow_comparison.csv` in Excel (import as UTF-8 CSV; it is not an XLSX workbook). Sort by catchment, nominal AEP and method. Read status, warning and reason columns before adopting estimates. Inspect JSON calculation evidence for every proposed estimate.
4. If appropriate, use the approved existing RFFE tool on the local handoff CSV. Do not send sensitive locations externally without project permission; this workflow never sends them. Save and review raw results, then fill selected rows in `rffe_review_template.csv` and run again to a new folder:
   ```powershell
   python -m improvement_opportunities.regional_flow --inputs project_catchments.csv --rffe-results reviewed_rffe.csv --output regional_02
   ```
5. Only after inspecting published sample ranges and documenting rationale, run `--allow-extrapolation` for a **separate sensitivity review**, not a default. This never makes unsuitable geography, wrong slope definition, missing required inputs or out-of-table rarer-event factors valid. Use the original strict run as the baseline.

## Input table

CSV header is exact; column order may vary. Empty cells mean unavailable, not zero. Numeric cells must use point decimal separator and no thousands separators. ID is stable unique (case-insensitive) safe ASCII letters/digits/underscore/hyphen/period, 1–80 chars, starts alphanumeric and cannot be Windows reserved device name. Use an ID rather than any confidential name for review.

| Column | Units / definition | Requirement |
| --- | --- | --- |
| catchment_id | Stable outlet catchment ID | All |
| region | `pilbara_typical` only if engineer identifies it as representative of Pilbara catchments as described in Flavell §4.3; otherwise `other`/blank | Both Flavell |
| region_evidence | Map/data identifier or engineer explanation of regional/physical applicability | Both Flavell |
| area_km2 | **Full contributing area at the reporting outlet**, not incremental AOI or reach area | All |
| centroid_lat_deg, centroid_lon_deg | Signed south latitude (negative), east longitude (positive) in decimal degrees | All |
| outlet_lat_deg, outlet_lon_deg | Reviewed snapped outlet lon/lat, not centroid; keep original outlet upstream | RFFE |
| coordinate_crs | `EPSG:4326`; transform GIS coordinates before input, not simply assign CRS | All |
| mainstream_length_km | Continuous mainstream from outlet to catchment boundary, horizontal distance | 2000; optional 2006 |
| eas_m_per_km | Equivalent uniform/equal-area **mainstream** slope from reviewed profile | Both Flavell |
| slope_method | `equal_area_mainstream` (no endpoint, DEM mean or reach slope substitute) | Both Flavell |
| geometry_source | Dataset path/ID, versions, method, original/snapped outlet and CRS details or provenance record locator | All |
| slope_source | Stream profile path/ID, vertical datum, units, method, QA, conversion details | Both Flavell |
| mar_mm | Mean annual rainfall at centroid, millimetres | Supplementary diagnostic |
| rain_12h_50ari_mm / rain_24h_50ari_mm | Legacy ARR1987 **point depth** at 50-year ARI at centroid (12h and 24h) | Supplementary diagnostic |
| rainfall_source | Record the dataset version, date, point and period/ARI definition for each supplied rainfall value | Required for provenance if optional rainfall supplied; warning if absent |

Rainfall is **not a regression driver** for these two Pilbara methods: the final source uses centroid coordinates for climate. Do not fill missing historical rainfall with current IFD, ARF or climate-adjusted estimates. A supplied out-of-sample rainfall value is flagged; absent/unverified supplementary data is visible as a warning. Current ARR Data Hub rainfall acquisition will be reused in later rainfall-dependent methods.

Slope conversions: 1 m/m = 1000 m/km; 1% = 10 m/km. Do not confuse equal-area **reach** slope or mean cell slope with whole-mainstream EAS. A negative slope is not clipped or converted to absolute value. Flavell southern latitude is evaluated as positive degrees south, but the source input is retained signed in the record.

## Ryan Tools reuse and boundaries

Pinned review: [ryan-tools main 575409ad](https://github.com/Chain-Frost/ryan-tools/commit/575409ad2a3f0be69ebdd052b54b8fd4aeec2480).

- **Delineation/longest flow path:** [initialiser output contract](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/docs/work/tuflow-initialiser/aoi-entry-catchments.md), PR [#382](https://github.com/Chain-Frost/ryan-tools/pull/382). It describes incremental exterior D8 entry polygons, cumulative AOI areas, whole-path slopes, and per-reach/local areas. These are not interchangeable with full upstream catchments for arbitrary culvert reporting outlets. Use the existing QGIS/native workflow, inspect flow routing, snap distance, full DEM coverage, topology, nested outlets, outlet reach, continuous path, vertical datums, and positive physically meaningful slope. Export verified full area in km², path m/1000 as km, transformed centroid/outlet. No blind direct adapter, clipping or reimplementation. Native acceptance and exact provider fields remain review tasks.
- **Profile:** [EAS.py](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/ryan-scripts/hydrology-python/EAS.py), `calc_slope_ea(x, y)` expects km and m; integration yields m/km even though inline comment says m/m. It subtracts minimum elevation (not necessarily outlet) and assumes ordered profile. Test analytical profile (distances 0,1,3 km elevations 100,102,106 m → 2 m/km); confirm outlet at 0/minimum, sampling gaps, stream direction and independent result; do not automatically use unqualified function. Ryan PR #382 coordinates with existing profile/flow path work.
- **Rainfall:** [generate_spatial_ifd.py](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/ryan-scripts/hydrology-python/generate_spatial_ifd.py), [#351](https://github.com/Chain-Frost/ryan-tools/pull/351) merged. Use approved cache and exact dataset keys, `--duration-min`, `--aep-percent` as required; default `--max-new-points 0` is offline. [#370](https://github.com/Chain-Frost/ryan-tools/pull/370) coordinates WA-wide ARR/BoM acquisition; do not build competing downloader. ARR Data Hub https://data.arr-software.org/ is current context, not ARR1987 rainfall. Keep point versus areal, datum, version and probability explicit.
- **RFFE:** [RFFE_Only_v6_standalone.py](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/ryan-scripts/hydrology-python/RFFE_Only_v6_standalone.py). Our `input_catchments.csv` is exactly its documented schema `Catchment,AreaKm2,OutletX,OutletY,CentroidX,CentroidY`, with numeric lon then lat. After approval use the separately installed, reviewed existing tool:
  ```powershell
  python <approved-path>/RFFE_Only_v6_standalone.py --input-dir regional_01 --output-dir <new-rffe-output-path>
  ```
  Source uses an HTTP endpoint and may not detect parsed empty results; independently check current HTTPS service, live response, failed captures, region/area limits, missing events, bounds and provider version before using. Do **not** use this command unless cleared for external transmission. The workflow does not copy upstream code or call its service. The review template intentionally requires an engineer-normalised result (native dynamic result schema is not yet qualified). Fill only actual published annual AEP percentages from 50,20,10,5,2,1, positive flows in m³/s, both lower and upper bounds if available, source/version/date/raw response path and request hash. Leave untouched rows blank. Wrong/stale request ID, nonmonotonic curve, duplicate, malformed, unbracketed or unsupported event rejects the import with an explicit error. No AEP conversion of external data. The request hash ties results to exact exported area/coordinates/ID, not a guarantee that the reviewer applied the correct source.
- Code search on pinned mains found no Flavell Python references. Excel resource already implements source equations; this is a portable re-expression/validation of actual functionality, not a new hydrological method. No upstream licensed code copied. Engineering and source redistribution review before publication.

## Outputs

| File | Contents |
| --- | --- |
| flow_comparison.csv | 18 rows per catchment (six source-event rows each for Flavell 2000, 2006 and RFFE); long format for Excel PivotTable, source, warnings and explicit event convention. Flows blank on blocked/unavailable rows. |
| catchments.csv | Normalised copy of input table (text formula injection guarded); original values retained in records. |
| calculation_records.json | Each Flavell method's raw input, effective signed/positive coordinates, X, shape inversion, equation coefficients and exponents, branches, bracketing factor nodes/weights, results and status. |
| input_catchments.csv | RFFE handoff for valid area/coordinates only; not permission to submit. |
| rffe_request_manifest.csv | Request IDs, readiness and failure reason. |
| rffe_review_template.csv | Optional reviewed results interchange. |
| run_manifest.json | Completion marker; version, input and optional result SHA-256, output hashes, UTC run time, status counts and settings. Output folder without manifest is incomplete. |

`nominal_aep_percent` = 100/source ARI, only a familiar comparison label. Flavell's underlying partial-series events differ from modern annual AEP, especially for frequent events. `aep_percent` for Flavell is **conditional Poisson conversion** 100(1-exp(-1/ARI)), not a new discharge at the nominal annual AEP. RFFE has its reported annual AEP; do not average or directly adopt across unlike probability bases. No discharge interpolation to arbitrary AEP is implemented.

Statuses: CALCULATED_REVIEW (arithmetic only), EXTRAPOLATED_REVIEW (explicit opt-in), MISSING_INPUT, INVALID_INPUT, UNSUITABLE_REGION/SLOPE, OUTSIDE_SAMPLE, OUTSIDE_FACTOR_TABLE, NON_MONOTONIC, INVALID_RESULT/INVALID_NUMERIC_RESULT, RFFE_INPUT_UNAVAILABLE/RFFE_NOT_IMPORTED/EXTERNAL_RESULT_REVIEW. Blank flow is never zero. Review status and warnings; CLI exit code 0 only means report completed, not all rows passed; 2 means malformed input/import, file error or run failure. Output directories are never overwritten.

## Engineering acceptance (not yet qualified)

Use historical independently calculated cases, without adjusting the method to force agreement. Compare delineated area, centroid/outlet, flow-path length, EAS and rainfall basis separately first; then coefficients, Q20 selected branch, table interpolation, ARI/AEP basis and outputs. Investigate every discrepancy. Source sample applicability is not a prediction interval or an acceptance stamp; 2006 uses 2000 envelope as a screening proxy, explicitly labelled, and 2000 is author-preferred. No automatic selection, maximum-across-methods, ARR87, RORB, ARF, losses, PMP or climate adjustment. Native GIS, ARR and live RFFE acceptance, independent engineering peer verification, repository owner and Ryan approval before production use.

See fixture derivation and tolerances in `tests/fixtures/regional-flow/README.md` and full evidence in the work record.
