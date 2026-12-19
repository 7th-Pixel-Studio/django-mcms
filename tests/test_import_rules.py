"""
Guard against circular imports caused by package ``__init__`` re-exports.

Inside ``mcms``, a module must import a name from the module that defines it, not
through a package ``__init__.py`` that merely re-exports it. Importing through a
re-export makes the result depend on the order of lines in that ``__init__.py``,
which tools such as ruff's import sorter are free to change (this caused the
circular import found after M0).

Tests, the demo and third-party code may still use the public re-exports.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

#: Root of the import package, src/mcms/.
SRC: Path = Path(__file__).resolve().parent.parent / "src"


def _dotted_name(path: Path) -> str:
    """Return the module name for a file under ``src/``, e.g. ``mcms.render.tree``."""
    parts = list(path.relative_to(SRC).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _reexported_names(package: str) -> set[str]:
    """Return the names a package's ``__init__.py`` imports from other modules."""
    init = SRC.joinpath(*package.split(".")) / "__init__.py"
    names: set[str] = set()
    for node in ast.parse(init.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            names.update(alias.asname or alias.name for alias in node.names)
    return names


def _violations() -> list[str]:
    """Return ``file:line`` descriptions of every import through a re-export."""
    found: list[str] = []
    for file in sorted(SRC.rglob("*.py")):
        module = _dotted_name(file)
        tree = ast.parse(file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not (
                isinstance(node, ast.ImportFrom) and node.level == 0 and node.module
            ):
                continue
            target = node.module
            if not target.startswith("mcms.") or target == module:
                continue
            init = SRC.joinpath(*target.split(".")) / "__init__.py"
            if not init.exists():
                continue  # a plain module, not a package
            reexported = _reexported_names(target)
            for alias in node.names:
                if alias.name in reexported:
                    found.append(
                        f"{file.relative_to(SRC)}:{node.lineno}: import {alias.name} "
                        f"from its defining module instead of {target}"
                    )
    return found


def test_no_imports_through_package_reexports() -> None:
    """No module in ``mcms`` imports a name through a package re-export."""
    violations = _violations()
    if violations:
        pytest.fail("\n".join(violations))
