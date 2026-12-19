"""Database access for installed plugins."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from django.db import transaction
from django.utils import timezone

from mcms.plugins.exceptions import PluginAlreadyInstalledError, PluginNotFoundError
from mcms.plugins.models.plugin import PluginModel, PluginVersionModel
from mcms.plugins.plugin import MCMSPlugin, PluginSource


@dataclass(frozen=True, slots=True)
class PluginRecord:
    """What the database knows about an installed plugin."""

    identifier: str
    version: str
    name: str
    active: bool
    source: PluginSource
    reviewed: bool
    editor_assets_allowed: bool
    checksum: str
    installed_at: datetime | None
    installed_by: str

    @property
    def editor_assets_enabled(self) -> bool:
        """Whether its editor scripts and styles may load (reviewed, or allowed)."""
        return self.reviewed or self.editor_assets_allowed


@dataclass(frozen=True, slots=True)
class VersionRecord:
    """One version in a plugin's history."""

    version: str
    source: PluginSource
    reviewed: bool
    checksum: str
    installed_at: datetime | None
    installed_by: str
    files_kept: bool


def _version(model: PluginVersionModel) -> VersionRecord:
    """Return the record of a version row."""
    return VersionRecord(
        version=model.version,
        source=PluginSource(model.source),
        reviewed=model.reviewed,
        checksum=model.checksum,
        installed_at=model.installed_at,
        installed_by=model.installed_by,
        files_kept=model.files_kept,
    )


def _record(model: PluginModel) -> PluginRecord:
    """Return the record of a database row."""
    return PluginRecord(
        identifier=model.identifier,
        version=model.version,
        name=model.name,
        active=model.active,
        source=PluginSource(model.source),
        reviewed=model.reviewed,
        editor_assets_allowed=model.editor_assets_allowed,
        checksum=model.checksum,
        installed_at=model.installed_at,
        installed_by=model.installed_by,
    )


class PluginRepository:
    """Read and change the records of installed plugins."""

    def all(self) -> list[PluginRecord]:
        """Return every installed plugin, by identifier."""
        return [_record(model) for model in PluginModel.objects.order_by("identifier")]

    def active(self) -> list[PluginRecord]:
        """Return the active plugins, by identifier."""
        return [
            _record(model)
            for model in PluginModel.objects.filter(active=True).order_by("identifier")
        ]

    def get(self, identifier: str) -> PluginRecord:
        """
        Return one plugin's record.

        Raises
        ------
        PluginNotFoundError
            If no plugin with the identifier is installed.
        """
        try:
            return _record(PluginModel.objects.get(identifier=identifier))
        except PluginModel.DoesNotExist as error:
            raise PluginNotFoundError(
                f"Plugin '{identifier}' is not installed."
            ) from error

    def exists(self, identifier: str) -> bool:
        """Whether a plugin with the identifier is installed."""
        return PluginModel.objects.filter(identifier=identifier).exists()

    @transaction.atomic
    def create(
        self,
        plugin: MCMSPlugin,
        *,
        source: PluginSource,
        reviewed: bool,
        checksum: str,
        installed_by: str = "",
    ) -> PluginRecord:
        """
        Record a newly installed plugin (inactive).

        Raises
        ------
        PluginAlreadyInstalledError
            If a plugin with the identifier is already recorded.
        """
        if (
            PluginModel.objects.select_for_update()
            .filter(identifier=plugin.identifier)
            .exists()
        ):
            raise PluginAlreadyInstalledError(
                f"Plugin '{plugin.identifier}' is already installed."
            )
        model = PluginModel.objects.create(
            identifier=plugin.identifier,
            name=plugin.name,
            version=plugin.version,
            author=plugin.author,
            description=plugin.description,
            source=source.value,
            reviewed=reviewed,
            checksum=checksum,
            installed_by=installed_by,
        )
        PluginVersionModel.objects.create(
            plugin=model,
            version=plugin.version,
            source=source.value,
            reviewed=reviewed,
            checksum=checksum,
            installed_at=model.installed_at,
            installed_by=installed_by,
        )
        return _record(model)

    @transaction.atomic
    def add_version(
        self,
        plugin: MCMSPlugin,
        *,
        source: PluginSource,
        reviewed: bool,
        checksum: str,
        installed_by: str = "",
    ) -> PluginRecord:
        """
        Record a newly installed version and make it the current one.

        Whether the plugin is on, and "allow editor scripts", are kept.

        Raises
        ------
        PluginNotFoundError
            If the plugin is not installed.
        PluginAlreadyInstalledError
            If this version is already in its history.
        """
        model = self._model(plugin.identifier, lock=True)
        version = model.versions.filter(version=plugin.version).first()
        if version is not None and version.files_kept:
            raise PluginAlreadyInstalledError(
                f"{plugin.identifier} {plugin.version} is already installed."
            )
        if version is None:
            version = PluginVersionModel(plugin=model, version=plugin.version)
        # A version whose files were removed earlier is installed again.
        version.source = source.value
        version.reviewed = reviewed
        version.checksum = checksum
        version.installed_by = installed_by
        version.installed_at = timezone.now()
        version.files_kept = True
        version.save()
        self._make_current(model, plugin, version)
        return _record(model)

    @transaction.atomic
    def switch(self, plugin: MCMSPlugin) -> PluginRecord:
        """
        Make an installed version (from the history) the current one.

        Raises
        ------
        PluginNotFoundError
            If the plugin or that version is not in the history.
        """
        model = self._model(plugin.identifier, lock=True)
        try:
            version = model.versions.get(version=plugin.version)
        except PluginVersionModel.DoesNotExist as error:
            raise PluginNotFoundError(
                f"{plugin.identifier} {plugin.version} is not in its history."
            ) from error
        self._make_current(model, plugin, version)
        return _record(model)

    def versions(self, identifier: str) -> list[VersionRecord]:
        """Return a plugin's versions, newest first."""
        model = self._model(identifier)
        return [_version(row) for row in model.versions.order_by("-installed_at")]

    def mark_removed(self, identifier: str, versions: list[str]) -> None:
        """Record that these versions' files were removed."""
        PluginVersionModel.objects.filter(
            plugin__identifier=identifier, version__in=versions
        ).update(files_kept=False)

    @staticmethod
    def _make_current(
        model: PluginModel, plugin: MCMSPlugin, version: PluginVersionModel
    ) -> None:
        """Copy a version's details onto the plugin's record."""
        model.version = plugin.version
        model.name = plugin.name
        model.author = plugin.author
        model.description = plugin.description
        model.source = version.source
        model.reviewed = version.reviewed
        model.checksum = version.checksum
        model.installed_at = version.installed_at
        model.installed_by = version.installed_by
        model.save()

    @staticmethod
    def _model(identifier: str, *, lock: bool = False) -> PluginModel:
        """Return a plugin's row; raise PluginNotFoundError if there is none."""
        rows = PluginModel.objects.select_for_update() if lock else PluginModel.objects
        try:
            return rows.get(identifier=identifier)
        except PluginModel.DoesNotExist as error:
            raise PluginNotFoundError(
                f"Plugin '{identifier}' is not installed."
            ) from error

    def set_active(self, identifier: str, active: bool) -> None:
        """Turn a plugin on or off."""
        self._update(identifier, active=active)

    def set_editor_assets_allowed(self, identifier: str, allowed: bool) -> None:
        """Allow (or stop) an unreviewed plugin's editor scripts and styles."""
        self._update(identifier, editor_assets_allowed=allowed)

    def delete(self, identifier: str) -> None:
        """Delete a plugin's record (its files are removed by the installer)."""
        PluginModel.objects.filter(identifier=identifier).delete()

    def _update(self, identifier: str, **values: object) -> None:
        """Update one record; raise PluginNotFoundError if there is none."""
        if not PluginModel.objects.filter(identifier=identifier).update(**values):
            raise PluginNotFoundError(f"Plugin '{identifier}' is not installed.")
