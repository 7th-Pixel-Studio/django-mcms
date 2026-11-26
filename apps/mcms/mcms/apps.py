from django.apps import AppConfig

from mcms.runtime import MCMSRuntime


class MCMSConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms"

    _runtime: MCMSRuntime | None = None

    @property
    def runtime(self):
        if self._runtime is None:
            from .application import create_runtime
            from .builtin import register_models

            self._runtime = create_runtime()
            register_models(self._runtime)

        return self._runtime
