# Engineering improvement opportunities

Development workspace for reusable engineering and hydrology tools, model review procedures and office templates. Validated improvements can be proposed for integration into [ryan-tools](https://github.com/Chain-Frost/ryan-tools) or another appropriate maintained repository.

**This is an incubation repository, not an approved production engineering toolkit.** A merged change is not by itself evidence of suitability for design or project delivery.

## Start here

- [AGENTS.md](AGENTS.md): mandatory instructions for agents and contributors.
- [Improvement backlog](docs/backlog.md): proposed work, priorities and acceptance outcomes.
- [Development and promotion guide](docs/development.md): workflow, architecture, testing and transfer to maintained tools.
- [Prompt development](prompts/README.md): conventions and a blank template for future model and calculation review prompts.
- [Work item record](templates/work-item.md): scope, methodology, validation and handoff template.
- [Reference fixture guidance](tests/fixtures/README.md): independently derived expected values and data provenance.
- [Template development](templates/README.md): QGIS, Word and other office assets.

## Python development

Use Python 3.14 for development where available; retain Python 3.11-compatible syntax. The intended support range is 3.11–3.14. From the repository root:

    python -m pip install -e ".[dev]"
    python -m ruff format --check .
    python -m ruff check .
    python -m pyright
    python -m pytest
    python -m build

The package is intentionally empty apart from its import boundary. A smoke test verifies that the Python package can be imported. No engineering calculation, model review prompt or office template asset has been implemented. New work starts only on explicit assignment.

## Working with project data

This repository is public. Use synthetic or explicitly authorised public fixtures. Do not commit client models, survey data, reports, credentials, proprietary datasets or restricted third-party material. Review licences and redistribution rights before adding dependencies or data; do not assume that a public repository grants permission to reuse its contents.
