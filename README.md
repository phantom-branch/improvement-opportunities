# Engineering improvement opportunities

Development workspace for reusable engineering and hydrology tools, model review procedures and office templates. Validated improvements can be proposed for integration into [ryan-tools](https://github.com/Chain-Frost/ryan-tools) or another appropriate maintained repository.

**This is an incubation repository, not an approved production engineering toolkit.** A merged change is not by itself evidence of suitability for design or project delivery.

## Start here

- [AGENTS.md](AGENTS.md): mandatory instructions for agents and contributors.
- [Improvement backlog](docs/backlog.md): proposed work, priorities and acceptance outcomes.
- [Development and promotion guide](docs/development.md): workflow, architecture, testing and transfer to maintained tools.
- [Parallel development guide](docs/parallel-development.md): task ownership, isolated work and stacked PRs.
- [Prompt development](prompts/README.md): conventions and a blank template for future model and calculation review prompts.
- [Work item record](templates/work-item.md): scope, methodology, validation and handoff template.
- [Reference fixture guidance](tests/fixtures/README.md): independently derived expected values and data provenance.
- [Template development](templates/README.md): QGIS, Word and other office assets.

## Python development

Target Python 3.11–3.15, using 3.11-compatible syntax and APIs. Develop with Python 3.15 or another supported local version. Hosted CI runs only Python 3.11; newer-version compatibility is a target, not a claim of completed testing. From the repository root:

    python -m pip install -e ".[dev]"
    python -m ruff format --check .
    python -m ruff check .
    python -m pyright
    python -m pytest
    python -m build

New work starts only on explicit assignment. Discover active work through GitHub issues and PRs and find each tool's instructions and validation evidence alongside its own files. Keep this README stable; do not edit it to register individual improvements.

## Working with project data

This repository is public. Use synthetic or explicitly authorised public fixtures. Do not commit client models, survey data, reports, credentials, proprietary datasets or restricted third-party material. Review licences and redistribution rights before adding dependencies or data; do not assume that a public repository grants permission to reuse its contents.
