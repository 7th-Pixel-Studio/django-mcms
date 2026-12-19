"""
``manage.py mcms_seed``: list and load seed bundles.

Examples::

    python manage.py mcms_seed list
    python manage.py mcms_seed load blog
    python manage.py mcms_seed load blog --site blog.example.com --activate-theme
"""

from __future__ import annotations

from typing import Any

from django.contrib.sites.models import Site
from django.core.management.base import BaseCommand, CommandError, CommandParser

from mcms.runtime import get_runtime
from mcms.seeds.bundle import SeedError, discover_bundles, get_bundle
from mcms.seeds.loader import load_bundle
from mcms.sites.exceptions import SiteError
from mcms.sites.services import default_site_id


class Command(BaseCommand):
    """List the available seed bundles, or load one into a site."""

    help = "List or load MCMS seed bundles (starter themes, layouts and pages)."

    def add_arguments(self, parser: CommandParser) -> None:
        """Define the ``list`` and ``load`` sub-commands."""
        actions = parser.add_subparsers(dest="action", required=True)
        actions.add_parser("list", help="Show the bundles that can be loaded.")
        load = actions.add_parser("load", help="Load a bundle into a site.")
        load.add_argument("bundle", help="Identifier of the bundle to load.")
        load.add_argument(
            "--site",
            help="Site id or domain to load into. Default: SITE_ID.",
        )
        load.add_argument(
            "--activate-theme",
            action="store_true",
            help="Make the bundle's theme the site's theme.",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        """Run the chosen sub-command, reporting problems as command errors."""
        try:
            if options["action"] == "list":
                self._list()
            else:
                self._load(
                    options["bundle"], options["site"], options["activate_theme"]
                )
        except (SeedError, SiteError) as error:
            raise CommandError(str(error)) from error

    def _list(self) -> None:
        bundles = discover_bundles()
        if not bundles:
            self.stdout.write("No seed bundles found. Add folders to MCMS_SEED_DIRS.")
            return
        for bundle in bundles.values():
            self.stdout.write(f"{bundle.identifier:<16} {bundle.name}")
            if bundle.description:
                self.stdout.write(f"{'':<16} {bundle.description}")

    def _load(self, identifier: str, site: str | None, activate_theme: bool) -> None:
        site_id = _site_id(site)
        report = load_bundle(
            get_runtime(),
            get_bundle(identifier),
            site_id=site_id,
            activate_theme=activate_theme,
        )
        for item in report.created:
            self.stdout.write(self.style.SUCCESS(f"created {item}"))
        for item in report.skipped:
            self.stdout.write(f"skipped {item} (already exists)")
        self.stdout.write(
            self.style.SUCCESS(f"Loaded '{identifier}' into site {site_id}.")
        )


def _site_id(site: str | None) -> int:
    """Return the id of the site given by id or domain, or the default site."""
    if site is None:
        return default_site_id()
    query = (
        Site.objects.filter(id=int(site))
        if site.isdigit()
        else Site.objects.filter(domain=site)
    )
    found = query.first()
    if found is None:
        raise CommandError(f"No site with id or domain {site!r}.")
    return int(found.id)
