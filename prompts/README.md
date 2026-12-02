# Prompt development

This directory is reserved for future versioned AI engineering review prompts. No domain-specific review prompts have been implemented. Develop them only when explicitly assigned.

Use the [blank review prompt template](../templates/review-prompt.md), the [review evidence standard](../docs/review-evidence.md) and the root [agent instructions](../AGENTS.md).

Future prompts must define the review scope, required inputs, reference sources, approved tools, read-only or other authorised execution boundaries, evidence requirements, output schema and acceptance limitations. They must distinguish missing evidence from verified defects. Trial new prompts against synthetic or authorised cases with known defects and clean controls, and document the actual outcomes before recommending office adoption.

Do not store client data, inspected project files or confidential review results in this public repository.
