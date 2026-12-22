"""
The layer rule of docs/Architecture/04-Package-Architecture.md.

A sub-package of ``mcms`` may import only from sub-packages in a lower rank.
The ranks below are the layers of that document, with the order *inside* a
layer made explicit (components before render, templates before plugins,
seeds and the theme store before the management commands).
Change the document and this table together.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

#: Root of the import package, src/mcms/.
PACKAGE: Path = Path(__file__).resolve().parent.parent / "src" / "mcms"

#: The top-level modules of ``mcms`` (runtime, views, urls…) are ``"(runtime)"``.
RUNTIME = "(runtime)"

RANKS: dict[str, int] = {
    # Foundation
    "core": 0,
    # Building blocks
    "content": 1,
    "data": 1,
    "design": 1,
    "sites": 1,
    "files": 1,
    # Presentation
    "components": 2,
    "render": 3,
    # Features
    "templates": 4,
    "layouts": 4,
    "pages": 4,
    "plugins": 5,
    "sections": 5,  # places sections in pages and layouts (it reads both)
    "menus": 5,  # links to pages (it reads them)
    # Runtime
    RUNTIME: 6,
    # Tools
    "editor": 7,
    "seeds": 7,
    "themestore": 8,  # installs themes and loads starters (pages, layouts)
    "management": 9,  # the commands use seeds and the theme store
}


def _owner(module: str) -> str | None:
    """Return the sub-package a dotted ``mcms`` module belongs to."""
    parts = module.split(".")
    if parts[0] != "mcms" or module == "mcms":
        # ``import mcms`` reads only the package itself (its version, its
        # folder); mcms/__init__.py imports nothing.
        return None
    if len(parts) > 1 and (PACKAGE / parts[1]).is_dir():
        return parts[1]
    return RUNTIME


def _imports(tree: ast.Module) -> list[tuple[int, str]]:
    """Return ``(line, module)`` for every absolute import in ``tree``."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.append((node.lineno, node.module))
        elif isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
    return found


def _violations() -> list[str]:
    problems: list[str] = []
    for file in sorted(PACKAGE.rglob("*.py")):
        relative = file.relative_to(PACKAGE)
        if "migrations" in relative.parts:
            continue
        source = (
            relative.parts[0]
            if len(relative.parts) > 1 and (PACKAGE / relative.parts[0]).is_dir()
            else RUNTIME
        )
        for line, module in _imports(ast.parse(file.read_text(encoding="utf-8"))):
            target = _owner(module)
            if target is None or target == source:
                continue
            if RANKS[target] >= RANKS[source]:
                problems.append(
                    f"mcms/{relative}:{line}: {source} (rank {RANKS[source]}) "
                    f"imports {module} ({target}, rank {RANKS[target]})"
                )
    return problems


def test_every_sub_package_has_a_rank() -> None:
    packages = {
        path.name
        for path in PACKAGE.iterdir()
        if path.is_dir() and (path / "__init__.py").exists()
    }
    assert packages | {RUNTIME} == set(RANKS)


def test_sub_packages_import_only_lower_layers() -> None:
    violations = _violations()
    if violations:
        pytest.fail("\n".join(violations))
