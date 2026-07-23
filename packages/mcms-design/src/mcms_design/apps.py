from django.apps import AppConfig


class MCMSDesignConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"

    name = "mcms_design"

    verbose_name = "MCMS Design"

    def __init__(
        self,
        app_name,
        app_module,
    ):
        super().__init__(
            app_name,
            app_module,
        )

    def ready(self):
        from mcms_design.builtin import register_builtin

        register_builtin(self)