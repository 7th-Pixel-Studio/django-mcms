from django.apps import AppConfig


class MCMSConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_demo"
    # Temporary (M0): the framework still looks this app up by the label "mcms"
    # (apps.get_app_config("mcms")). M1 moves the runtime into the mcms package
    # and this label goes back to "mcms_demo".
    label = "mcms"

    _runtime = None

    @property
    def runtime(self):
        if self._runtime is None:
            from .application import create_runtime
            from .builtin import register_models

            self._runtime = create_runtime()
            register_models(self._runtime)

        return self._runtime
