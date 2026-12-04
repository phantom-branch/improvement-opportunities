# Optional Pilbara RFFP workbook-convention comparison

**Review-only companion to regional-flow PR #5.** This tool reproduces the event-wise
maximum convention in the existing workbook, not another published regression, a
confidence interval, or a recommendation for a design discharge. Flavell (2012)
section 4.3 prefers the 2000 procedure. Both source estimates remain authoritative
as separate calculation records.

## Sources and applicability

- [PR #5](https://github.com/phantom-branch/improvement-opportunities/pull/5),
  exact tested head `cf0d2c33d722a2b35d146565d16908239f6b4159`, workflow
  manifest version `0.1.0-review`.
- [Regional Method Flow v2.xlsx](https://github.com/Chain-Frost/excel-resources/blob/main/workbooks/Regional%20Method%20Flow%20v2.xlsx),
  public LFS SHA-256 `8867d72b4a28512d77642cc660e11157b3e05394fcd4f2a343f9800645d1f1a1`;
  worksheet `RFFP2006 Pilbara`, Q14, Q15:V16, Q18:V18. The workbook evidence
  and rationale are described in [PR #16](https://github.com/phantom-branch/improvement-opportunities/pull/16).
- Flavell (2012), *Design flood estimation in Western Australia*, §§4.1–4.3,
  [DOI](https://doi.org/10.7158/W11-865.2012.16.1). No coefficients, growth factors,
  region definitions or applicability limits are changed by this tool.

## Installation and execution

Python 3.11+ (no runtime dependencies). Install from an approved checkout or
wheel of this companion (`python -m pip install .` in its checkout; or
`python -m pip install <review-wheel>`). In a separate environment or checkout
run the unchanged PR #5 regional-flow workflow first. The companion does not
import PR #5, so both branches can be tested without merging them.

```text
python -m improvement_opportunities.regional_flow --inputs <catchment.csv> --output <new-run-directory>
python -m improvement_opportunities.regional_flow_comparison --run <completed-run-directory> --output <new-comparison-directory>
```

The first command is executed in the PR #5 environment, the second in this
companion environment. Use real local paths, quoting spaces. No service access,
additional GIS calls, modification of source data, or spreadsheet execution.
Supply a **complete** PR #5 output directory, including `run_manifest.json`
and its six recorded files; do not export a spreadsheet copy of the CSV,
rename artifacts or combine runs. The comparison directory must not exist
and must be outside the source run.

## Output and checks

- `pilbara_rffp_comparison.csv`: one review row per catchment and six source
  ARIs (2, 5, 10, 20, 50, 100 years); the two eligible child flows and maximum
  in m³/s, controller (2000, 2006 or BOTH via stable method IDs), child statuses,
  reasons, warnings, comparison status and input-review status.
- `comparison_manifest.json`: comparison and source versions, original input
  hash, exact manifest and source artifact hashes, method/workbook references,
  units, counts and output hash. The manifest is written last and is the
  completion marker. The CSV references the one-based source CSV **data-record
  numbers** (header excluded) and source hashes; the trace key is catchment ID
  and source method. Retain the original run with the comparison to resolve
  source inputs and intermediate quantities.

Only two matching, positive finite `CALCULATED_REVIEW` child values produce
`DIAGNOSTIC_REVIEW`; `EXTRAPOLATED_REVIEW` is never eligible, even in a run
where extrapolation was enabled for other catchments. Check source method and
event, source probability convention, nominal labels and conditional Poisson
AEP (arithmetic tolerance 1e-12 percentage points against the expression),
identical child AEP values, and agreement of eligible rows with calculation
trace status, event, warnings and full-precision flow. Compare the trace
inputs with the catchment snapshot. Source data record hashes bind files to
one manifest; these self-reported hashes detect accidental changes, not a
digital signature or engineering qualification. No RFFE values participate.

Missing, blocked, incompatible or invalid child results give `UNAVAILABLE`
and an empty maximum/controller; retain the other eligible child and all
available child statuses/reasons/warnings. The paired actual annual AEP is
blank when not established by both eligible children; nominal source ARI
labels are retained. Integrity failures, unsupported manifest versions,
ambiguous/duplicate source keys and mismatched run input snapshots fail the
operation before producing output. An unexpected partial write without a
completed manifest is not a completed result. Nonmonotonic available child or
comparison sequences are warned, not repaired. Formula-sensitive text is
escaped in CSV. No numeric display rounding is applied before selection.

All rows retain `INPUT_ENGINEERING_REVIEW_UNVERIFIED`: the source candidate
does not have a qualified structured input-engineering approval/hold
interface. Source warnings are carried through separately; externally held
GIS/slope/provenance decisions must be reviewed with the original evidence.
A calculated diagnostic maximum does not remove an engineering hold. Exit
zero means the report was generated, not method suitability or design
acceptance.

## Synthetic acceptance example

Arbitrary illustrative values (m³/s), not project results or calibrated
regional estimates.

| Source ARI | 2000 | 2006 | Diagnostic max | Controller |
| --- | ---: | ---: | ---: | --- |
| 2 | 10 | 12 | 12 | 2006 |
| 5 | 20 | 18 | 20 | 2000 |
| 10 | 30 | 30 | 30 | BOTH |
| 20 | 40 | 39 | 40 | 2000 |
| 50 | 50.01 | 50.02 | 50.02 | 2006 |
| 100 | 70 | 80 | 80 | 2006 |

Tests verify these literal expectations and negative cases. For actual
PR #5 interoperability, set `REGIONAL_FLOW_PR5_CHECKOUT` to a clean, approved
checkout of the pinned SHA and run `python -m pytest -q`. With no configured
checkout, the optional integration test is skipped. It runs only the
published synthetic fixture and never contacts a service.

The later Excel reporter (#10) should consume the comparison artifact if
approved, rather than silently recomputing its engineering values.
