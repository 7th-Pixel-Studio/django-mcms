"""
``manage.py mcms_images``: image sizes and smaller copies.

* ``mcms_images rebuild``: read every library image's size and make its
  smaller copies again (after installing Pillow, or changing
  ``MCMS_IMAGE_WIDTHS`` or ``MCMS_IMAGE_QUALITY``).
* ``mcms_images rebuild --missing``: only images without a known size.
* ``mcms_images status``: how many images have a size and copies.
"""

from __future__ import annotations

from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser


class Command(BaseCommand):
    """Rebuild image sizes and copies, or show their status."""

    help = "Image sizes and smaller copies (srcset) of the file library."

    def add_arguments(self, parser: CommandParser) -> None:
        """``rebuild [--missing]`` or ``status``."""
        actions = parser.add_subparsers(dest="action", required=True)
        rebuild = actions.add_parser(
            "rebuild", help="Read each image's size and make its copies again."
        )
        rebuild.add_argument(
            "--missing",
            action="store_true",
            help="Only images whose size is not known yet.",
        )
        actions.add_parser("status", help="Count images with sizes and copies.")

    def handle(self, *args: Any, **options: Any) -> None:
        """Run the chosen action."""
        from django.apps import apps

        from mcms.files.enums import FileCategory
        from mcms.files.images import READABLE_TYPES, pillow_available, renditions_of
        from mcms.files.models.file import FileModel
        from mcms.files.repository import file_model_to_domain

        images = FileModel.objects.filter(category=FileCategory.IMAGE.value).order_by(
            "created_at"
        )
        if options["action"] == "status":
            files = [file_model_to_domain(model) for model in images]
            sized = sum(1 for file in files if file.width)
            copied = sum(1 for file in files if renditions_of(file))
            self.stdout.write(
                f"{len(files)} image(s): {sized} with a known size, "
                f"{copied} with smaller copies."
            )
            if not pillow_available():
                self.stdout.write(
                    'Pillow is not installed: pip install "django-mcms[images]".'
                )
            return

        if not pillow_available():
            raise CommandError(
                'Pillow is not installed: pip install "django-mcms[images]", '
                "then run this again."
            )
        if options["missing"]:
            images = images.filter(width__isnull=True)
        config: Any = apps.get_app_config("mcms_files")
        manager = config.file_manager
        done = sized = 0
        for model in images.iterator():
            file = manager.rebuild_image(file_model_to_domain(model))
            done += 1
            if file.width:
                sized += 1
            elif file.mime_type in READABLE_TYPES:
                self.stderr.write(f"Could not read {file.name} ({file.id}).")
        self.stdout.write(
            self.style.SUCCESS(f"Rebuilt {done} image(s); {sized} could be read.")
        )
