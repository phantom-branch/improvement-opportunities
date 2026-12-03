# RORB model generation and validation — proposed project workflow

**Review:** 2026-12-03 (Australia/Perth). **Stage:** proposed; no implementation or engineering qualification assigned.
**Decision sought:** approve one bounded GIS-to-RORB handoff and independent validation pilot, rather than a new RORB generator or solver.

Relevant register proposals: IMP-016 (calibration), IMP-017 (STM conversion), IMP-020 (QA evidence), IMP-040/041
(RORB results/rainfall handoff), IMP-054/055 (regional routing/loss methods), IMP-056 (RORB review), IMP-058
(rainfall review), IMP-061/063 (report reconciliation and provenance). These IDs refer to the [register PR #2](https://github.com/phantom-branch/improvement-opportunities/pull/2);
the register remains a planning document, and issue/PR owners retain delivery responsibility.

## Verified progress and boundaries

| Capability | Evidence at review | Remaining gap / disposition |
| --- | --- | --- |
| Structural source and editable projects | PyRORB [#7](https://github.com/Chain-Frost/pyrorb/issues/7) records closed #138–143: typed edits, source-bound JSON, PAR-led import, native export and canonical reader. | Use existing project schema and immutable originals. General RORBwin saved-PAR, unsupported CATG dialects and native/scientific acceptance remain #197/#144/#5. |
| CATG generation | [PyRORB authoring guide](https://github.com/Chain-Frost/pyrorb/blob/a7fccacf1b964a598680803f47dcac208789b1bf/docs/RORB_GE_AUTHORING.md), [#139](https://github.com/Chain-Frost/pyrorb/issues/139), [PyRomb fork #3](https://github.com/phantom-branch/pyromb/pull/3) at owner-approved `ecd5caa45e5c9204233d9a793e4cae9656bbe778`. Bounded GIS adapter consumes an existing typed catchment and explicit layer identities; writer is sole canonical renderer. The upstream [PyRomb #16](https://github.com/norman-tom/pyromb/pull/16) remains open. | No second renderer. GIS preparation, reviewable mapping from project catchments to an explicit computational model, and end-to-end project pilot are distinct from CATG serialization. OGR layer adapter cannot independently establish the original CRS or hidden parts/rings. Graphical editor opening/display is not qualified. |
| Catchment delineation | [ryan-tools initialiser](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/docs/work/tuflow-initialiser/aoi-entry-catchments.md) supplies disjoint local contributing areas, downstream reach IDs and inferred lengths/slopes; [#243](https://github.com/Chain-Frost/ryan-tools/issues/243), [#245](https://github.com/Chain-Frost/ryan-tools/issues/245), [PR #382](https://github.com/Chain-Frost/ryan-tools/pull/382) own persisted-routing and exclusion QA. | Consume only reviewed upstream products. AOI edge inflows are not RORB subareas; overlapping cumulative areas are not additive. D8 paths are inferred, not survey or an approved channel network. No parallel DEM or D8 engine. |
| Actual-project compatibility | PyRORB [#315](https://github.com/Chain-Frost/pyrorb/pull/315) merged into main `a7fccacf1b964a598680803f47dcac208789b1bf` and [v26.12.2.1](https://github.com/Chain-Frost/pyrorb/releases/tag/v26.12.2.1) published. Original CATG admission increased from 13/47 to 16/47; source/wheel agree on 47 models and 394 attempts. Five frozen wet diagnostic cases retained 1,382/1,407 matching ordinates, 25 adverse ordinates and all 21 report-local scalar checks. | 31/47 original CATGs did not admit in that cohort. No new original saved-PAR gain (0/174); only two characterised supplied-DESIGN RORBwin profiles supported. These counts are admission/diagnostic observations, not a field success rate. Do not coerce unsupported storage, fractional controls, dialects or physical prints. Keep [#197](https://github.com/Chain-Frost/pyrorb/issues/197), [#144](https://github.com/Chain-Frost/pyrorb/issues/144) and [#96](https://github.com/Chain-Frost/pyrorb/issues/96) with upstream owners. |
| Rainfall and run generation | [PyRORB workflow](https://github.com/Chain-Frost/pyrorb/blob/a7fccacf1b964a598680803f47dcac208789b1bf/docs/ENGINEERING_WORKFLOW.md) uses existing deterministic/MC preparation and persisted manifests; [ryan-tools #365](https://github.com/Chain-Frost/ryan-tools/pull/365) integrated canonical STM and rainfall exporters and calibration. | [ryan-tools #349](https://github.com/Chain-Frost/ryan-tools/issues/349) owns matched 6.52 direct-depth STM, complete recession and clock comparison. [PyRORB #152](https://github.com/Chain-Frost/pyrorb/issues/152) owns native representative selection; [#322](https://github.com/Chain-Frost/pyrorb/pull/322) held integration and [#325](https://github.com/Chain-Frost/pyrorb/pull/325), [#326](https://github.com/Chain-Frost/pyrorb/pull/326), [#327](https://github.com/Chain-Frost/pyrorb/pull/327) are current unmerged rainfall/preburst/engine follow-ons. No new rainfall generator or engine. |
| Native and calibration acceptance | PyRORB [#143](https://github.com/Chain-Frost/pyrorb/issues/143) closed: 5/5 relocated CMD packages, 15 unchanged input hashes, 1,005 parsed ordinates. ryan-tools [#345](https://github.com/Chain-Frost/ryan-tools/issues/345) and [#348](https://github.com/Chain-Frost/ryan-tools/issues/348) closed: bounded CMD 6.44 run and archived-reader replay; 2,023 Q values and 289 clock/increment records reproduced. | Successful execution, format admission and matching an archive are distinct from hydrologic calibration and independent physical/numerical agreement. Do not repeat closed custody tests or infer acceptable fit; #346 remains open for final consumer coordination. |

## Proposed workflow and priority

All below are proposals for owner selection. Implementation, native runs and any use of actual project inputs require
separate explicit authorisation. Start with a single small, all-pervious, natural-reach, single-outlet case that is
within the selected existing authoring/engine profile, then expand deliberately to branch/confluence and ordinary
source/print cases supported by that profile. Do not prescribe rainfall, kc, m, losses, impervious fractions, timestep
or other engineering defaults; require engineer-approved values and source/method provenance.

| Order | Proposed work and output | Owner boundary / evidence gate |
| --- | --- | --- |
| 1 (P0) | Agree one synthetic or authorised reference catchment with known polygon areas, coordinates, reach lengths, topology, outlet/print and independently approved model. Freeze a source manifest and a hand-reviewed source-to-model mapping. | Incubation scope; identify actual API versions, licences and supported profile before assignment. Obtain independently calculated area, distances, network connectivity and expected controls; use no proprietary files in public commits. |
| 2 (P0) | Inspect existing initialiser and PyRomb GIS input contracts; design a minimal, read-only mapping/diagnostic specification for reviewed layers (basins/centroids, confluences, reaches, projected CRS, outlet, source/reach IDs). | Only an unmet mapping/validation gap may be implemented here. Reuse #382 outputs after its review; use existing PyRomb/PyRORB validation. Explicitly resolve excluded areas, overlaps, disconnected/multiple outlets and mismatches; stop rather than infer repairs. |
| 3 (P0) | Construct an explicit supported typed CatchmentModel, with independently reviewed computational/source order, physical reach lengths and control/print bindings; export CATG through the sole pinned writer. Build the project with existing STM/PAR/project APIs and new isolated paths. | Use PyRORB typed contracts and PyRomb writer; no new CATG format, parser, solver or project schema. Reparse exact CATG/STM/PAR bytes and compare to intended typed inputs; unsupported fields produce a refusal. |
| 4 (P0) | Trial a read-only RORB model review checklist (IMP-056) using the same project. Verify expected/declared/active/resolved/loaded/applied evidence; include known defects and a clean control. | Existing [review evidence](../review-evidence.md) standard. Consume canonical readers; unsupported/inactive or ambiguous control/reference is unverified, never assumed to be active. |
| 5 (P1) | Independently compare generated project against a known matching native reference: exact event selection, source roles, rainfall intervals/units, loss/routing/clock, full hydrographs, peaks/time, volumes and recession. Request permitted isolated CMD 6.44 run only for supported profile; separately request graphical opening / RORBwin 6.52 where scope requires. | Native software/version and authorisation are prerequisites. Do not substitute CMD for #349's actual 6.52 reference or treat PyRORB output as independent native evidence. Record tolerances from source precision and engineering relevance before comparing. |
| 6 (P1) | Reconcile one existing RORB results/report workflow, reproduce source-to-reported site and event identity, then consider an office template or small integration wrapper only if pilot reveals a gap. | Existing ryan-tools extraction/calibration/export APIs; regional-method selection remains IMP-054/055 gap checks. No broad Monte Carlo expansion or parallel native frequency method. |
| 7 (P2) | Independent review, qualification and promotion decision for the bounded adapter/checklist; identify source release, supported cases, exclusions, dependencies and installation. | Follow [development and promotion](../development.md): source issue/PR must actually merge, destination PR linked and tested, owner approval. No automatic promotion or second production implementation. |

## Acceptance matrix for the first pilot

| Check | Independent expectation / artifact | Stop or flag if |
| --- | --- | --- |
| GIS and identifiers | Reviewed projected-metre CRS, source geometry validity including multipart/rings, one valid centroid per basin, IDs, local area sum and outlet/reach connectivity from approved geometry | Unknown CRS, inconsistent areas, excluded/missing cells, ambiguous outlet, disconnection, cycles/unsupported network; preserve originals |
| Physical/computational structure | Human-reviewed ordered controls, source membership, approved physical lengths, units, FI/parameter source and explicit print-site mapping; verify parser round trip | Geometry-derived ordering or normalized coordinates change physical lengths; unsupported storage, diversions, reach types or precision; do not silently round or repair |
| Inputs and events | Immutable input and export manifests, exact active bindings, original-vs-derived separation, AEP/duration/TP/scenario/time clock and rainfall/loss policy | Missing sources, stale/ambiguous bindings, incompatible storm/profile, double adjustment or unqualified regional values |
| Native export and I/O | Reparse written triplet; new package directory; source identities unchanged; no solver launch by export | Existing output, partial write, changed inputs, or effective settings mismatch |
| Engineering comparison | Independent reference for same physical sites, forcing, parameters, engine/build and clocks; signed/absolute Q differences, peak and time, integrated volumes and runoff tail | Unverified site/input identity, incomplete recession, missing output/event, mismatch beyond justified tolerance; no hidden shift or unreviewed approximation |
| Review and negative controls | Known invalid ID/CRS, missing dependency, mismatched length, unsupported feature, truncated report and clean control; distinguish diagnosis from acceptance | Silent repair, false pass, false negative or unsupported scope treated as qualified |

For source validation use deterministic synthetic or separately authorised fixtures; keep private originals and native
reports on the authorised host and share only approved aggregate outcomes. Passing a structural or synthetic check is
not native execution, model calibration or approval to use for design.

## Handoff

The pilot should first be selected and assigned under a scoped work item in this repository. The existing ryan-tools
work fronts [#346](https://github.com/Chain-Frost/ryan-tools/issues/346), [#349](https://github.com/Chain-Frost/ryan-tools/issues/349)
and [#312](https://github.com/Chain-Frost/ryan-tools/issues/312) and upstream PyRORB/PyRomb owners retain their existing
scope. Suggested next project action: agree the reference catchment and a manual source-to-model mapping, then obtain
review of the proposed boundary against existing API contracts. Review the proposal when the owner selects the pilot
or relevant upstream acceptance changes. No issue assignment, implementation, native execution or promotion is implied.

**Evidence reviewed:** public main trees and issue/PR/release records checked on 3 December 2026: ryan-tools
`575409ad2a3f0be69ebdd052b54b8fd4aeec2480`; improvement-opportunities `1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797`;
PyRORB `a7fccacf1b964a598680803f47dcac208789b1bf`. Reviewed the current authoring API, dependency pin, project and
engineering guides, and existing initialiser/RORB records. Prior test counts are retained receipts, not newly executed
tests. No native software, private project data or installed wheel was accessed/validated in this review.
