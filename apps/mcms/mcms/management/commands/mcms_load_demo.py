from django.apps import apps
from django.core.management.base import BaseCommand

from mcms.demo.loader import load_demo_data


class Command(BaseCommand):
    help = "Load the default MCMS demo theme, layout and page."

    def handle(self, *args, **options) -> None:
        """
        Execute the MCMS demo data loader.
        """

        self.stdout.write("Loading MCMS demo data...")

        # Retrieve the central MCMS application configuration.
        mcms_config = apps.get_app_config("mcms")

        # Access the application runtime.
        runtime = mcms_config.runtime

        # Load the demo definitions.
        load_demo_data(runtime)
        load_demo_data(runtime, "minimal")

        self.stdout.write(
            self.style.SUCCESS("MCMS demo data loaded successfully.")
        )