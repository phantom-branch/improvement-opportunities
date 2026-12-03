# Work item: outlet catchment characterisation and regional handoff

- Issue: [#7](https://github.com/phantom-branch/improvement-opportunities/issues/7). Explicit user assignment, 3 December 2026. No new IMP ID. Target incubation/review only; Ryan retains engineering approval and promotion authority.
- Branch: `feat/issue-7-catchment-characterisation` from improvement-opportunities main `1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797`; scoped fork PR targeting main, not stacked on PR #5. No edits to upstream Ryan Tools or shared/root files, register, CI, dependencies or package exports.
- Owned: `src/improvement_opportunities/catchment_characterisation/`, `tests/catchment_characterisation/`, `tests/fixtures/catchment-characterisation/`, `docs/tools/catchment-characterisation/`, this record. No overlap with improvement PR #2 (register), #3 (RORB planning), #5 (regional-flow) as reviewed; #5 consumer schema is a contract dependency only. Merge independently after approval; recheck contract after #5 changes. No release/promotion or issue closure.
- Benefit: repeatable reviewed geometry inputs for regional methods, without creating competing DEM, D8 or watershed algorithms.

## Capability review and integration decision

Reviewed actual current main (local public checkout) of [Ryan Tools `575409ad`](https://github.com/Chain-Frost/ryan-tools/commit/575409ad2a3f0be69ebdd052b54b8fd4aeec2480), its AGENTS/initialiser README and source APIs. Also retrieved branches and read the actual work records/changed files for the following active PRs on 3 December:

| Existing implementation / active work | Actual scope, gap, disposition |
|---|---|
| `functions/gdal/terrain_mosaic.py::compose_terrain` | Highest-priority valid pixel with bilinear warp, source index; use directly on broad upstream extent. Missing CRS not assumed; same horizontal CRS only in bridge. |
| `orchestrators/tuflow/initialiser/grass_runner.py::process_terrain` | GRASS SFD `r.watershed -s` and optionally `r.fill.dir`, exports direction/accumulation/conditioned DEM. Reuse rather than rebuilding. Full live stage unexecuted here. |
| `functions/hydrology/d8.py::contributing_cells`, `catchments.py::delineate_outlet_catchments` | Returns full point polygon, area, snapped cell, status; no full path. Existing edge, NoData and cycle tests; use with no partial/clips. `catchment_workflow.build_catchments` stages private temporary rasters and branches point vs AOI; not enough persisted evidence/whole-path handoff by itself. |
| `catchments.py::delineate_inflows` | Exterior partition for each AOI-entry edge and maximum connected D8 path, using private topological DP; reuse **public** API with a strictly interior single-cell square at confirmed outlet. Union and area checks plus max entry path bridge gap. Do not import private DP or sum AOI/reach local areas. `headwater_extensions` selects largest accumulation branch, not longest; not used. |
| `functions/hydrology/profiles.py::equal_area_slope` | Maintained outlet-referenced signed m/m. Called by Ryan for each AOI entry; independent trapezoid oracle verifies result; use raw unconditioned analysis elevation, actual spacing. Legacy `ryan-scripts/hydrology-python/EAS.py` core x km/z m gives m/km but subtracts minimum not outlet (wrong if depression); inline unit comment and final /1000 test disagree. Not used or copied. |
| [Ryan PR #382](https://github.com/Chain-Frost/ryan-tools/pull/382), head `04170ed31eaf2ee5faedb1b291952c524db74694`, draft/open | Read-only persisted D8/DEM QA: local and cumulative area, entry partitions, maximum path/signed slope, downstream attribution and exclusion/domain verification. Owns #243/#245; useful for future review, not merged; does not supply a general outlet mainstream exporter. No duplication of routing/exclusion engine or dependency on draft/private helpers. |
| [Ryan PR #376](https://github.com/Chain-Frost/ryan-tools/pull/376), head `dc46f552dae8a3250140ec1fd557c4cf58d2c27f`, draft/open | Shared terrain crop engine for hydraulic footprint, source priority/masks/coverage. Separates full upstream hydrology DEM from cropped hydraulic terrain. No use of model extent or attempt at DEM_Z equivalence. |
| [Ryan PR #384](https://github.com/Chain-Frost/ryan-tools/pull/384), head `de4e92ed49a7f473e6b5ff46fac1fbf2654efa00`, draft/open stacked on #376 | Horizontal reprojection guard: reject compound/3D warps and suppress vertical shifts. Representative evidence deferred (#266; #244/#312). Current bridge restricts DEMs to same 2D metre CRS, do not silently warp mixed sources or claim that PR's qualification. |
| Ryan MCP and QGIS | Ryan repository contains QGIS native/MCP acceptance tests; local QGIS MCP not exposed in this environment. Headless QGIS 3.40.6 installed and actually exercised; GRASS executable absent (QGIS Processing list had sampling/points algorithms but no native watershed provider exposed). No project-layer interaction or local MCP execution claimed. |
| PyTUFLOW/PyRORB | Ryan initialiser calls PyTUFLOW for active TGC terrain and project model assembly; this is independent reporting point/DEM workflow with no TGC/CATG input, model generation or solver. No need to duplicate those models or take them as runtime dependencies. |
| [Improvement PR #5](https://github.com/phantom-branch/improvement-opportunities/pull/5), head `cf0d2c33d722a2b35d146565d16908239f6b4159`, open, unmerged | `regional_flow.methods.INPUT_FIELDS`, `workflow.read_catchments`, `rffe_request` verified against its actual fork branch. Exact 18 fields including coordinates EPSG:4326, geometry/slope evidence, length km and EAS m/km. Output separate review-only CSV, no import dependency/new schema/shared changes, no live requests. |

Ryan Tools uses Sustainable Use License v1.0 (internal business or personal/noncommercial use limitations and redistribution notices). Code only calls separately obtained approved existing APIs; no upstream code/dependency redistribution; synthetic fixtures independently constructed. Native dependencies remain separately supplied, no runtime dependency changes. Portable verification formula independently derived from primary method description and checked against Ryan output; no published coefficients or client data copied. This repo has no selected public redistribution licence; owner must review distribution terms before promotion.

## Method and assumptions

Read [README](../tools/catchment-characterisation/README.md) for input contract, detailed method, artefacts, QA and native acceptance. References: Ryan Tools pinned source paths above, [GRASS 8.5 r.watershed](https://grass.osgeo.org/grass-stable/manuals/r.watershed.html), [r.water.outlet](https://grass.osgeo.org/grass-stable/manuals/r.water.outlet.html), [r.accumulate](https://grass.osgeo.org/grass-stable/manuals/addons/r.accumulate.html), [Ladson (2017) EAS derivation](https://tonyladson.wordpress.com/2017/03/04/on-the-calculation-of-equal-area-slope/) including NZ 1980 equal-area diagram and McDermott & Pilgrim 1982. Use planar projected metre geometry and raw elevations all in common documented vertical datum; signed integral above outlet datum (not minimum). Actual D8 longest path is a **proxy candidate** for method-specific mainstream, not a claim that grid-centre path equals mapped channel to divide. No unreviewed extrapolation or automatic repair. See [oracle derivations](../../tests/fixtures/catchment-characterisation/README.md).

## Validation report — 2026-12-03

Actual local environment Linux; Python 3.12.16 portable + Rasterio 1.5.2 (GDAL 3.12.2), NumPy 2.5.5, Shapely 2.2.0, Fiona 1.10.1, pyproj 3.8.0 (PROJ 9.8.1). QGIS 3.40.6-Bratislava on system Python 3.13.5 (system GDAL 3.10.3). No GRASS executable, no QGIS MCP access, no approved representative project dataset. Tests used synthetic-only data. Raw synthetic derived runs remain local, reproducible using generator, not committed as generated binary assets.

### Portable suite

From checkout root in isolated venv:

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m ruff format --check .
python -m ruff check .
python -m pyright
python -m build
```

Actual results: complete applicable suite **34 passed** (pytest 9.2.0; 33 added tests + baseline smoke), Ruff 0.16.6 format/lint pass, strict Pyright 1.1.414 zero errors/warnings, build 1.6.1 produced sdist and wheel. Repository Python 3.11 hosted CI baseline is not this local environment; no claim of 3.11 run. Portable suite includes irregular/reversed/depressed/negative/flat profiles, datum offset invariance, duplicate/invalid chainage and ID, exact unit mapping, missing/ineligible geometry/profile, invalid coordinate, stale review hashes, tampered profile, empty evidence, and overwrite refusal. Test fixture stubs exercise export logic only (not real GIS).

### Native GIS components (actual execution)

Install separately in disposable local venv: `python -m pip install numpy rasterio shapely fiona pyproj`. Actual commands (relative sibling checkout):

```bash
export PYTHONPATH="$(realpath ../ryan):$(realpath src)"
python docs/tools/catchment-characterisation/native_replay.py --ryan-checkout ../ryan --output local/replay-contract
QT_QPA_PLATFORM=offscreen /usr/bin/python3 docs/tools/catchment-characterisation/qgis_readback.py local/replay-final/run-clean
```

The former used real pinned Ryan Tools source + actual Rasterio/GDAL/Fiona/GEOS I/O. Both analytical areas/lengths and known QA defects checked; 12 cases passed: clean, edge, unresolved NoData, negative EAS, duplicate snap, reviewed snap, zero tolerance rejection, negative accumulation, datum mismatch, conflicting CRS declaration, NoData metadata mismatch and non-metre z units. The latter executed actual QGIS providers independently on the clean prior replay, testing GeoPackage geometry, area, length, projected centroid, outlet-to-headwater orientation, nested intersection, raw DEM vertex sampling and independently transformed lon/lat. QGIS returned 0 and confirmed rank 2 at fallback cell. Nonfatal Qt runtime directory/netlink warnings did not affect checks. Native replay is distinct from physically deriving direction from the DEM; explicitly enumerated D8/accumulation synthetic input is not a GRASS output.

| Check | Expected independent | Measured | Outcome |
|---|---:|---:|---|
| DOWN full polygon | 600 m² | 600 m² | pass |
| UP full polygon | 400 m² | 400 m² | pass |
| Nested intersection | 400 m² | 400 m² | pass; full areas must not be summed |
| DOWN longest distance | 20+2√200 m | 48.2842712474619 m | pass |
| UP longest distance | 2√200 m | 28.284271247461902 m | pass |
| DOWN EAS | 2(20+6√200)/(20+2√200)² m/m | 0.08994949366116653 | pass |
| UP EAS | 1/√200 m/m | 0.07071067811865475 | pass |
| DOWN centroid | (500000+250/6,7600100−260/6) | (500041.6666666667,7600056.666666667) | pass |
| UP centroid | (500040,7600065) | (500040,7600065) | pass |
| DEM priority/fallback | first-source 5 + second-source 1 DOWN cells | correct; QGIS samples rank 2 at branch | pass |
| Endpoint samples | DOWN [100,101,102,103,104]; UP [102,103,104] m | exact | pass |
| Coordinate transform | QGIS vs pyproj EPSG:4326 within 1e-8 deg | checked | pass |
| Incomplete edge / unresolved NoData | both blocked | both blocked; explicit reason | pass |
| Signed-negative DOWN / duplicate | block affected records, retain diagnostics | negative −0.28137084989847605 and blocked; DOWN/DUP blocked | pass |
| Approved physically shifted snap | shift exactly 2 m; warning | 2 m; warning | pass |
| Unapproved shift / negative count | block | blocked with explicit reasons | pass |
| Metadata mismatch | failure before output folder creation | all four invalid metadata configs refused | pass |

All checks numerical tolerance rationale in oracle README. Actual value of the synthetic signed slope is intentionally steep and unsuitable as a project estimate. No native QGIS MCP, live GRASS, native Windows, representative large mixed DEM, TUFLOW or engineering acceptance claimed.

### PR #5 integration (actual unmerged branch)

Created reviewed *synthetic test-only* copy of template from clean run (reviewer "Synthetic integration harness", region other, explicit no-applicability evidence). Ran:

```bash
python -m improvement_opportunities.catchment_characterisation --run local/replay-final/run-clean --review local/synthetic-review.csv --output local/pr5-input.csv --allow-synthetic
mkdir -p local/pr5-checkout
git archive review/pr5 | tar -xf - -C local/pr5-checkout
PYTHONPATH="$(realpath local/pr5-checkout/src)" python -m improvement_opportunities.regional_flow --inputs local/pr5-input.csv --output local/pr5-integration
```

Here `review/pr5` resolves to fork head cf0d2c33. Exact header accepted, export two rows (0.0006 / 0.0004 km², 0.0482842712474619 / 0.0282842712474619 km, 89.94949366116653 / 70.71067811865476 m/km). No region fabricated. Actual consumer produced 36 event rows: 24 UNSUITABLE_REGION and 12 RFFE_NOT_IMPORTED, 2 offline RFFE request rows. No network request, no hydrological flow estimate or service result. Verify data mapping again on integrated #5 changes. No production licence/engineering acceptance inferred.

## Completion, acceptance and promotion

- Assigned portable implementation/qualification and synthetic native-component validation completed. README, methodology, standard input, provenance, test and exact consumer handoff delivered. Direct runtime dependency on approved pinned Ryan checkout and native GIS tools remains. Current native scripts are local optional entry points (not shipped as portable wheel); future API integration belongs with Ryan.
- Outstanding: actual full DEM→GRASS routing on approved native setup, QGIS MCP use, authorised representative downstream/upstream project comparison/independent GIS results and any approved mixed-CRS work, large-area performance, reviewer acceptance of inferred path as mainstream, regional applicability, Python 3.11 hosted CI. Native acceptance steps are explicit in README. Hold production/review-signoff until completed; no merge or promote without Ryan's explicit approval.
- Owner/local Codex: execute the native acceptance with authorised data and preserve command evidence; compare actual geometry/routing and method-appropriate mainstream; inspect source licences. Reconcile Ryan PRs #382/#376/#384 after their actual merges and rerun affected checks before updating pin. Review with Ryan; then integrate #5 schema and eventual native promotion as separately reviewed issue-linked PR. Keep #7 open.
