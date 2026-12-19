"""
Loading a seed bundle into a site.

Loading is idempotent: a theme, layout or page that already exists (by
identifier, on the target site) is left untouched and reported as skipped. The
whole load runs in one database transaction, so a bundle with an error leaves
nothing half-loaded.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from django.db import IntegrityError, transaction

from mcms.design.exceptions import ThemeRepositoryError
from mcms.design.models.theme import ThemeModel
from mcms.layouts.exceptions import LayoutContentMissingError
from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import PageRepositoryError
from mcms.pages.page import Page
from mcms.render.tree import RenderTree
from mcms.runtime import MCMSRuntime
from mcms.seeds.bundle import SeedBundle, SeedError
from mcms.sites.models import SiteSettings


@dataclass(slots=True)
class SeedReport:
    """What a load created and what it skipped because it already existed."""

    created: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def load_bundle(
    runtime: MCMSRuntime,
    bundle: SeedBundle,
    *,
    site_id: int,
    activate_theme: bool = False,
) -> SeedReport:
    """
    Load ``bundle`` into the site ``site_id``.

    Parameters
    ----------
    runtime:
        The MCMS runtime.
    bundle:
        The bundle to load (see :func:`mcms.seeds.bundle.get_bundle`).
    site_id:
        Id of the Django ``Site`` that receives the layouts and pages.
    activate_theme:
        Make the bundle's theme the site's theme.

    Returns
    -------
    SeedReport
        What was created and what was skipped.

    Raises
    ------
    SeedError
        If a file cannot be read, a page refers to an unknown layout, or a page
        path is already used by another page on the site. Nothing is saved.
    """
    report = SeedReport()
    with transaction.atomic():
        theme_identifier = _load_theme(runtime, bundle, report)
        if activate_theme:
            if theme_identifier is None:
                raise SeedError(
                    f"Bundle {bundle.identifier!r} has no theme to activate."
                )
            SiteSettings.objects.update_or_create(
                site_id=site_id,
                defaults={"theme": ThemeModel.objects.get(identifier=theme_identifier)},
            )
            report.created.append(f"site theme set to '{theme_identifier}'")
        _load_layouts(runtime, bundle, site_id, report)
        _load_pages(runtime, bundle, site_id, report)
    return report


def _load_theme(
    runtime: MCMSRuntime, bundle: SeedBundle, report: SeedReport
) -> str | None:
    """Store the bundle's theme unless one with its identifier exists."""
    if bundle.theme is None:
        return None
    try:
        theme = runtime.design_manager.importer.import_file(bundle.theme)
    except Exception as error:  # the importer raises several error types
        raise SeedError(f"{bundle.theme} is not a valid theme: {error}") from error
    identifier = str(theme.identifier)
    try:
        runtime.theme_repository.get(identifier=identifier)
        report.skipped.append(f"theme '{identifier}'")
    except ThemeRepositoryError:
        runtime.theme_repository.create(theme)
        report.created.append(f"theme '{identifier}'")
    return identifier


def _load_layouts(
    runtime: MCMSRuntime, bundle: SeedBundle, site_id: int, report: SeedReport
) -> None:
    """Store each of the bundle's layouts that the site does not have yet."""
    for layout in bundle.layouts:
        if runtime.get_layout(layout.identifier, site_id) is not None:
            report.skipped.append(f"layout '{layout.identifier}'")
            continue
        try:
            runtime.layout_manager.create_new(
                layout.name,
                layout.identifier,
                _read_tree(runtime, layout.file),
                site_id=site_id,
            )
        except LayoutContentMissingError as error:
            raise SeedError(f"{layout.file}: {error}") from error
        report.created.append(f"layout '{layout.identifier}'")


def _load_pages(
    runtime: MCMSRuntime, bundle: SeedBundle, site_id: int, report: SeedReport
) -> None:
    """Store (and optionally publish) each page the site does not have yet."""
    for seed_page in bundle.pages:
        if seed_page.layout is not None and (
            runtime.get_layout(seed_page.layout, site_id) is None
        ):
            raise SeedError(
                f"Page {seed_page.identifier!r} uses layout {seed_page.layout!r}, "
                "which is neither in the bundle nor on the site."
            )
        try:
            runtime.page_repository.get(
                identifier=seed_page.identifier, status=None, site_id=site_id
            )
            report.skipped.append(f"page '{seed_page.path}'")
            continue
        except PageRepositoryError:
            pass

        page = Page(
            identifier=seed_page.identifier,
            title=seed_page.title,
            slug=seed_page.slug,
            path=seed_page.path,
            render_tree=_read_tree(runtime, seed_page.file),
            status=PageStatus.DRAFT,
            metadata={},
            layout=seed_page.layout,
            site_id=site_id,
        )
        try:
            created, _model = runtime.page_repository.create(page=page)
        except IntegrityError as error:
            raise SeedError(
                f"Page {seed_page.identifier!r}: another page on the site already "
                f"uses the path {seed_page.path!r}."
            ) from error
        if seed_page.publish:
            runtime.page_repository.publish(page_id=created.id)
        state = "published" if seed_page.publish else "draft"
        report.created.append(f"page '{seed_page.path}' ({state})")


def _read_tree(runtime: MCMSRuntime, path: Path) -> RenderTree:
    """Read a render tree file, naming the file when it is invalid."""
    try:
        return runtime.serializer.from_file(path)
    except Exception as error:  # the serializer raises several error types
        raise SeedError(f"{path} is not a valid render tree: {error}") from error
