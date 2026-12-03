# IMP-037 / Issue #9 — rainfall input qualification

- [Issue #9](https://github.com/phantom-branch/improvement-opportunities/issues/9); implementation explicitly requested 2026-12-03. Owner acceptance pending.
- Independent branch: `feat/issue-9-rainfall-input-qualification` from `main` at
  `1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797`.
- Owned paths: this file, `docs/tools/rainfall-input-qualification.md`,
  `src/improvement_opportunities/rainfall_inputs/`,
  `tests/rainfall_inputs/`, `tests/fixtures/rainfall-inputs/`.
  No shared/root/config/CI/register changes.
- Reviewed open improvement-opportunities #2 (register), #3 (RORB planning)
  and #5 (Pilbara regional flow, head `cf0d2c33d722a2b35d146565d16908239f6b4159`).
  Independent paths and no merge dependency. No changes to PR #5 or its schema.
- Ryan Tools main `575409ad2a3f0be69ebdd052b54b8fd4aeec2480`,
  #370 head `bfa41c8f1dd1b327f24f0757b159c4dd1ab6a7cc`; #369 open,
  #351 merged. No changes to Ryan Tools or other worktree. #370 data delivery
  and #369 provider qualification are external dependencies, not merge
  prerequisites for this bounded offline intake. Review by Ryan before merge
  or promotion. Independent target remains current main.

## Reuse and decision record

| Reviewed actual existing source | Reuse / decision |
| --- | --- |
| [#351](https://github.com/Chain-Frost/ryan-tools/pull/351) and [spatial_ifd.py](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/ryan_library/functions/hydrology/spatial_ifd.py) | Exact public `Point`, `IFDSource`, `parse_ifd(raw,point,source)`, `IFDTable.depth(duration_min,aep_percent)`, `PointCache.get/store`, `collect_grids`. Cache identity is request params + snapshot, hash/time stored, no silent replacement, default offline. Project adapter calls actual parser rather than replicate it. User-attested receipt adds source/datum/version/lifecycle and required events; no transport or cache. |
| `spatial_ifd_catchments.py`, `spatial_ifd_rasters.py`, `generate_spatial_ifd.py` | Existing physical ellipsoidal weighting, exact registration, reference raster and output support, cache inspection/restart. Reuse; no GIS library or statewide raster implementation. |
| [#370](https://github.com/Chain-Frost/ryan-tools/pull/370), [work record](https://github.com/Chain-Frost/ryan-tools/blob/bfa41c8f1dd1b327f24f0757b159c4dd1ab6a7cc/docs/work/2026-12-01-wa-ifd-acquisition.md) | Draft 60 tile manifest (567,240 planned native cells), published guideline rainfall/temperature/loss reference tables only. No WA grid delivery, provider-approved pilot/bulk acquisition or authoritative ARR climate-loss boundaries. Consume bounded future cache products once schema/rights verified; no competing WA downloader, no speculative mosaic reader. |
| [#369](https://github.com/Chain-Frost/ryan-tools/issues/369) | Existing #351 acceptance 11,700 cell/event pairs, 11,608 exact; 92 residuals at 5 min; unresolved scalar datum/precision and rate limits. Do not repeat complete study or assert source equivalence. |
| `nested_storm_sources.py`, `nested_storms.py` (merged #350); `rainfall_loss_screening.py`, `rainfall_loss_workflow.py`, `arr_user_climate_losses.py` (integrated #332/#365) | Actual `read_arr_response(path)` constructs PyTUFLOW `ArrApiResponse` offline; `fetch_arr_response` explicit; `read_bom_source` delegates to PyRORB `read_bom_ifd_csv`. Existing response selection and source climate/IL/CL, ARF functions and screening. Preserve exact event/native basis and use maintained PyTUFLOW/PyRORB for conversions/model input. No new rainfall-excess/TP/ARF/CC calculations or engine. Installed PyTUFLOW/PyRORB not separately exercised here. |
| `ryan-scripts/hydrology-python/ARF-calcs.py`, `combine_ifds_v2.py` | Existing regional ARF coefficient/equations and 3-CSV combine/label lookup. Do not duplicate formulas/constants or combine tool; prefer existing PyTUFLOW ARF interface and maintained canonical BoM CSV reader for newly generated files. |
| Improvement-opportunities main, PR #5 | Main only initial package scaffold. PR #5 reviewed status/scope (Flavell 2000/2006 + RFFE handoff), no rainfall downloader. Keep PR #5 independent. #7 supplies catchment identity, #8 determines legacy Goldfields rainfall variables; neither dependency copied. |

Reviewed current official Data Hub [about](https://data.arr-software.org/about),
[limitations](https://data.arr-software.org/limitations),
[IFD guidance](https://data.arr-software.org/ifd_general),
[2026v1 changelog](https://data.arr-software.org/changelog),
BoM [IFD help](https://www.bom.gov.au/water/designRainfalls/revised-ifd/?content=help),
[FAQ](https://www.bom.gov.au/water/designRainfalls/ifd/ifd-faq.shtml),
[ARR87 technical help](https://www.bom.gov.au/water/designRainfalls/ifd-arr87/howtoIFDTool.shtml),
[AGCD averages](https://www.bom.gov.au/climate/maps/averages/rainfall/about.shtml)
and [PMP](https://www.bom.gov.au/water/designRainfalls/pmp/).
Source catalogue, source-key/units and consumer/adoption mapping, licence notes,
input contract and example: [tool documentation](../tools/rainfall-input-qualification.md).
No new rainfall requests, external communications, uploads or confidential data.

## Scoped delivery and verification

Deliver only confirmed gap: offline input qualification, explicit intake
receipts, exact event unit normalization/handoff and duplicate-adjustment
guard. Optional direct raw native BoM ARR response reader delegates to #351.
Ancillary datasets receive raw completeness/version/unit/identity/integrity
gate only; original readers and engineering checks remain mandatory.
No live endpoint, legacy archive automation, catchment geometry processing,
PMP, RORB, substantive hydrology equation, or generic universal framework.

| Check | Independent expected / tolerance | Actual |
| --- | --- | --- |
| Synthetic exact event and depth/intensity | 24 mm / 30 min = 48 mm/h; exact; no interpolation | Pass |
| BoM ARR87 worked public example | Bathurst Airport 6 min 100-year ARI 182 mm/h -> 18.2 mm, 1e-12 mm float allowance | Pass; source example not a site retrieval |
| Native retained BoM grid vs actual Ryan parser | NW native cells at 60 min 1%, 120 min 1%, 60 min 10% respectively 74.0, 94.1, 49.1 mm; exact match to stored decimal source precision | All 3 exact; 0 mm residual; not new provider certification |
| Actual parser malformed probes | Missing coordinates, missing exact table, wrong coordinates, malformed table must fail | All four rejected |
| Portable QA | Wrong units and basis/version, missing/wrong/duplicate events, nonfinite/nonpositive, stale/missing/tampered source, reference-only, missing/double dataset, duplicate ARF/CC, deterministic output/no-clobber, malformed provider version/object | Pass |
| Source provenance | Pinned original raw SHA plus original reference grid SHAs, no new downloads, explicit retrieval and CRS caveat; deterministic output | [Manifest](../../tests/fixtures/rainfall-inputs/reference-manifest.json) SHA-256 `5372735e4031496cafd385e05b4c1070af88cb925eefceb8f44b21a6d9a33ea3` |
| Native engine / GIS | Not in bounded scope; no source-wide WA/catchment performance or model acceptance claimed | Not run |

Reference details, exact replay command and rights: [fixtures README](../../tests/fixtures/rainfall-inputs/README.md).

### Local validation (Linux, 3 December 2026)

Python 3.12.16; Ruff 0.16.6; Pyright 1.1.414; pytest 9.2.0; build 1.6.1;
NumPy 2.3.5 for actual upstream reader only. Initial test collection failed
before editable install; strict typing flagged test doubles/kwargs; fixed and
re-ran. Commands from this checkout:

- `python -m pip install -e '.[dev]' --no-build-isolation --no-deps` (preinstalled dev tools).
- `python -m ruff format --check .` and `python -m ruff check .`: passed.
- `python -m pyright`: 0 errors, warnings or information messages.
- `python -m pytest`: 25 passed (24 scoped + 1 base); one unrelated preinstalled
  anyio plugin deprecation warning.
- `python -m build --no-isolation`: sdist and wheel built.
- `PYTHONPATH=../ryan:src python tests/fixtures/rainfall-inputs/replay_native_reference.py ../native-ref tests/fixtures/rainfall-inputs/reference-manifest.json`:
  actual source reader and original pin, 3 matching depths, 4 invalid responses rejected.
  Fixture directory created from git show of the pinned public blobs, never live provider calls.
- `git diff --check`: pass. Hosted Python 3.11 CI is separate and pending PR submission/maintainer action.

## Completion and blockers

- **Assigned development:** bounded offline review candidate ready.
  Catalogue and integration interface delivered; automated native point replay
  and generic normalized handoff validated. Not an automatically populated
  full catchment rainfall package.
- **Engineering acceptance:** pending. Source selection, location/datum,
  legacy method-specific rainfall/MAR period, actual ARR regions, loss type,
  pattern/ARF and climate adoption need owner review. No blanket source
  equivalence or validated live acquisition.
- **Remaining work:** #370 owner supply qualified and authorised WA raster
  and real region products/schema; #369 provider confirm datum/precision,
  supported request cadence and native sampling. Original reference fixture
  BoM timestamp unknown; never treat it as fresh data. Need authorised WA
  holdouts and independent field-level comparisons of ancillary products,
  including losses, preburst/TP ZIP, ARF coefficients and CC factors, before
  automatic ancillary release. Confirm MAR dataset period/aggregation and
  archival ARR87 extraction method via Issue #8 or engineer; manual until
  qualified. Do not repeat statewide work.
- **Review and promotion:** draft PR against main; host CI and owner engineering
  acceptance outstanding; no changes or promotion to Ryan Tools, no merge.
  Later consumer integration PRs use same receipt fields following review;
  no changes to PR #5. Next action Ryan/owner review this bounded candidate
  and confirm allowed provider data, then approve independently scoped
  follow-ups if needed.
