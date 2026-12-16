from pathlib import Path

from django.apps import AppConfig

from mcms.files.storage import LocalFileStorage


class MCMSFilesConfig(AppConfig):
    """
    Django application configuration for mcms.files.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.files"
    label = "mcms_files"
    verbose_name = "MCMS Files"

    def __init__(self, app_name, app_module):
        super().__init__(app_name, app_module)

        self._file_repository = None

        self._file_manager = None

    @property
    def file_manager(self):
        if not self._file_manager:
            from django.conf import settings

            from mcms.files.manager import FileManager

            self._file_manager = FileManager(
                repository=self.file_repository,
                storage=LocalFileStorage(
                    root=Path(
                        settings.MCMS_FILES_STORAGE_ROOT,
                    ),
                    base_url=settings.MCMS_FILES_BASE_URL,
                ),
            )
        return self._file_manager

    @property
    def file_repository(self):
        if not self._file_repository:
            from mcms.files.repository import FileRepository

            self._file_repository = FileRepository()

        return self._file_repository
