

from django.apps import AppConfig

class MCMSConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms"

    _runtime = None

    @property
    def runtime(self):
        if self._runtime is None:
            from .application import create_runtime
            from .builtin import register_models

            self._runtime = create_runtime()
            register_models(self._runtime)

        return self._runtime