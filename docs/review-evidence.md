# Review evidence standard

This is a common design standard for future engineering review prompts and diagnostic tools, not an executable project review procedure.

## Traceability

Every substantive finding needs a reproducible evidence reference: relevant file and line, record/layer/feature identifier, scenario and event, software version and run identity where applicable. State the expected behaviour and its source, observed evidence, material consequence and recommended action.

For dependency audits, distinguish the following evidence stages:

| Stage | Meaning |
| --- | --- |
| Expected | The input is nominated by the engineer, model specification or report. |
| Declared | A control or configuration file contains a reference. |
| Active | The declaration applies to the selected execution configuration after includes, conditions, substitutions and precedence. |
| Resolved | The correct file or layer exists and is readable. |
| Loaded | Matched execution evidence confirms the simulation loaded the intended data. |
| Applied | Evidence demonstrates the data affected the intended computation. |

One stage does not establish a subsequent stage. Missing or stale logs, unknown syntax, and ambiguous references must be reported as unverified, not inferred as a pass. State the coverage and limitations of the review. Where a stage does not apply, record why.

## Findings

Use status values: evidenced pass, confirmed defect, concern, unverified, not applicable. Classify material findings by consequence (critical, major, minor or improvement). Distinguish verified defects from uncertain observations and engineering judgement.

For calculation comparisons, retain input values, units, reference calculation, observed result, difference and justified tolerance. Report tools, versions and checks actually performed. Do not claim engineering approval or model execution validation without evidence.

## Safety and validation

The default for future review tools is read-only inspection of explicitly scoped project data. Any model runs, external transfers or mutations require explicit authorisation. Use maintained parsers and deterministic tools where practical. Before promotion, trial the review against representative authorised or synthetic cases containing known defects and clean controls; evaluate missed defects and false positives.
