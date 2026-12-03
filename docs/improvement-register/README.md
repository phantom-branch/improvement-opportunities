# Project improvement register

**Review date:** 2026-12-03 (Australia/Perth). This register supports selecting and coordinating reusable engineering improvements; it does not assign development or approve engineering use. GitHub issues and PRs remain authoritative for ownership, development state, validation, and integration.

## Files

- [Excel register](project_improvement_register.xlsx): separate filterable `ryan-tools` and `improvement-opportunities` task tabs, combined routing overview, and backlog crosswalk.
- [Canonical register CSV](register.csv): stable task IDs, existing capability, implementation action, acceptance gate, project benefit, priority, effort, owner, status, duplicate-work disposition, linked sources, and task-specific suggested next steps.
- [Backlog crosswalk CSV](backlog-crosswalk.csv): maps the 19 proposals in [the incubation backlog](../backlog.md) to register IDs and explains overlap.
- [Active work links](active-work-links.md): IMP IDs mapped to incubation issues/PRs, upstream owners, source evidence and explicit reuse boundaries. Read this companion together with the canonical CSV before implementing. It supplements the tracking/source fields without duplicating the Excel planning snapshot.

## Review findings

| Work route | Count | Decision |
| --- | ---: | --- |
| Reuse | 14 | Adopt current main tooling as project workflows; no new implementation. |
| Qualify | 9 | Verify existing tools on representative project/native data; no parallel implementation. |
| Coordinate | 22 | Keep existing work with its owning ryan-tools issue/PR; use main where suitable. |
| Incubate | 11 | Distinct proposed review, template or integration work in improvement-opportunities. |
| Gap check | 7 | Inspect existing APIs/assets and confirm a specific unmet need before incubation. |
| **Total** | **63** | All proposals unassigned; 34 high priority, 29 medium. |

**Workbook task tabs:** `ryan-tools` contains 45 existing-workflow, qualification and coordination tasks (Reuse, Qualify, Coordinate); some are project use of existing tools, not new code. `improvement-opportunities` contains 18 incubation and gap-check tasks (Incubate, Gap check); the seven gap checks require a confirmed unmet need before implementation. The tabs are views of the same canonical register, not separate assignments.

### Reviewed baselines

- [ryan-tools main, 575409ad](https://github.com/Chain-Frost/ryan-tools/tree/575409ad2a3f0be69ebdd052b54b8fd4aeec2480): spatial IFD PR #351 merged; 23 open PRs and 43 standalone open issues at review. [Work allocation #240](https://github.com/Chain-Frost/ryan-tools/issues/240) provides the active programme.
- [improvement-opportunities main, 1ce4787b](https://github.com/phantom-branch/improvement-opportunities/tree/1ce4787b20cec8e0ffa0c9cf56a3c13e5171c797): PR #1 established the incubation framework, proposed backlog, review evidence, templates and CI. No active issues or PRs before this register publication; package contains a scaffold rather than engineering implementations.
- Pinned [Excel resources 6cb86e7c](https://github.com/Chain-Frost/excel-resources/tree/6cb86e7c4bece209099891ab7004d074bd02598b/workbooks) and [QGIS resources 1f3bd8bb](https://github.com/Chain-Frost/qgis-resources/tree/1f3bd8bb1607254556b9b1c30f2a23ea3ce4e605) asset inventories were checked. Filenames reveal existing regional flow, IFD/CC, nested storm, AATOC, culvert and probability workbooks, and existing CRS, styles, layouts and GIS processing models. Actual LFS workbook formulas and native QGIS assets were not independently inspected; do not infer gaps from filenames alone.

### Key overlaps to avoid

- Roadway closure, trafficability, AATOC and reporting: [#92](https://github.com/Chain-Frost/ryan-tools/issues/92), [#377](https://github.com/Chain-Frost/ryan-tools/pull/377), [#379](https://github.com/Chain-Frost/ryan-tools/pull/379), [#380](https://github.com/Chain-Frost/ryan-tools/pull/380), [#381](https://github.com/Chain-Frost/ryan-tools/pull/381).
- Raster ensembles/direct maxima: [#356](https://github.com/Chain-Frost/ryan-tools/pull/356), [#119](https://github.com/Chain-Frost/ryan-tools/pull/119); PO/POMM performance and reporting: [#383](https://github.com/Chain-Frost/ryan-tools/pull/383), [#363](https://github.com/Chain-Frost/ryan-tools/pull/363), [#212](https://github.com/Chain-Frost/ryan-tools/issues/212).
- QGIS batch repathing and resources: [#371](https://github.com/Chain-Frost/ryan-tools/pull/371); conversion and migration audit: [#368](https://github.com/Chain-Frost/ryan-tools/pull/368), [#374](https://github.com/Chain-Frost/ryan-tools/pull/374); logical check GeoPackage comparison: [#358](https://github.com/Chain-Frost/ryan-tools/pull/358).
- Initialiser engineering QA: [#312](https://github.com/Chain-Frost/ryan-tools/issues/312), [#376](https://github.com/Chain-Frost/ryan-tools/pull/376), [#382](https://github.com/Chain-Frost/ryan-tools/pull/382), [#384](https://github.com/Chain-Frost/ryan-tools/pull/384).
- Rainfall audit, loss screening, RORB canonical reader and storm conversion: [#365 merged](https://github.com/Chain-Frost/ryan-tools/pull/365); residual [#323](https://github.com/Chain-Frost/ryan-tools/issues/323), [#319](https://github.com/Chain-Frost/ryan-tools/issues/319), [#346](https://github.com/Chain-Frost/ryan-tools/issues/346), [#349](https://github.com/Chain-Frost/ryan-tools/issues/349). Spatial IFD [#351 merged](https://github.com/Chain-Frost/ryan-tools/pull/351), [#369](https://github.com/Chain-Frost/ryan-tools/issues/369) and [#370](https://github.com/Chain-Frost/ryan-tools/pull/370) remain follow-ups.

## Maintenance and promotion

1. Review both repositories' current main heads, merged changes, open issues and PRs, current programme/work records and relevant resource inventories. Record the verified source commit and review date. Read actual implementations when the duplicate decision depends on functionality rather than names.
2. Preserve task IDs, human-set owners/statuses and priorities unless authorised to change them. Reassess work route and overlap evidence. Update Suggested next steps with the immediate practical action, blocker or coordination decision for every task; keep it distinct from Implementation action and do not treat it as an assignment. Prefer adding a new distinct scoped opportunity or linking an existing one over opening duplicate work. Record meaningful changes in the register; use GitHub issues/PRs rather than this planning register for actual assignment and live delivery tracking. Keep the active-work links reconciled to stable task IDs; maintain qualified upstream issue/PR/source links and reciprocal references for material active overlap. Do not treat a coordination reference as a closing dependency.
3. Keep `register.csv` canonical, `backlog-crosswalk.csv` reconciled, and regenerate the Excel view by work route: Reuse, Qualify and Coordinate to `ryan-tools`; Incubate and Gap check to `improvement-opportunities`. Keep each task ID on exactly one task tab. Verify combined row counts, unique IDs, references, crosswalk coverage and workbook formulas/filters. Changes to the register do not authorise development or release.
4. New standalone tools and review/template improvements should start in improvement-opportunities where practical, following [development and promotion](../development.md) and [parallel development](../parallel-development.md). Before implementing check actual maintained PyRORB/PyTUFLOW, ryan-tools and relevant packages and licences; confirm the gap and obtain explicit assignment. Do not duplicate active upstream work. Native acceptance, independent engineering review, actual source PR merge and linked target PR/owner approval precede promotion. Non-Python assets may transfer to the appropriate resource repository or office distribution rather than ryan-tools itself.
5. Keep public contents restricted to non-confidential source evidence and synthetic/approved examples. Never include private project data, credentials or proprietary material. Use a scoped register-maintenance PR; do not automatically merge into main.

Suggested initial incubation candidates: RORB/TUFLOW review prompts (IMP-056/057), rainfall input QA prompt (IMP-058), report tables (IMP-060), model-to-report reconciliation (IMP-061), and a lightweight data/source provenance register (IMP-063). These are proposals, not authorised tasks.
