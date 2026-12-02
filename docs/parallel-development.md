# Parallel development

Minimise avoidable Git conflicts while preserving engineering quality, independent review and the history of every implemented PR.

## Isolation and ownership

Use GitHub issues for assignments and status. Start from a verified current base and use a descriptive branch such as feat/issue-42-regional-routing. Open early draft PRs for substantial work so collaborators can see intended paths and dependencies. Use separate checkouts/worktrees for concurrent local agents. Record owned paths, intended shared changes and dependencies in the issue/PR before editing. Do not commence unassigned backlog work.

## Conflict-resistant paths

Illustrative examples for future work, not files to create now:

| Purpose | Example |
| --- | --- |
| Small calculation | src/improvement_opportunities/regional_routing.py |
| Larger coherent feature | src/improvement_opportunities/regional_routing/ |
| Tool documentation | docs/tools/regional-routing.md or colocated README.md |
| Tests | tests/test_regional_routing.py or tests/regional_routing/ |
| Reference fixtures and provenance | tests/fixtures/regional-routing/ |
| Review prompt | prompts/rorb-review.md or prompts/rorb-review/ |
| Office asset | templates/qgis/flood-mapping/ |
| Substantial work record | docs/work/issue-42-regional-routing.md |

Use descriptive stable names, not a new package for every small function. Keep tests, fixtures and documentation scoped to the feature. Discover work via issues, PRs and the directory structure. Root/category READMEs are stable guides; do not require a new central index entry or changelog row for each change. A coordinator can curate navigation periodically in a separate PR.

Shared configuration, common APIs, schemas, registries, root READMEs and AGENTS.md are integration surfaces. Coordinate necessary edits with other owners; avoid needless edits. If several tasks genuinely need shared code, agree a small foundation and its contract before implementing dependent work.

## Choose the PR arrangement

### Independent tasks

    PR A (regional methods)  -> main
    PR B (QGIS templates)    -> main
    PR C (report tables)    -> main

Use separate branches and normal squash merges. Do not create dependencies or synchronise unrelated branches unnecessarily.

### Related tasks sharing a foundation

    PR C (export/reporting) -> PR B branch
    PR B (calculations)     -> PR A branch
    PR A (foundation)       -> main

This is a linear stack. Open each PR against its immediate parent branch, so its review diff excludes inherited work. Develop related items concurrently once the shared interface is agreed. Record the base PR, ownership, dependency and intended merge order. For a single coordinated delivery, squash-merge C into B, then B into A, then obtain owner approval for A into main. Revalidate material changes at each integration boundary and qualify the final combined candidate. Child PRs remain recorded as merged. If a foundation must land first, follow the retargeting procedure below instead.

### Parallel related tasks with an integration parent

    PR B (reader)     -> integration branch
    PR C (validator)  -> integration branch
    PR D (report)     -> integration branch
    Integration PR    -> main

Use a held integration PR for related items that can proceed as sibling branches against an agreed foundation. If D requires B, target B initially rather than pretending the siblings are independent. Merge dependent children into their parents first, or reconcile and retarget once the needed base has actually merged. The integration owner sequences actual squash merges of the component PRs into the integration branch, verifies their merged status and checks the combined result. Review and qualify the integration PR before requesting owner approval to squash-merge into main.

## Merge and review rules

- **An implemented PR must be delivered through a real GitHub merge, not copied into another branch and closed with a link.** Use squash merges to retain the PR record, reasoning, reviews and issue relationships. Verify the target and head commit before merging and verify the merged state afterwards.
- Keep original PRs, issue references and review conversations. When a branch is superseded or its changes are already present, investigate a reviewed reconciliation that permits a real merge into an appropriate parent. A meaningful integration/provenance record may be used when necessary and redundant material removed in a subsequent parent commit. Do not manufacture functional changes, claim a merge without verification, or close implemented work unmerged merely to tidy the PR list. Refer genuinely abandoned or impossible cases to the owner.
- A child merged into an integration branch is integrated there, not delivered to main. Track issue acceptance and final integration explicitly; do not close an issue merely because an intermediate PR was merged.
- If a parent is squash-merged upstream before its children, Git ancestry differs. Reconcile each child's branch against its new base, then retarget the existing PR and inspect the complete diff. Use a normal base merge where sufficient; if rewriting a branch is genuinely necessary, coordinate with its owner, preserve the existing PR and use a verified lease only with explicit permission. Do not blindly retarget or duplicate already integrated changes.
- Keep the final candidate validated on its actual head. Batch coherent changes and avoid rerunning CI for unrelated work. Do not merge into main without explicit owner approval.

For transfer to a different repository, preserve the source PR through an actual merge in this workspace and deliver a separate destination PR through its normal merge process. Cross-repository references supplement those merge records; they are not a substitute for merging the original work.
