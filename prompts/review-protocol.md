# Common engineering review protocol

Perform a bounded, read-only engineering review. Read repository instructions and the selected domain prompt. Identify project root, nominated scenario/event, software and version, criteria, input/result dates and available evidence. Do not edit or run native models, download data, incur licence charges or broaden scope without authorisation.

## Evidence hierarchy

For each intended dependency, distinguish:

1. Expected or nominated by the engineer/report.
2. Declared in a control or configuration file.
3. Active for the selected scenario, event and execution settings; resolve includes, variables, conditions, precedence and paths using version-appropriate behaviour.
4. Resolved file/layer exists and is readable; inspect relevant attributes/records, not just filenames.
5. Execution evidence confirms it was loaded for that specific run.
6. Where possible, evidence confirms the intended data was actually applied to the computation.

Do not treat one stage as proof of a later stage. Record unsupported constructs, ambiguous references and missing or stale logs as unverified. Check run identity and configuration before relying on log/output evidence. Use checks from maintained parsers and native diagnostics where available; avoid inventing syntax or silently assuming defaults.

## Output

Provide a concise scope and evidence inventory, a summary of confirmed material findings and a table with check ID, scenario/event, expected behaviour/source, observed evidence, status, severity, file/line or layer/feature reference, consequence and recommended action. Statuses: pass (evidenced), confirmed defect, concern, unverified, not applicable. Severity: critical, major, minor or improvement; explain consequence. Do not mark unverified as pass.

For dependency audits additionally provide expected name, declaring file/line, active condition, resolved path and layer, existence, loaded evidence and applied evidence. Include files expected by the engineer but not referenced; label files found on disk but not shown active.

For numerical checks provide inputs, units, calculation, expected and observed values, difference and tolerance rationale. Separate calculation defects from engineering judgement. Record commands/tools and versions actually used, checks not performed and the limitations of the review. No claim of engineering sign-off or complete execution validation without supporting evidence.
