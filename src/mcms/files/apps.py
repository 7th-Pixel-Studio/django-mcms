"""The ``mcms_files`` application."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from django.apps import AppConfig
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

if TYPE_CHECKING:
    from mcms.files.manager import FileManager
    from mcms.files.repository import FileRepository


class MCMSFilesConfig(AppConfig):
    """
    Files: the library, uploads and the picker.

    Files are stored under ``MCMS_FILES_STORAGE_ROOT`` and served from
    ``MCMS_FILES_BASE_URL`` (both required once a file is stored or shown).
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.files"
    label = "mcms_files"
    verbose_name = "MCMS Files"

    _file_manager: FileManager | None = None
    _file_repository: FileRepository | None = None

    def ready(self) -> None:
        """Register the system checks."""
        from mcms.files import checks  # noqa: F401  (registers the system checks)

    @property
    def file_manager(self) -> FileManager:
        """The file manager (created on first use, from the settings)."""
        if self._file_manager is None:
            from mcms.files.manager import FileManager
            from mcms.files.storage.local import LocalFileStorage

            root = getattr(settings, "MCMS_FILES_STORAGE_ROOT", None)
            base_url = getattr(settings, "MCMS_FILES_BASE_URL", None)
            if not root or not base_url:
                raise ImproperlyConfigured(
                    "Set MCMS_FILES_STORAGE_ROOT (where uploaded files are kept) "
                    "and MCMS_FILES_BASE_URL (where they are served)."
                )
            self._file_manager = FileManager(
                repository=self.file_repository,
                storage=LocalFileStorage(root=Path(root), base_url=str(base_url)),
            )
        return self._file_manager

    @property
    def file_repository(self) -> FileRepository:
        """The file repository (created on first use)."""
        if self._file_repository is None:
            from mcms.files.repository import FileRepository

            self._file_repository = FileRepository()
        return self._file_repository
