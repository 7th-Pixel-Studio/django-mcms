#!/usr/bin/env python3
"""
Delete every migration and generate a clean ``0001_initial`` for each app.

Used once, in milestone M1b, when existing databases may be thrown away.
Run from the repository root::

    uv run python scripts/reset_migrations.py

Afterwards, delete any old database (``mcms-demo/db.sqlite3``) and run
``migrate``. The script also writes ``migrations-new.zip`` with the generated
files, so they can be shared and reviewed.
"""

from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path

#: Repository root: this file lives in <root>/scripts/.
ROOT: Path = Path(__file__).resolve().parent.parent

#: Migration folders to reset: every MCMS app with models, and the demo app.
MIGRATION_DIRS: list[Path] = [
    *sorted((ROOT / "src" / "mcms").glob("*/migrations")),
    ROOT / "mcms-demo" / "mcms_demo" / "migrations",
]

#: App labels to generate migrations for (apps without models are skipped).
LABELS: list[str] = [
    "mcms_design",
    "mcms_files",
    "mcms_layouts",
    "mcms_pages",
    "mcms_plugins",
    "mcms_sites",
    "mcms_demo",
]

#: Archive of the generated files.
ARCHIVE: Path = ROOT / "migrations-new.zip"


def delete_old_migrations() -> list[Path]:
    """Delete migration modules, keeping each folder's ``__init__.py``."""
    deleted: list[Path] = []
    for folder in MIGRATION_DIRS:
        for path in folder.glob("[0-9][0-9][0-9][0-9]_*.py"):
            path.unlink()
            deleted.append(path)
        (folder / "__init__.py").touch()
    return deleted


def make_migrations() -> int:
    """Run ``makemigrations`` for every label through the demo project."""
    command = [sys.executable, "manage.py", "makemigrations", *LABELS]
    return subprocess.run(command, cwd=ROOT / "mcms-demo", check=False).returncode


def archive_new_migrations() -> int:
    """Zip the generated migration files; return how many there are."""
    files = [path for folder in MIGRATION_DIRS for path in sorted(folder.glob("0*.py"))]
    with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT))
    return len(files)


def main() -> int:
    """Delete, regenerate and archive migrations; return an exit code."""
    deleted = delete_old_migrations()
    print(f"Deleted {len(deleted)} old migration files.")
    code = make_migrations()
    if code != 0:
        print("makemigrations failed; see the output above.")
        return code
    count = archive_new_migrations()
    print(f"Wrote {count} new migration files to {ARCHIVE.name}.")
    print("Next: delete mcms-demo/db.sqlite3 if it exists, then run migrate.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
