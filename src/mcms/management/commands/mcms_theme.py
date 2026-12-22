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

The theme store (M14):

* ``mcms_theme store``: list the store's themes.
* ``mcms_theme install-store THEME [--release X.Y.Z]``: install a store
  release (default: the latest), beside any installed version.
* ``mcms_theme install-package PATH [--path FOLDER]``: install a package from a
  folder or ZIP file (not reviewed).
* ``mcms_theme check-package PATH [--path FOLDER]``: check a package and print
  its digest, as the store does.
* ``mcms_theme starter THEME-VERSION --site ID [--use-theme] [--publish]
  [--dry-run]``: load an installed version's starter into a site
  (``business@1.0.0``, or the theme's identifier).
* ``mcms_theme export-package THEME --output FOLDER --release X.Y.Z
  [--site ID --pages home,about --layouts main] [--author …]``: write a
  theme (and a site's pages) as a package for the store.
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
        parser.add_argument(
            "action",
            choices=[
                "check",
                "export",
                "import",
                "store",
                "install-store",
                "install-package",
                "check-package",
                "starter",
                "export-package",
            ],
        )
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
        parser.add_argument(
            "--name",
            default="",
            help="import: the copy's name; export-package: the theme's.",
        )
        store = parser.add_argument_group("theme store")
        store.add_argument(
            "--release",
            default="",
            help="install-store, export-package: the version, X.Y.Z (--version is Django's own).",
        )
        store.add_argument(
            "--path",
            default="",
            help="install-package, check-package: the package's folder.",
        )
        store.add_argument(
            "--site", type=int, help="starter, export-package: the site's id."
        )
        store.add_argument(
            "--use-theme", action="store_true", help="starter: use the theme."
        )
        store.add_argument(
            "--publish", action="store_true", help="starter: publish the pages."
        )
        store.add_argument("--dry-run", action="store_true", help="starter: only list.")
        store.add_argument(
            "--with-plugins",
            action="store_true",
            help=(
                "install-store, install-package: also install (from the plugin store) "
                "and turn on the plugins the theme needs."
            ),
        )
        store.add_argument(
            "--pages", default="", help="export-package: page identifiers."
        )
        store.add_argument(
            "--layouts", default="", help="export-package: layout identifiers."
        )
        store.add_argument("--author", default="", help="export-package: the author.")
        store.add_argument(
            "--description", default="", help="export-package: one sentence."
        )
        store.add_argument(
            "--requires", default=">=0.4.0", help="export-package: requires_mcms."
        )
        store.add_argument(
            "--identifier", default="", help="export-package: the store identifier."
        )

    def handle(self, *args: Any, **options: Any) -> None:
        """Run the action."""
        action = options["action"]
        store_actions = {
            "store": self._store,
            "install-store": self._install_store,
            "install-package": self._install_package,
            "check-package": self._check_package,
            "starter": self._starter,
            "export-package": self._export_package,
        }
        if action == "export":
            self._export(options)
        elif action == "import":
            self._import(options)
        elif action in store_actions:
            store_actions[action](options)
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

    # --- the theme store (M14) -----------------------------------------------------

    def _store(self, options: dict[str, Any]) -> None:
        """List the store's themes."""
        from mcms.plugins.requirements import normalise
        from mcms.themestore import manager
        from mcms.themestore.exceptions import ThemeStoreError

        try:
            index = manager.store_index(refresh=True)
        except ThemeStoreError as error:
            raise CommandError(str(error)) from error
        installed = manager.installed_versions()
        if not index.themes:
            self.stdout.write("The store has no themes yet.")
        for theme in index.themes:
            latest = theme.latest
            versions = ", ".join(
                item.version for item in installed.get(theme.identifier, [])
            )
            needs = (
                ""
                if latest.compatible
                else f"  [needs MCMS {normalise(latest.requires_mcms)}]"
            )
            have = f"  (installed: {versions})" if versions else ""
            self.stdout.write(
                f"{theme.identifier} {latest.version}  {theme.name} by {theme.author}{needs}{have}"
            )

    def _install_store(self, options: dict[str, Any]) -> None:
        """Install a store release."""
        from mcms.themestore import manager
        from mcms.themestore.exceptions import ThemeStoreError

        identifier = self._one(options, "store theme")
        try:
            record = manager.install_from_store(
                identifier,
                version=options["release"] or None,
                with_plugins=options["with_plugins"],
            )
        except ThemeStoreError as error:
            raise CommandError(self._plugins_hint(error)) from error
        self.stdout.write(
            self.style.SUCCESS(
                f"Installed {record} as the theme '{record.theme.identifier}'. No site uses "
                "it yet."
            )
        )

    @staticmethod
    def _plugins_hint(error: Exception) -> str:
        """The error, with how to provide missing plugins."""
        from mcms.themestore.exceptions import PluginsNeededError

        if not isinstance(error, PluginsNeededError):
            return str(error)
        lines = [
            "The theme needs plugins that are not ready:",
            *(f"  {need.describe()}" for need in error.needs),  # type: ignore[attr-defined]
            "Run again with --with-plugins to install and turn them on, or provide "
            "them first (mcms_plugins).",
        ]
        return "\n".join(lines)

    def _read_package(self, options: dict[str, Any]) -> Any:
        from mcms.themestore.exceptions import ThemeStoreError
        from mcms.themestore.manager import read_package

        source = Path(self._one(options, "package folder or ZIP file"))
        try:
            return read_package(source, options["path"])
        except ThemeStoreError as error:
            raise CommandError(str(error)) from error

    def _check_package(self, options: dict[str, Any]) -> None:
        """Check a package and print what the store would list."""
        from mcms.plugins.requirements import normalise

        package = self._read_package(options)
        self.stdout.write(
            self.style.SUCCESS(f"{package.identifier} {package.version}: OK")
        )
        self.stdout.write(
            f"  {len(package.layouts)} layout(s), {len(package.pages)} page(s), "
            f"{len(package.sections)} shared section(s), "
            f"{len(package.templates)} template(s), "
            f"{len(package.credits)} photo credit(s); {package.files} files, "
            f"{package.size} bytes"
        )
        if package.requires_mcms:
            self.stdout.write(f"  requires_mcms: {normalise(package.requires_mcms)}")
        for plugin in package.plugins:
            source = "bundled with MCMS" if plugin.bundled else "plugin store"
            wanted = f" {normalise(plugin.requires)}" if plugin.requires else ""
            self.stdout.write(f"  plugin: {plugin.identifier}{wanted} ({source})")
        self.stdout.write(f"  sha256: {package.digest}")

    def _install_package(self, options: dict[str, Any]) -> None:
        """Install a package file (not reviewed)."""
        from mcms.themestore import manager
        from mcms.themestore.exceptions import ThemeStoreError

        package = self._read_package(options)
        try:
            record = manager.install_package(
                package, with_plugins=options["with_plugins"]
            )
        except ThemeStoreError as error:
            raise CommandError(self._plugins_hint(error)) from error
        self.stdout.write(
            self.style.SUCCESS(
                f"Installed {record} as the theme '{record.theme.identifier}' (from a "
                "package file: not reviewed)."
            )
        )

    def _installed(self, target: str) -> Any:
        """``business@1.0.0``, ``business`` (the newest) or a theme identifier."""
        from mcms.themestore.models import StoreThemeModel
        from mcms.themestore.store import version_key

        identifier, _, version = target.partition("@")
        records = StoreThemeModel.objects.select_related("theme").filter(
            store_identifier=identifier
        )
        if version:
            records = records.filter(version=version)
        found = sorted(
            records, key=lambda item: version_key(item.version), reverse=True
        )
        if not found:
            found = list(
                StoreThemeModel.objects.select_related("theme").filter(
                    theme__identifier=target
                )
            )
        if not found:
            raise CommandError(f"No installed store theme '{target}'.")
        return found[0]

    def _starter(self, options: dict[str, Any]) -> None:
        """Load an installed version's starter into a site."""
        from mcms.themestore import manager
        from mcms.themestore.exceptions import ThemeStoreError

        record = self._installed(self._one(options, "installed store theme"))
        site_id = options.get("site")
        if not site_id:
            raise CommandError("Give the site with --site ID.")
        plan = manager.plan_starter(record, site_id)
        lines = plan.summary()
        if options["dry_run"]:
            self.stdout.write(
                f"Loading the starter of {record} into site {site_id} adds:"
            )
            for line in lines or ["nothing (no starter)"]:
                self.stdout.write(f"  {line}")
            self._warn_plugins(plan)
            return
        try:
            added = manager.load_starter(
                record,
                site_id,
                use_theme=options["use_theme"],
                publish=options["publish"],
            )
        except ThemeStoreError as error:
            raise CommandError(f"Nothing was added: {error}") from error
        self.stdout.write(self.style.SUCCESS(f"Added to site {site_id}:"))
        for line in added:
            self.stdout.write(f"  {line}")
        self._warn_plugins(plan)

    def _warn_plugins(self, plan: Any) -> None:
        """Name the needed plugins that are not ready."""
        missing = plan.missing_plugins()
        if missing:
            self.stdout.write(
                self.style.WARNING(
                    "These plugins are not installed or not on; the parts of the pages "
                    "that use them do nothing until they are: "
                    + ", ".join(need.name for need in missing)
                )
            )

    def _export_package(self, options: dict[str, Any]) -> None:
        """Write a theme (and a site's pages) as a package."""
        from mcms.themestore.exceptions import ThemeStoreError
        from mcms.themestore.export import export_package, write_files

        identifier = self._one(options, "theme identifier")
        output = options.get("output")
        if not output or not options["release"]:
            raise CommandError("Give --output FOLDER and --release X.Y.Z.")

        def names(value: str) -> list[str]:
            return [item.strip() for item in value.split(",") if item.strip()]

        try:
            result = export_package(
                identifier,
                version=options["release"],
                author=options["author"],
                description=options["description"],
                requires_mcms=options["requires"],
                package_identifier=options["identifier"],
                name=options.get("name") or "",
                site_id=options.get("site"),
                layouts=names(options["layouts"]),
                pages=names(options["pages"]),
            )
            write_files(result.files, Path(output))
        except ThemeStoreError as error:
            raise CommandError(str(error)) from error
        self.stdout.write(
            self.style.SUCCESS(f"Wrote {len(result.files)} files to {output}.")
        )
        if result.problems:
            self.stdout.write(
                self.style.WARNING("The package is not ready for the store yet:")
            )
            for problem in result.problems:
                self.stdout.write(f"  {problem}")
            self.stdout.write(
                "Fix it in the folder, then run: manage.py mcms_theme check-package "
                f"{output}"
            )
        else:
            self.stdout.write(f"  sha256: {result.digest}")
