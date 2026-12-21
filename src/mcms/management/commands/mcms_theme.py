"""
``manage.py mcms_theme``: check, export and import themes.

* ``mcms_theme check [THEME …] [--errors-only]``: check theme files or stored
  themes (all stored themes without arguments).
* ``mcms_theme export THEME [--output FILE]``: write a stored theme's file
  (to the terminal without ``--output``).
* ``mcms_theme import FILE [--replace | --as-copy IDENTIFIER [--name NAME]]``:
  import a theme file. When its identifier is taken, ``--replace`` gives the
  stored theme the file's design (it keeps its sites), ``--as-copy`` imports
  it under another identifier; without either, nothing is saved.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

from mcms.design.checker import Problem, check_theme


class Command(BaseCommand):
    """Check, export and import themes (ADR-008)."""

    help = (
        "check [THEME ...]: check theme files or stored themes (every stored "
        "theme without arguments; status 1 when a theme has errors). "
        "export THEME [--output FILE]: write a stored theme as a JSON file. "
        "import FILE [--replace | --as-copy IDENTIFIER [--name NAME]]: import a "
        "theme file."
    )

    def add_arguments(self, parser: CommandParser) -> None:
        """The action, then files or identifiers, then options."""
        parser.add_argument("action", choices=["check", "export", "import"])
        parser.add_argument(
            "themes",
            nargs="*",
            help="check: theme files or identifiers; export: an identifier; "
            "import: a file.",
        )
        parser.add_argument(
            "--errors-only", action="store_true", help="check: do not show warnings."
        )
        parser.add_argument(
            "--output", help="export: the file to write (default: the terminal)."
        )
        conflict = parser.add_mutually_exclusive_group()
        conflict.add_argument(
            "--replace",
            action="store_true",
            help="import: replace the stored theme with the same identifier.",
        )
        conflict.add_argument(
            "--as-copy",
            metavar="IDENTIFIER",
            help="import: import under this identifier if the file's is taken.",
        )
        parser.add_argument("--name", default="", help="import: the copy's name.")

    def handle(self, *args: Any, **options: Any) -> None:
        """Run the action."""
        action = options["action"]
        if action == "export":
            self._export(options)
        elif action == "import":
            self._import(options)
        else:
            self._check(options)

    # --- check --------------------------------------------------------------

    def _check(self, options: dict[str, Any]) -> None:
        """Check each theme and report its problems."""
        targets = list(options["themes"]) or self._stored_identifiers()
        if not targets:
            self.stdout.write("No themes to check.")
            return
        failed = 0
        for target in targets:
            name, data = self._load(target)
            problems = check_theme(data)
            if options["errors_only"]:
                problems = [problem for problem in problems if problem.level == "error"]
            failed += self._report(name, problems)
        if failed:
            raise CommandError(f"{failed} theme(s) have errors.")

    def _report(self, name: str, problems: list[Problem]) -> int:
        """Print the problems of one theme; return 1 if it has errors."""
        errors = [problem for problem in problems if problem.level == "error"]
        if not problems:
            self.stdout.write(self.style.SUCCESS(f"{name}: OK"))
            return 0
        style = self.style.ERROR if errors else self.style.WARNING
        self.stdout.write(
            style(
                f"{name}: {len(errors)} error(s), {len(problems) - len(errors)} warning(s)"
            )
        )
        for problem in problems:
            self.stdout.write(f"  {problem}")
        return 1 if errors else 0

    @staticmethod
    def _stored_identifiers() -> list[str]:
        from mcms.design.models.theme import ThemeModel

        return list(ThemeModel.objects.values_list("identifier", flat=True))

    def _load(self, target: str) -> tuple[str, Any]:
        """Return a display name and the theme JSON for a file or identifier."""
        path = Path(target)
        if path.suffix == ".json" or path.exists():
            try:
                return str(path), json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise CommandError(f"{path}: {error}") from error
        from mcms.design.transfer import theme_file_data

        repository = self._repository()
        return target, theme_file_data(self._stored(target), repository)

    # --- export and import ------------------------------------------------------

    @staticmethod
    def _repository() -> Any:
        from mcms.design.repository import ThemeRepository
        from mcms.design.runtime import get_design_manager

        manager = get_design_manager()
        return ThemeRepository(importer=manager.importer, exporter=manager.exporter)

    def _stored(self, identifier: str) -> Any:
        """Return the stored theme ``identifier``; a command error if none."""
        from mcms.design.exceptions import ThemeRepositoryError

        try:
            return self._repository().get(identifier=identifier)
        except ThemeRepositoryError as error:
            raise CommandError(
                f"No theme file or stored theme '{identifier}'."
            ) from error

    @staticmethod
    def _one(options: dict[str, Any], what: str) -> str:
        themes = list(options["themes"])
        if len(themes) != 1:
            raise CommandError(f"Give one {what}.")
        return str(themes[0])

    def _export(self, options: dict[str, Any]) -> None:
        """Write a stored theme's file."""
        from mcms.design.transfer import theme_file_text

        theme = self._stored(self._one(options, "theme identifier"))
        text = theme_file_text(theme, self._repository())
        output = options.get("output")
        if not output:
            self.stdout.write(text, ending="")
            return
        try:
            Path(output).write_text(text, encoding="utf-8")
        except OSError as error:
            raise CommandError(f"{output}: {error}") from error
        self.stdout.write(self.style.SUCCESS(f"Wrote {theme.identifier} to {output}."))

    def _import(self, options: dict[str, Any]) -> None:
        """Import a theme file."""
        from mcms.design.transfer import (
            OnConflict,
            ThemeExistsError,
            ThemeImportError,
            import_theme,
            read_theme_file,
        )

        path = Path(self._one(options, "theme file"))
        try:
            data = read_theme_file(path.read_bytes())
        except OSError as error:
            raise CommandError(f"{path}: {error}") from error
        except ThemeImportError as error:
            raise CommandError(f"{path}: {error}") from error
        on_conflict = OnConflict.REFUSE
        if options.get("replace"):
            on_conflict = OnConflict.REPLACE
        elif options.get("as_copy"):
            on_conflict = OnConflict.COPY
        try:
            result = import_theme(
                data,
                self._repository(),
                on_conflict=on_conflict,
                copy_identifier=options.get("as_copy") or "",
                copy_name=options.get("name") or "",
            )
        except ThemeExistsError as error:
            raise CommandError(
                f"{error} Use --replace or --as-copy IDENTIFIER."
            ) from error
        except ThemeImportError as error:
            for problem in error.problems:
                self.stdout.write(f"  {problem}")
            raise CommandError(f"{path}: {error}") from error
        verb = "Replaced" if result.replaced else "Imported"
        self.stdout.write(
            self.style.SUCCESS(
                f"{verb} {result.theme.name} ({result.theme.identifier})."
            )
        )
