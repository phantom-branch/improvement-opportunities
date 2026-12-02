# Agent instructions

These instructions apply throughout this repository. Read the nearest README, relevant work item, [development guide](docs/development.md) and existing implementation before changing anything. Consult the [backlog](docs/backlog.md) for proposed work; it is not authority to start unrelated tasks.

## Purpose and scope

- Incubate reusable engineering calculations, model diagnostics, report/GIS templates and office workflow tools before promotion to ryan-tools or another suitable maintained repository.
- Check existing tools in ryan-tools, PyRORB, PyTUFLOW and other relevant maintained packages before duplicating functionality. Verify their actual APIs and licences.
- Work within the assigned scope. Backlog entries are proposals only: do not implement an opportunity until explicitly assigned. Prefer a small usable improvement over a speculative framework. Keep experiments clearly distinguished from qualified tools.
- Record unresolved engineering decisions. Do not invent missing model inputs, regional coefficients, criteria, source references or test evidence.

## Engineering correctness and auditability

- Establish the method, edition, equation or section, applicable region, parameter definitions, units, sign conventions and applicability limits before implementing a substantive calculation.
- Cite primary references and preserve source data provenance, versions, licences and transformations. Distinguish published requirements, adopted parameters, assumptions, overrides and implementation decisions.
- Make engineering-significant inputs, effective parameters, coefficients, intermediate results, warnings and final outputs accessible. Use a documented result structure or calculation record when appropriate; do not log every internal operation or create a universal audit framework without need.
- Validate units, finite values, physical ranges and applicability. Reject invalid or unsupported inputs. Warn explicitly about justified extrapolation or uncertainty; never silently fill missing inputs, clip results or substitute methods.
- Demonstrate physical consistency and independent numerical correctness. Document tolerances using engineering relevance, source precision and numerical behaviour.
- For future model reviews, apply the [review evidence standard](docs/review-evidence.md). Distinguish expected, declared, active, resolved, loaded and applied inputs. Missing proof is unverified, not a pass.

## Implementation

- Use Python 3.11-compatible modern syntax, built-in generics and union annotations; develop with 3.14 where practical. Annotate public interfaces. Use clear names, units in names where helpful, and concise docstrings describing contracts.
- Prefer direct readable functions; separate pure calculations from file I/O, presentation and executable entry points where beneficial. A simple standalone script may remain a script.
- Use maintained NumPy, SciPy, pandas, GIS and domain packages when appropriate. Do not reimplement established numerical algorithms, add arbitrary precision, or introduce elaborate abstractions without a material engineering requirement.
- Keep dependencies minimal and task-specific. Verify licence compatibility with the intended destination. Avoid relying on private APIs or duplicated parsers.
- Prefer pathlib; use Path.absolute() to retain user-facing paths and Path.resolve() only where physical identity or containment requires it. Preserve Windows, UNC and mapped-drive semantics.
- No destructive writes by default. Never overwrite source data, run chargeable simulations or modify project files without explicit scope and safeguards. Use dry-run or separate output destinations for mutating tools. Keep executable imports side-effect-free.
- Keep library functions independent of CLI prompts, pauses, process exits and global logging configuration. Document editable settings and CLI precedence where relevant.
- Profile realistic workloads before optimising. Use conventional float64 calculations unless a demonstrated need justifies an alternative.

## Automated verification (mandatory for behavioural changes)

- Develop pytest tests alongside new or changed behaviour. A bug fix should include a regression test. Documentation-only work needs relevant document, link and example checks, not invented Python tests.
- Independently derive expected results from published worked examples, analytical checks, trusted reference software or reviewed engineering calculations; do not derive expected values from the implementation under test.
- Cover representative cases, meaningful boundaries, invalid and missing inputs, physical invariants, applicable interactions and reproducibility. Test file and workflow failure modes, including inactive or missing dependencies where relevant.
- Keep fixtures small, synthetic or authorised, documented and deterministic. Record source, units, derivation, expected values and tolerances.
- Do not weaken assertions or regenerate reference values solely to make tests pass. Avoid redundant cases and pathological numerical ranges without engineering relevance.
- Use focused tests locally; run the complete applicable portable suite before review. Run Ruff formatting and lint, strict Pyright and package build for Python changes. Report exact commands, versions, failures and skips.
- Native RORB, TUFLOW, QGIS, GDAL or Word acceptance is additional where relevant. Do not equate mocked or portable tests with actual application execution. If unavailable, record the remaining validation explicitly.
- Keep routine CI economical: Python 3.11 on PRs; 3.11 and 3.14 on main and manual checks. Do not bypass checks or repeatedly rerun successful jobs.

## Documentation and data safety

- Update usage, inputs/outputs, methodology, source references, assumptions, limitations, validation evidence and practical examples in the same change as the behaviour. Explain why significant choices were made; avoid comments that restate obvious code.
- Use [the work item template](templates/work-item.md) for substantive work; a small change may record equivalent evidence in its PR.
- Public repository: no confidential project material, secrets, personal information or unauthorised third-party content. Do not transmit local project data to external services or commit project files during reviews.
- A prompt, template or script may be tested without committing the inspected project. Report relative evidence locations where possible and redact sensitive information before sharing.

## Delivery and promotion

- Verify repository, branch, current commit and PR status. Preserve unrelated work. Group related code, tests and documentation into coherent commits and push only useful validation milestones.
- Preserve PR reasoning and issue linkages via actual squash merges or reviewed stacked PRs. Do not copy a change and close an unmerged PR as a substitute for integration. Do not merge into main without owner approval.
- Before promotion, review the target repository's current instructions and APIs; deliver tests, documentation, source provenance, representative validation and an integration PR linked to this work item. Do not create a second production implementation unnecessarily.
- Report assigned scope status separately from CI, engineering acceptance, PR readiness and merge readiness. List deliverables/commits, validation actually performed, remaining work, assumptions, limitations, external dependencies and next responsible party. Never claim unexecuted tests or native runs passed.
