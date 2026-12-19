#!/usr/bin/env python3
"""
Create the skeleton for a new MCMS sub-package (replaces create-package.bat).

Usage (from the repository root)::

    uv run python scripts/new_subpackage.py search "Site search"

This creates:

* ``src/mcms/<name>/__init__.py`` and ``apps.py`` (a Django app labelled ``mcms_<name>``)
* ``tests/<name>/test_<name>_apps.py``, a first test that the app loads
* ``docs/Packages/<name>.md``, a page to describe the sub-package

Afterwards, add ``"mcms.<name>.apps.<Class>"`` to ``INSTALLED_APPS`` in
``tests/settings.py`` and in the demo settings, and add the sub-package to the
table in DEVELOPMENT.md.
"""

from __future__ import annotations

import argparse
import keyword
import re
import sys
from pathlib import Path

#: Repository root: this file lives in <root>/scripts/.
ROOT: Path = Path(__file__).resolve().parent.parent

#: Sub-package names: lowercase letters, digits and underscores, starting with a letter.
NAME_PATTERN: re.Pattern[str] = re.compile(r"^[a-z][a-z0-9_]*$")


def class_name(name: str) -> str:
    """Return the AppConfig class name for a sub-package, e.g. ``search`` -> ``MCMSSearchConfig``."""
    return "MCMS" + "".join(part.capitalize() for part in name.split("_")) + "Config"


def files_for(name: str, title: str) -> dict[Path, str]:
    """Return every file to create, keyed by path relative to the repository root."""
    config = class_name(name)
    return {
        Path("src/mcms") / name / "__init__.py": f'"""{title} for django-mcms."""\n',
        Path("src/mcms") / name / "apps.py": (
            f'"""Django application configuration for ``mcms.{name}``."""\n\n'
            "from __future__ import annotations\n\n"
            "from django.apps import AppConfig\n\n\n"
            f"class {config}(AppConfig):\n"
            f'    """Registers ``mcms.{name}`` with Django."""\n\n'
            f'    name = "mcms.{name}"\n'
            f'    label = "mcms_{name}"\n'
            f'    verbose_name = "MCMS {title}"\n'
        ),
        Path("tests") / name / f"test_{name}_apps.py": (
            f'"""Tests for the ``mcms.{name}`` app configuration."""\n\n'
            "from __future__ import annotations\n\n"
            "from django.apps import apps\n\n\n"
            "def test_app_is_installed() -> None:\n"
            f'    """The sub-package is registered under the label ``mcms_{name}``."""\n'
            f'    assert apps.get_app_config("mcms_{name}").name == "mcms.{name}"\n'
        ),
        Path("docs/Packages") / f"{name}.md": (
            f"# mcms.{name}\n\n{title}.\n\n## Responsibilities\n\n## Public API\n"
        ),
    }


def main() -> int:
    """Validate the arguments, refuse to overwrite anything, then write the files."""
    parser = argparse.ArgumentParser(description="Create a new MCMS sub-package.")
    parser.add_argument("name", help="sub-package name, e.g. search")
    parser.add_argument("title", help='human-readable title, e.g. "Site search"')
    arguments = parser.parse_args()

    name: str = arguments.name
    if not NAME_PATTERN.match(name) or keyword.iskeyword(name):
        print(f"Invalid name {name!r}: use lowercase letters, digits and underscores.")
        return 2

    files = files_for(name, arguments.title)
    existing = [path for path in files if (ROOT / path).exists()]
    if existing:
        print("Nothing created; these files already exist:")
        print("\n".join(f"  {path}" for path in existing))
        return 1

    for path, content in files.items():
        target = ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"created {path}")
    print(f'\nNext: add "mcms.{name}.apps.{class_name(name)}" to INSTALLED_APPS.')
    return 0


if __name__ == "__main__":
    sys.exit(main())
