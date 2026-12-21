"""
``manage.py mcms_plugins``: manage plugins from the command line.

::

    manage.py mcms_plugins list
    manage.py mcms_plugins check PACKAGE [--path FOLDER]   # digest for the store
    manage.py mcms_plugins install PACKAGE [--activate]    # a ZIP or folder
    manage.py mcms_plugins store [--refresh]
    manage.py mcms_plugins install-store IDENTIFIER [--version X.Y.Z] [--activate]
    manage.py mcms_plugins updates                         # newer versions in the store
    manage.py mcms_plugins versions IDENTIFIER
    manage.py mcms_plugins rollback IDENTIFIER [--version X.Y.Z]
    manage.py mcms_plugins activate|deactivate|remove IDENTIFIER
    manage.py mcms_plugins allow-editor IDENTIFIER [--off]
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError, CommandParser

from mcms.plugins.exceptions import PluginError
from mcms.plugins.installer import PluginInstaller
from mcms.plugins.manager import PluginManager
from mcms.plugins.requirements import normalise


def _manager() -> PluginManager:
    """Return the plugin manager of the plugins app."""
    config: Any = apps.get_app_config("mcms_plugins")
    manager: PluginManager = config.plugin_manager
    return manager


class Command(BaseCommand):
    """List, check, install, turn on and off, and remove plugins."""

    help = "Manage MCMS plugins (see the sub-commands)."

    def add_arguments(self, parser: CommandParser) -> None:
        """Define the sub-commands."""
        commands = parser.add_subparsers(dest="command", required=True)

        commands.add_parser("list", help="List bundled and installed plugins.")

        check = commands.add_parser(
            "check", help="Check a package without installing it; print its digest."
        )
        check.add_argument("package", help="A plugin ZIP or folder.")
        check.add_argument("--path", default="", help="The plugin's folder inside it.")

        install = commands.add_parser("install", help="Install a ZIP or folder.")
        install.add_argument("package")
        install.add_argument("--activate", action="store_true")

        store = commands.add_parser("store", help="List the plugin store.")
        store.add_argument("--refresh", action="store_true")

        from_store = commands.add_parser(
            "install-store", help="Install a plugin from the store."
        )
        from_store.add_argument("identifier")
        from_store.add_argument("--version", dest="plugin_version", default=None)
        from_store.add_argument("--activate", action="store_true")

        commands.add_parser("updates", help="List newer versions in the store.")

        commands.add_parser("versions", help="List a plugin's versions.").add_argument(
            "identifier"
        )

        rollback = commands.add_parser("rollback", help="Go back to a kept version.")
        rollback.add_argument("identifier")
        rollback.add_argument("--version", dest="plugin_version", default=None)

        for name, text in (
            ("activate", "Turn a plugin on."),
            ("deactivate", "Turn a plugin off."),
            ("remove", "Remove a plugin and its files."),
        ):
            commands.add_parser(name, help=text).add_argument("identifier")

        allow = commands.add_parser(
            "allow-editor", help="Allow an unreviewed plugin's editor scripts."
        )
        allow.add_argument("identifier")
        allow.add_argument("--off", action="store_true", help="Stop allowing them.")

    def handle(self, *args: Any, **options: Any) -> None:
        """Run the sub-command; plugin errors become command errors."""
        command = str(options["command"]).replace("-", "_")
        try:
            getattr(self, f"_{command}")(options)
        except PluginError as error:
            raise CommandError(str(error)) from error

    # --- Sub-commands -------------------------------------------------------------

    def _list(self, options: dict[str, Any]) -> None:
        manager = _manager()
        for _identifier, plugin in sorted(manager.plugin_registry.items()):
            self.stdout.write(f"{plugin.identifier} {plugin.version}  bundled, on")
        if not manager.configured:
            self.stdout.write("(MCMS_PLUGINS_ROOT is not set: no installed plugins.)")
            return
        for record in manager.repository.all():
            state = "on" if record.active else "off"
            review = "reviewed" if record.reviewed else "not reviewed"
            editor = (
                ", editor scripts allowed"
                if record.editor_assets_allowed and not record.reviewed
                else ""
            )
            self.stdout.write(
                f"{record.identifier} {record.version}  {record.source.value}, "
                f"{review}, {state}{editor}"
            )

    def _check(self, options: dict[str, Any]) -> None:
        package = Path(options["package"])
        with tempfile.TemporaryDirectory(prefix="mcms-plugin-check-") as directory:
            installed = PluginInstaller(Path(directory)).install(
                package, subdirectory=options["path"]
            )
        plugin, summary = installed.plugin, installed.summary
        self.stdout.write(
            self.style.SUCCESS(f"{plugin.identifier} {plugin.version}: OK")
        )
        self.stdout.write(f"files:  {summary.files}")
        self.stdout.write(f"size:   {summary.size} bytes")
        self.stdout.write(f"sha256: {summary.digest}")

    def _install(self, options: dict[str, Any]) -> None:
        manager = _manager()
        record = manager.install(Path(options["package"]), installed_by="manage.py")
        self._installed(record.identifier, record.version, options["activate"])

    def _store(self, options: dict[str, Any]) -> None:
        index = _manager().store_index(refresh=options["refresh"])
        if not index.plugins:
            self.stdout.write("The store has no plugins yet.")
        for plugin in index.plugins:
            latest = plugin.latest
            needs = (
                ""
                if latest.compatible
                else f"  [needs MCMS {normalise(latest.requires_mcms)}]"
            )
            self.stdout.write(
                f"{plugin.identifier} {latest.version}  {plugin.name} by {plugin.author}"
                f"  ({latest.repository}@{latest.commit[:7]}){needs}"
            )

    def _install_store(self, options: dict[str, Any]) -> None:
        record = _manager().install_from_store(
            options["identifier"],
            version=options["plugin_version"],
            installed_by="manage.py",
        )
        self._installed(record.identifier, record.version, options["activate"])

    def _updates(self, options: dict[str, Any]) -> None:
        manager = _manager()
        updates = manager.available_updates(manager.store_index(refresh=True))
        if not updates:
            self.stdout.write("Every installed plugin is up to date with the store.")
        for identifier, version in sorted(updates.items()):
            current = manager.repository.get(identifier).version
            self.stdout.write(f"{identifier} {current} -> {version}")

    def _versions(self, options: dict[str, Any]) -> None:
        manager = _manager()
        current = manager.repository.get(options["identifier"]).version
        for entry in manager.versions(options["identifier"]):
            marks = ["current"] if entry.version == current else []
            marks.append("reviewed" if entry.reviewed else entry.source.value)
            if not entry.files_kept:
                marks.append("files removed")
            when = (
                entry.installed_at.strftime("%Y-%m-%d %H:%M")
                if entry.installed_at
                else ""
            )
            self.stdout.write(f"{entry.version}  {when}  {', '.join(marks)}")

    def _rollback(self, options: dict[str, Any]) -> None:
        record = _manager().rollback(options["identifier"], options["plugin_version"])
        self.stdout.write(
            self.style.SUCCESS(
                f"{record.identifier} is back at version {record.version}."
            )
        )

    def _activate(self, options: dict[str, Any]) -> None:
        _manager().activate(options["identifier"])
        self.stdout.write(self.style.SUCCESS(f"{options['identifier']} is on."))

    def _deactivate(self, options: dict[str, Any]) -> None:
        _manager().deactivate(options["identifier"])
        self.stdout.write(self.style.SUCCESS(f"{options['identifier']} is off."))

    def _remove(self, options: dict[str, Any]) -> None:
        _manager().uninstall(options["identifier"])
        self.stdout.write(self.style.SUCCESS(f"{options['identifier']} is removed."))

    def _allow_editor(self, options: dict[str, Any]) -> None:
        allowed = not options["off"]
        _manager().set_editor_assets_allowed(options["identifier"], allowed)
        state = "allowed" if allowed else "no longer allowed"
        self.stdout.write(f"Editor scripts of {options['identifier']} are {state}.")

    def _installed(self, identifier: str, version: str, activate: bool) -> None:
        """Report an installation or update, turning the plugin on if asked."""
        self.stdout.write(self.style.SUCCESS(f"{identifier} {version} is installed."))
        if activate:
            _manager().activate(identifier)
            self.stdout.write(self.style.SUCCESS(f"{identifier} is on."))
