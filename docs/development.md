# Development and promotion

## Lifecycle

| Stage | Evidence required |
| --- | --- |
| Proposed | Problem, intended users, expected benefit, scope and existing-tool assessment. |
| In development | Implementation or asset, methodology, assumptions, tests or review procedure. |
| Ready for engineering review | Repeatable usage, independent reference checks, limitations and recorded validation. |
| Qualified for promotion | Reviewer accepts the bounded scope; material findings resolved; target compatibility assessed; native acceptance completed if required. |
| Promoted | Linked destination PR merged and destination validation recorded. |

Use GitHub issues for work ownership and dependencies. Do not commence a proposed item until the owner explicitly assigns or authorises it. Keep one authoritative, task-specific work record for substantive work; link from the issue or PR. Apply the [parallel development guide](parallel-development.md) to avoid shared-file contention. An experiment, passing CI or merged incubation PR alone does not confer engineering approval.

## Layout and boundaries

- src/improvement_opportunities/: reusable experimental Python functions and focused helpers.
- scripts/: add standalone entry points only when needed; no required wrapper/orchestrator layers for simple tasks.
- tests/: pytest tests; tests/fixtures/ for documented, redistributable reference inputs.
- prompts/: versioned AI review instructions, with explicit evidence and read-only boundaries.
- templates/: office asset specifications and work item records.
- docs/: methodology and validation notes, backlog and decisions. Keep tool-specific documentation near the tool when that is clearer.

Before creating a package boundary, assess whether a simple function, maintained standalone script, existing library call or static template is sufficient. Add dependencies only for an identified requirement. Do not import unrelated production packages just to build a scaffold.

## Engineering evidence

For every new engineering method, record the exact source and edition, equation or table reference, parameters, units, geographic/physical applicability, treatment of missing or out-of-range inputs and material implementation decisions. For reference datasets record acquisition date, version, licence, source identifier and transformations (including whether a CRS is assigned or transformed).

Use structured outputs where useful: method identifier, input and adopted values, coefficients, significant intermediates, result, units, warnings and version/configuration. A simple function with clear documented inputs and a reproducible worked example may be sufficient for a simple conversion.

For probabilistic calculations record estimator definition, random generator/seed where relevant, sample size and appropriate statistical or numerical tolerances. Do not make bitwise agreement a universal requirement.

## Validation by change type

| Change | Minimum evidence |
| --- | --- |
| Calculation or algorithm | Unit tests, independent expected results, meaningful invalid/boundary cases and applicable physical invariants. |
| File reader or model diagnostic | Synthetic fixtures, malformed or missing inputs, active/inactive references, effective settings, and clear unsupported states. |
| Workflow or exporter | Integration tests, safe failure/overwrite behaviour, output contents and end-to-end example. |
| GIS or native application | Portable tests where practical, plus actual application/version acceptance when relevant; verify CRS, geometry, units and file/layer handling. |
| Prompt | Trial on a known synthetic or authorised case with both known defects and clean controls; evidence quality, unsupported conclusions and false positives reviewed. |
| Word/QGIS template | Inspect editable assets in the target application; check fields, styles, units, layout, portability and reuse. |
| Documentation | Links, paths, commands, statements and worked examples checked against current behaviour. |

Run the commands in the root README for the applicable portable Python checks. CI uses Windows and Python 3.11 only for all triggers. Target Python 3.11–3.15 and perform targeted local compatibility checks where relevant and available; distinguish the compatibility target from versions actually tested. Native or licensed application checks must be performed separately; record version, effective inputs, commands, outputs, and any unavailable cases. No native application is required for the framework-only package import smoke test.

Use a performance comparison only where runtime matters; specify workload, hardware/software, elapsed-time boundary and correctness checks. Prefer targeted repeatable tests rather than elaborate performance infrastructure.

## Promotion to ryan-tools

1. Identify the appropriate destination and inspect its current AGENTS.md, development guide, package boundaries, supported Python versions, dependencies and existing alternatives.
2. Obtain bounded engineering acceptance. Identify what remains experimental and what is explicitly supported.
3. Preserve the incubation PR through an actual squash merge into the agreed incubation base. Prepare a destination PR carrying the relevant implementation, tests, documentation, licences/provenance and useful examples. Record the source issue, PR and exact commit; link the destination PR back here. Do not migrate unrelated experimental material.
4. Run destination-specific checks and required native acceptance. If the result should be discoverable by an agent, assess whether its existing MCP catalogue should be updated; do not automatically expose every helper.
5. Obtain owner merge approval. Record the destination merge, validation and any retained limitations; avoid maintaining two divergent production copies.

For non-Python assets, promote to the appropriate documentation/template repository or approved office distribution location rather than forcing them into a Python package.

## Starter decisions and limitations

Python 3.11–3.15 is this workspace's compatibility target. The Python 3.11 baseline, Ruff with a 120-character line length, strict Pyright and pytest align with the destination's development conventions; check destination requirements before promotion. This small repository intentionally uses a compact lint policy and no default scientific runtime dependencies. Add packages as real tasks require them. No publication workflow, package release or licence selection is assumed; the owner must establish redistribution terms before distributing new work.
