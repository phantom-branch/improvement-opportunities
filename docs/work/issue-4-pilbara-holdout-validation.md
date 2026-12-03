# Regional flow — workbook-convention reconciliation and acceptance scope

- Work item: [#4 (IMP-053)](https://github.com/phantom-branch/improvement-opportunities/issues/4); follow-up to [PR #5](https://github.com/phantom-branch/improvement-opportunities/pull/5).
- Date: 3 December 2026 (AWST).
- Status: documentation proposal for review. No behavioural change or engineering approval.
- Reviewed public candidate: [PR #5 head cf0d2c33d722a2b35d146565d16908239f6b4159](https://github.com/xqptv8p6vc-ops/improvement-opportunities/commit/cf0d2c33d722a2b35d146565d16908239f6b4159).
- Branch base: public main `2df01c8a1a97341e50eb3283ca559bf3ada18cee`; branch `docs/issue-4-pilbara-holdout-validation`. Own this supplementary specification only. No edits to source code, schemas, shared register, CI or other work records.
- Sequence: independently review this documentation; retain PR #5 and its original work record. Any subsequent code or schema change requires separate assignment and coordination against the accepted implementation.

## Purpose and evidence boundary

Define a repeatable procedure for independently verifying Flavell 2000 and 2006 calculations and, where authorised, reconciling them against historical engineering calculations. A same-input calculation comparison is not validation against observed floods or approval of design discharges.

This public specification contains public method references, a review procedure and entirely synthetic illustrative acceptance cases. It does not report any private project test outcomes. Historical evidence and any actual results must remain in an approved local environment; use only synthetic or explicitly authorised public fixtures in this repository.

## Existing workbook selection convention

References:

- Flavell (2012), *Design flood estimation in Western Australia*, Australian Journal of Water Resources 16(1), 1–20, [DOI 10.7158/W11-865.2012.16.1](https://doi.org/10.7158/W11-865.2012.16.1), §§4.1–4.3, equations 1–13 and Tables 3–4. The author's comparison favours the 2000 procedure; the workbook selection convention is not a third published regression, a prediction interval, or a universal design rule.
- [Regional Method Flow v2.xlsx](https://github.com/Chain-Frost/excel-resources/blob/main/workbooks/Regional%20Method%20Flow%20v2.xlsx), inspected public LFS content SHA-256 `8867d72b4a28512d77642cc660e11157b3e05394fcd4f2a343f9800645d1f1a1`. Worksheet `RFFP2006 Pilbara`, Q14, Q15:V16 and Q18:V18: columns Q:V select the maximum of the corresponding 2000 and 2006 estimates for Q2, Q5, Q10, Q20, Q50, Q100 (m³/s). This corroborates the earlier public [PR #5 method record](https://github.com/xqptv8p6vc-ops/improvement-opportunities/blob/cf0d2c33d722a2b35d146565d16908239f6b4159/docs/work/issue-4-regional-flow.md). No workbook data copied or recalculated in Excel.

PR #5 deliberately retains individual method results rather than selecting a cross-method maximum. For a future historical reconciliation, confirm the actual selection convention from the relevant calculation record; do not presume that an RFFP label alone specifies a method or selection rule.

Flavell source events are partial-series ARIs. PR #5 preserves source ARI, nominal reciprocal-AEP label and conditional Poisson annual AEP. A diagnostic comparison against nominal historical event labels is not proof of equal annual probability. Do not combine with RFFE annual AEP, RORB, TUFLOW or other methods merely because labels appear similar.

## Independent verification and local reconciliation procedure

1. Inspect the exact candidate commit and run with independently assembled, reviewed catchment characteristics. Record method versions, inputs, source evidence, environment, command, statuses, warnings, significant intermediates and artifacts. Freeze the inputs, manifest and output hashes before inspecting any holdout outputs.
2. Where possible, compare against a separate equation calculation derived directly from the primary reference, not the implementation under test. PR #5's public work record specifies max(1e-7 m³/s absolute, 1e-10 relative) for same-input numerical arithmetic. These are not tolerances for hydrological prediction or project acceptance.
3. Replay the frozen CSV in an approved environment against the pinned commit. Use a new output directory; preserve original artifacts:

   ```text
   python -m improvement_opportunities.regional_flow --inputs <frozen-input-csv> --output <new-output-directory>
   ```

   Compare parsed rows using catchment, method and source ARI, retaining statuses, warnings and event basis. Verify recorded hashes against the actual original artifacts; compare numeric values with justified tolerances rather than expecting floating-point bytes to be identical across platforms.
4. Locate the original authorised historical calculation workbook or reviewed calculation record. Confirm report revision, units, event convention, source-equation version and any selection/rounding rule. If unavailable, explicitly classify the benchmark as unverified rather than reverse-engineer inputs from results.
5. Compare historical and independently derived catchment area, geometry version, GIS sources, centroid/outlet coordinates and CRS, mainstream length, EAS and units, raw profile, vertical datum, shape factor, adopted effective inputs, interpolation and rounding. Check catchment extent/version consistency, mainstream continuity, containment and outlet alignment; record evidence rather than assuming causes. Passing numerical applicability screens does not establish physical typicality or qualify an inherited GIS attribute.
6. When original inputs are available, perform a separate same-input run with the unchanged candidate; retain both method outputs and, where the historical convention warrants it, a separately labelled diagnostic maximum. If inputs are absent or unsuitable, do not guess or override applicability simply to obtain numbers.
7. Reconcile by catchment and comparable event. Suggested local table fields: input source/version and original versus independent values and units; historical flow and basis; 2000/2006 flows and statuses; diagnostic maximum and controlling method; signed flow difference (m³/s), signed percentage difference relative to a nonzero historical flow, rounding check, tolerance basis, discrepancy explanation, status and reviewer. Preserve full precision and compare displayed precision separately. Missing/zero references must not cause division by zero or imply agreement.
8. Record which findings are evidenced passes, concerns, confirmed defects or unverified and assign a responsible reviewer. Keep private source data and results local. Never tune inputs or coefficients to historical flows, silently substitute values, alter original project data or submit local data to external services as part of this review.

## Proposed follow-on: optional workbook-convention comparison

This is a specification for a **future assigned behavioural change**, not implemented here. Reuse the existing result model and reporting workflow; do not introduce another numerical implementation. Coordinate with [#7 catchment characterisation](https://github.com/phantom-branch/improvement-opportunities/issues/7), [#6 RFFE](https://github.com/phantom-branch/improvement-opportunities/issues/6), [#8 Goldfields](https://github.com/phantom-branch/improvement-opportunities/issues/8), [#9 rainfall](https://github.com/phantom-branch/improvement-opportunities/issues/9) and [#10 reporting](https://github.com/phantom-branch/improvement-opportunities/issues/10).

- Keep both source-method rows unchanged; provide a clearly labelled, optional `max(Flavell 2000, Flavell 2006)` diagnostic comparison with references to both child results. Never represent it as a third Flavell method, adopted design discharge or confidence bound.
- Join only the same reviewed run/catchment and source event/probability basis, with both finite, positive and eligible values. Flag mismatched, ambiguous, missing, blocked or unapproved extrapolated cases as unavailable with a reason; preserve source rows and all warnings, including input engineering holds. One available result does not establish a maximum of both. Do not substitute RFFE or other methods or coerce missing values to zero.
- Identify the controlling source method per event; record both for an exact tie. Compare full precision before rounding. Retain source ARI, actual AEP, source workbook version/cells, input and run identities, units, flags and review status in the trace. Do not automatically recommend a design discharge.
- Do not expand applicability limits. Any sensitivity-only calculation remains explicitly separate and subject to review. Coordinate consumer and reporting contracts; do not merely recompute the engineering result in an Excel presentation layer.

Illustrative acceptance cases, arbitrary synthetic discharges (m³/s), not a published worked example:

| Case | 2000 | 2006 | Expected comparison | Controlling source / disposition |
| --- | ---: | ---: | ---: | --- |
| Same event; 2006 greater | 100 | 120 | 120 | 2006 |
| Same event; 2000 greater | 200 | 180 | 200 | 2000 |
| Exact tie | 150 | 150 | 150 | Both |
| Missing/blocked 2006 | 100 | — | — | Unavailable; preserve 2000 and reason |
| Mismatched event basis | 100 | 120 | — | Reject comparison |
| Unapproved extrapolation | 100 | 120 | — | Unavailable for normal review |

When assigned, automate those cases plus cross-catchment/run mismatches, NaN/infinity/nonpositive values, ties at display precision but not full precision, stable method IDs, warning propagation, event basis, unavailable outputs, monotonic source-curve/envelope diagnostics and consistency across CSV/JSON and the reporting interface. Verify against independently derived synthetic expectations and, where separately authorised, local reviewed calculations. Do not commit private validation fixtures. Run full applicable pytest, Ruff, strict Pyright, package build, hosted Python 3.11 CI and native Excel/reporting acceptance as appropriate. Document actual versions, commands, results and skips.

## Closeout and review gates

- This documentation-only PR records a public-source selection convention, verification procedure and proposed bounded follow-on. Workbook formula locators checked against the public workbook; arithmetic examples checked by direct comparison. No source or test changes and no new numerical or native validation claimed.
- Engineering acceptance requires separate evidence of source data rights, applicability/typicality, input GIS and EAS provenance, method and probability basis, independent calculation checks and native integration acceptance. Each case must record its own status, limitations and responsible reviewer.
- Related #6–9 work remains separate; #10 reporting is a later coordinated integration scope. Keep #4 open. The project engineer owns authorised local reconciliation; Ryan/owner approves behavioural scope and eventual qualification/promotion.
- Do not merge, enable auto-merge, release, promote to Ryan Tools or treat the comparison as approved design flow without Ryan's explicit approval.
