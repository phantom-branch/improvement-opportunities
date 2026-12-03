"""Framework smoke test; engineering tests are added with assigned work."""

from importlib import import_module


def test_package_imports() -> None:
    assert import_module("improvement_opportunities").__name__ == "improvement_opportunities"
