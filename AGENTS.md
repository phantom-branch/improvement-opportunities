# Agent instructions

These instructions apply throughout this repository. Read the nearest README, relevant work item, [development guide](docs/development.md) and existing implementation before changing anything. Consult the [backlog](docs/backlog.md) for proposed work; it is not authority to start unrelated tasks.

## Purpose and scope

- Incubate reusable engineering calculations, model diagnostics, report/GIS templates and office workflow tools before promotion to ryan-tools or another suitable maintained repository.
- **Mandatory upstream reuse check:** before proposing or implementing assigned work, read the [canonical improvement register](docs/improvement-register/register.csv), [register guidance](docs/improvement-register/README.md) and [active work links](docs/improvement-register/active-work-links.md). Identify the applicable IMP IDs; follow tracking/source references and inspect current maintained implementations, open and merged issue/PR diffs, discussions, tests and qualification evidence in [ryan-tools](https://github.com/Chain-Frost/ryan-tools), PyRORB, PyTUFLOW and other relevant packages. Verify actual APIs, versions and licences; a tool name alone is not evidence of functionality or qualification.
- Record checked upstream revisions, fully qualified issue/PR and source links, reuse/qualification decision, exact unmet requirement, ownership and overlapping work in the assigned issue and PR. For Coordinate, keep implementation with the upstream owner; Reuse/Qualify favour adoption or qualification without new code; Gap check requires a demonstrated gap. Incubate only distinct authorised scope. Missing access or evidence is a limitation, not proof of a gap.
- Maintain cross-repository references in both directions for material active overlap. Use `Chain-Frost/ryan-tools#123` or full URLs rather than ambiguous bare numbers. Distinguish adjacent context, source evidence, ownership and actual dependencies. Do not use closing keywords or change assignments/acceptance gates for coordination. If no overlap exists, record the evidence checked and rationale. Reconcile the active-work links through scoped register maintenance.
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

- Target Python 3.11–3.15. Use Python 3.11-compatible syntax and APIs, built-in generics and union annotations; develop with 3.15 or another supported local version where practical. Annotate public interfaces. Use clear names, units in names where helpful, and concise docstrings describing contracts.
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
- All hosted CI runs use Python 3.11 only, including PRs, main and manual runs. Maintain compatibility with 3.12–3.15 through implementation choices and targeted local checks when relevant and available. Do not claim versions were tested unless actually tested. Do not add CI lanes, bypass checks or repeatedly rerun successful jobs.

## Documentation and data safety

- Update usage, inputs/outputs, methodology, source references, assumptions, limitations, validation evidence and practical examples in the same change as the behaviour. Explain why significant choices were made; avoid comments that restate obvious code.
- Use [the work item template](templates/work-item.md) for substantive work; a small change may record equivalent evidence in its PR.
- Public repository: no confidential project material, secrets, personal information or unauthorised third-party content. Do not transmit local project data to external services or commit project files during reviews.
- A prompt, template or script may be tested without committing the inspected project. Report relative evidence locations where possible and redact sensitive information before sharing.

## Parallel development and conflict avoidance

Multiple engineers and agents work concurrently. Use the [parallel development guide](docs/parallel-development.md) for path conventions, ownership and integration examples.

- Before editing, verify current main, the assigned issue, relevant open PRs and the intended branch. Record the issue, branch, owned paths, expected shared-file changes and dependent PRs. Coordinate overlapping work before editing.
- Use a scoped branch/PR per work item and separate checkouts or Git worktrees for concurrent local agents. Never switch, reset, clean, stash or overwrite another contributor's working tree. Stage only assigned paths.
- Place implementation, usage, methodology, validation, examples and fixtures in task-specific files or directories. Use unique descriptive module names and corresponding test paths. Keep one issue-linked work record for substantial work, not a shared progress document.
- Keep root and category README files as stable navigation and conventions. Do not append a feature entry, task status, result summary or session log to a shared README, backlog, changelog or documentation index for every PR. Use issues, PRs and colocated documentation. A coordinator may consolidate repository-wide navigation in a separate scoped change.
- Treat AGENTS.md, pyproject.toml, CI workflows, package-level __init__.py, shared conftest.py, schemas, fixture indexes and common documentation as integration surfaces. Change them only for a real requirement and coordinate the exact scope. Avoid central re-exports, registries or global fixtures merely to register a new tool.
- Reuse shared interfaces rather than refactor opportunistically. If related tasks need a common API, schema or dependency, agree a small foundation PR and stack dependent PRs on it. Independent PRs normally target main. For coordinated delivery, use a held parent/integration PR.
- Record each stack's base branch/PR, dependencies, owner and intended merge sequence. Prefer actual child-to-parent squash merges, deepest children first for a linear stack, then review the combined parent before owner approval to merge it into main. If a foundation must merge to main first, reconcile and retarget remaining PRs, verify each diff contains only its intended changes, and rerun affected checks. Retargeting alone may not remove squash-merged ancestry.
- Keep formatting, renames and generated-file changes within scope. Format touched Python files, using repository-wide check mode for validation. Avoid incidental documentation rewrites, version bumps and dependency updates.
- Check remote heads and overlaps before pushing or requesting review. Use fast-forward updates or a coordinated merge of the current base into the branch as needed; never discard another contributor's changes or force-push without explicit agreement. Do not continually update independent PRs just to chase main. Revalidate after material integration changes.
- Resolve conflicts by understanding and preserving both intended changes; do not choose ours/theirs indiscriminately. Coordinate conflicting shared contracts with the relevant owners.
- **Merge implemented PRs; do not copy their changes elsewhere and close them.** Preserve each implemented PR's merged state, discussion, decisions and issue linkages through an actual squash merge into main or a suitable parent/integration branch. If changes are superseded or already present, coordinate a reviewed reconciliation that retains the PR's history and permits a real merge, then remove any genuinely redundant material in the parent. Do not fabricate engineering changes or merge evidence. Do not close an unmerged PR containing implemented work as an integration substitute. Escalate genuinely abandoned or impossible-to-merge PRs to the owner for explicit disposition.

## Delivery and promotion

- Verify repository, branch, current commit and PR status. Preserve unrelated work. Group related code, tests and documentation into coherent commits and push only useful validation milestones.
- Preserve PR reasoning and issue linkages via actual squash merges or reviewed stacked PRs. Do not copy a change and close an unmerged PR as a substitute for integration. Do not merge into main without owner approval.
- Before promotion, review the target repository's current instructions and APIs; deliver tests, documentation, source provenance, representative validation and an integration PR linked to this work item. Do not create a second production implementation unnecessarily.
- Report assigned scope status separately from CI, engineering acceptance, PR readiness and merge readiness. List deliverables/commits, validation actually performed, remaining work, assumptions, limitations, external dependencies and next responsible party. Never claim unexecuted tests or native runs passed.
