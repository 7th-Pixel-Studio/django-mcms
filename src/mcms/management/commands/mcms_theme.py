"""``manage.py mcms_theme check``: check theme files or stored themes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

from mcms.design.checker import Problem, check_theme


class Command(BaseCommand):
    """Check themes against ADR-008: role tokens, value language, references."""

    help = (
        "Check themes. Give JSON files and/or identifiers of stored themes; "
        "with no argument, every stored theme is checked. Exits with status 1 "
        "when a theme has errors."
    )

    def add_arguments(self, parser: CommandParser) -> None:
        """``check`` followed by files or identifiers."""
        parser.add_argument("action", choices=["check"])
        parser.add_argument(
            "themes", nargs="*", help="Theme JSON files or identifiers."
        )
        parser.add_argument(
            "--errors-only", action="store_true", help="Do not show warnings."
        )

    def handle(self, *args: Any, **options: Any) -> None:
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

    @staticmethod
    def _load(target: str) -> tuple[str, Any]:
        """Return a display name and the theme JSON for a file or identifier."""
        path = Path(target)
        if path.suffix == ".json" or path.exists():
            try:
                return str(path), json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise CommandError(f"{path}: {error}") from error

        from mcms.design.models.theme import ThemeModel

        model = ThemeModel.objects.filter(identifier=target).first()
        if model is None:
            raise CommandError(f"No theme file or stored theme '{target}'.")
        # The stored form: rebuild the JSON the checker reads.
        breakpoints = model.breakpoints or {}
        return target, {
            "metadata": {
                "identifier": model.identifier,
                "name": model.name,
                "responsive": {"breakpoints": breakpoints},
            },
            "tokens": model.tokens or {},
            "styles": model.styles or {},
            "animations": model.animations or {},
        }
