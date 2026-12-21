#!/usr/bin/env python3
"""
Run every project check and write one report you can paste into a review.

Usage (from the repository root)::

    uv run python scripts/check.py              # all checks, SQLite
    uv run python scripts/check.py --postgres   # tests against Postgres too
    uv run python scripts/check.py --only tests # one check: lint, format, types,
                                                # migrations, tests, js, docs

The docs check builds the documentation site and fails on any Sphinx warning.
It runs once the docs tools are installed (``uv sync --all-packages --all-extras --group docs``) and is
skipped until then.

The checks are the same ones CI runs. The full output is written to
``check-report.txt`` (not committed); the end of the console output is a short
summary of which checks passed.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

#: Repository root: this file lives in <root>/scripts/.
ROOT: Path = Path(__file__).resolve().parent.parent

#: Where the full report is written.
REPORT_PATH: Path = ROOT / "check-report.txt"

#: Folders the Python tools look at.
PYTHON_PATHS: tuple[str, ...] = ("src", "tests", "mcms-demo", "scripts")

#: Folder holding the editor's JavaScript tests (Node's built-in runner).
JS_TEST_DIR: Path = ROOT / "tests" / "editor" / "js"

#: The modules the documentation build needs (the ``docs`` dependency group).
DOCS_MODULES: tuple[str, ...] = (
    "sphinx",
    "myst_parser",
    "pydata_sphinx_theme",
    "sphinxcontrib.mermaid",
)


def _missing_docs_modules() -> list[str]:
    """The documentation modules that are not installed."""
    missing = []
    for name in DOCS_MODULES:
        try:
            found = importlib.util.find_spec(name) is not None
        except ModuleNotFoundError:  # the parent package (sphinxcontrib) is missing
            found = False
        if not found:
            missing.append(name)
    return missing


@dataclass(slots=True)
class Check:
    """One named command and, once run, its outcome."""

    name: str
    command: list[str]
    env: dict[str, str] = field(default_factory=dict)
    skipped_reason: str | None = None
    return_code: int | None = None
    output: str = ""
    seconds: float = 0.0

    @property
    def passed(self) -> bool:
        """A skipped check counts as passed; it is listed as skipped in the summary."""
        return self.skipped_reason is not None or self.return_code == 0


def build_checks(postgres: bool) -> list[Check]:
    """Return the checks in the order they run: fastest first."""
    python = sys.executable
    checks = [
        Check("lint", [python, "-m", "ruff", "check", *PYTHON_PATHS]),
        Check("format", [python, "-m", "ruff", "format", "--check", *PYTHON_PATHS]),
        # The Django plugin imports tests.settings, so the root must be importable.
        Check(
            "types",
            [python, "-m", "mypy", "--show-traceback"],
            env={"PYTHONPATH": str(ROOT)},
        ),
        # Fails when a model changed without a migration being created.
        Check(
            "migrations",
            [python, "-m", "django", "makemigrations", "--check", "--dry-run"],
            env={"DJANGO_SETTINGS_MODULE": "tests.settings", "PYTHONPATH": str(ROOT)},
        ),
        Check(
            "tests",
            [python, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        ),
    ]
    if postgres:
        checks.append(
            Check(
                "tests-postgres",
                [python, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
                env={"MCMS_TEST_DATABASE": "postgres"},
            )
        )

    # Node's runner takes files (a folder is not accepted by every version).
    js_tests = sorted(str(path) for path in JS_TEST_DIR.glob("*.test.mjs"))
    js = Check("js", ["node", "--test", *js_tests])
    if shutil.which("node") is None:
        js.skipped_reason = "Node.js is not installed"
    elif not js_tests:
        js.skipped_reason = "no JavaScript tests yet"
    checks.append(js)

    # The documentation site, as the docs workflow builds it: any warning fails.
    docs = Check(
        "docs",
        [
            python,
            "-m",
            "sphinx",
            "-W",
            "--keep-going",
            "-E",
            "-q",
            "-b",
            "html",
            "docs",
            str(Path("docs") / "_build" / "html"),
        ],
    )
    if missing := _missing_docs_modules():
        docs.skipped_reason = f"{', '.join(missing)} not installed (see DEVELOPMENT.md)"
    checks.append(docs)
    return checks


def run(check: Check) -> None:
    """Run one check from the repository root and store its outcome on the check."""
    if check.skipped_reason is not None:
        return
    started = time.monotonic()
    try:
        completed = subprocess.run(
            check.command,
            cwd=ROOT,
            env={**os.environ, **check.env},
            capture_output=True,
            text=True,
            check=False,
        )
        check.return_code = completed.returncode
        check.output = completed.stdout + completed.stderr
    except FileNotFoundError as error:
        # The tool itself is missing, e.g. dev dependencies not installed.
        check.return_code = 127
        check.output = f"Could not start {check.command[0]!r}: {error}\n"
    check.seconds = time.monotonic() - started


def format_report(checks: list[Check]) -> str:
    """Return the full report: environment, summary, then each check's output."""
    lines = [
        "django-mcms check report",
        f"Generated: {datetime.now(UTC):%Y-%m-%d %H:%M UTC}",
        f"Python: {platform.python_version()} on {platform.system()}",
        "",
        "Summary",
        "-------",
        *summarise(checks),
        "",
    ]
    for check in checks:
        if check.skipped_reason is not None:
            continue
        lines += [
            "=" * 72,
            f"{check.name}: {'PASSED' if check.passed else 'FAILED'} "
            f"(exit {check.return_code}, {check.seconds:.1f}s)",
            "$ " + " ".join(check.command),
            "=" * 72,
            check.output.rstrip(),
            "",
        ]
    return "\n".join(lines) + "\n"


def summarise(checks: list[Check]) -> list[str]:
    """Return one line per check, e.g. ``tests    FAILED``."""
    lines = []
    for check in checks:
        if check.skipped_reason is not None:
            status = f"skipped ({check.skipped_reason})"
        else:
            status = "passed" if check.passed else "FAILED"
        lines.append(f"{check.name:<16}{status}")
    return lines


def main() -> int:
    """Parse arguments, run the checks, write the report and return an exit code."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--postgres",
        action="store_true",
        help="also run the tests against Postgres (needs the POSTGRES_* variables)",
    )
    parser.add_argument(
        "--only",
        choices=["lint", "format", "types", "migrations", "tests", "js", "docs"],
        help="run a single check",
    )
    arguments = parser.parse_args()

    checks = build_checks(postgres=arguments.postgres)
    if arguments.only:
        checks = [check for check in checks if check.name.startswith(arguments.only)]

    for check in checks:
        print(f"Running {check.name}...", flush=True)
        run(check)

    REPORT_PATH.write_text(format_report(checks), encoding="utf-8")
    print()
    print("\n".join(summarise(checks)))
    print(f"\nFull report: {REPORT_PATH.relative_to(ROOT)}")
    return 0 if all(check.passed for check in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
