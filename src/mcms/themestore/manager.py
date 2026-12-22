"""
Installing store themes, and loading their starters into sites.

Every installed version is its own theme. The first version of a store theme
gets the store's identifier (``business``); later versions, or a store theme
whose identifier a local theme already uses, get the version in theirs
(``business-1-1-0``, named "Business 1.1.0"). Nothing installed is ever
replaced, so a site keeps the version it uses, with any changes made to it,
until someone chooses another.

A theme may need plugins (:func:`plugin_needs`): bundled ones are always
there; plugins from the plugin store are installed and turned on with the
theme when the caller agrees (``with_plugins=True``, a superuser's
confirmation in the admin). Otherwise :class:`PluginsNeededError` lists
them, and nothing is installed.

A starter (the package's layouts, shared sections and pages) loads into any
site and never overwrites anything: those whose identifiers or paths are
taken get new ones (``about-2``, ``/about-2/``, ``newsletter-2``), and the
pages and layouts placing a renamed section are changed to match.
:func:`plan_starter` says what a load would do; :func:`load_starter` does
it, in one transaction.
"""

from __future__ import annotations

import copy
import enum
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from django.db import transaction

from mcms.design.models.theme import ThemeModel
from mcms.design.transfer import ThemeImportError, import_theme
from mcms.layouts.models.layout import LayoutModel
from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.plugins.exceptions import PluginError
from mcms.plugins.requirements import normalise, running_version, satisfies
from mcms.plugins.store import StoreIndex as PluginStoreIndex
from mcms.plugins.store import version_key as plugin_version_key
from mcms.runtime import MCMSRuntime, get_runtime
from mcms.sections.models.section import SharedSectionModel
from mcms.sections.repository import SectionRepository
from mcms.sites.models import SiteSettings
from mcms.themestore import settings as store_settings
from mcms.themestore.exceptions import (
    PluginsNeededError,
    StarterError,
    ThemePackageError,
    ThemeStoreError,
)
from mcms.themestore.models import StoreThemeModel
from mcms.themestore.package import (
    SECTION_FIELD,
    SHARED_SECTION,
    PackageLayout,
    PackagePage,
    PackagePlugin,
    PackageSection,
    ThemePackage,
    check_package,
    plugins_from_data,
    read_folder,
    read_zip,
    sections_from_data,
    starter_from_data,
)
from mcms.themestore.store import (
    StoreIndex,
    StoreRelease,
    ThemeStoreClient,
    version_key,
)

#: Cache key of the store index.
STORE_CACHE_KEY = "mcms:themestore:index"


# --- The store ----------------------------------------------------------------------------


def store_client() -> ThemeStoreClient:
    """
    A client for the theme store.

    Raises
    ------
    ThemeStoreError
        If the store is turned off (``MCMS_THEME_STORE_URL = None``).
    """
    url = store_settings.store_url()
    if url is None:
        raise ThemeStoreError(
            "The theme store is turned off (MCMS_THEME_STORE_URL is None)."
        )
    return ThemeStoreClient(url, timeout=store_settings.store_timeout())


def store_index(
    *, refresh: bool = False, client: ThemeStoreClient | None = None
) -> StoreIndex:
    """The store's index, kept in Django's cache for ``MCMS_THEME_STORE_CACHE`` seconds."""
    from django.core.cache import cache

    if not refresh:
        cached = cache.get(STORE_CACHE_KEY)
        if isinstance(cached, StoreIndex):
            return cached
    index = (client or store_client()).index()
    cache.set(STORE_CACHE_KEY, index, store_settings.store_cache_seconds())
    return index


def installed_versions() -> dict[str, list[StoreThemeModel]]:
    """Installed versions by store identifier, newest first."""
    found: dict[str, list[StoreThemeModel]] = {}
    for record in StoreThemeModel.objects.select_related("theme"):
        found.setdefault(record.store_identifier, []).append(record)
    for records in found.values():
        records.sort(key=lambda item: version_key(item.version), reverse=True)
    return found


def available_updates(index: StoreIndex) -> dict[str, str]:
    """Store identifier → a newer compatible version than any installed one."""
    updates: dict[str, str] = {}
    for identifier, records in installed_versions().items():
        listed = index.get(identifier)
        if listed is None:
            continue
        latest = listed.latest
        newest = records[0].version
        if latest.compatible and version_key(latest.version) > version_key(newest):
            updates[identifier] = latest.version
    return updates


# --- Plugins ------------------------------------------------------------------------------


class PluginStatus(enum.StrEnum):
    """What a needed plugin requires before the theme can be used."""

    #: Installed, on, and a version that fits.
    READY = "ready"
    #: Installed in a version that fits, but off: it will be turned on.
    TURN_ON = "turn_on"
    #: Not installed: the plugin store has a release that fits.
    INSTALL = "install"
    #: Installed in a version that does not fit: the store has one that does.
    UPDATE = "update"
    #: Cannot be provided (not in the store, no fitting release, store or
    #: plugin folder not available); ``reason`` says why.
    MISSING = "missing"


#: Statuses :func:`provide_plugins` can resolve.
PROVIDABLE = frozenset(
    {PluginStatus.TURN_ON, PluginStatus.INSTALL, PluginStatus.UPDATE}
)


@dataclass(frozen=True, slots=True)
class PluginNeed:
    """One plugin a theme needs, and what it takes to provide it."""

    identifier: str
    name: str
    requires: str
    status: PluginStatus
    #: The installed version (empty if none).
    installed: str = ""
    #: The plugin store version that would be installed (INSTALL, UPDATE).
    version: str = ""
    bundled: bool = False
    reason: str = ""

    def describe(self) -> str:
        """One line for people: what will happen, or what is wrong."""
        wanted = f" ({normalise(self.requires)})" if self.requires else ""
        match self.status:
            case PluginStatus.READY:
                source = (
                    "ships with MCMS" if self.bundled else f"{self.installed} is on"
                )
                return f"{self.name}{wanted}: ready ({source})"
            case PluginStatus.TURN_ON:
                return f"{self.name}{wanted}: {self.installed} is installed; it will be turned on"
            case PluginStatus.INSTALL:
                return f"{self.name}{wanted}: {self.version} will be installed from the plugin store and turned on"
            case PluginStatus.UPDATE:
                return (
                    f"{self.name}{wanted}: {self.installed} is installed; {self.version} will "
                    "be installed from the plugin store and turned on"
                )
            case _:
                return f"{self.name}{wanted}: cannot be provided. {self.reason}"


def _fits(requires: str, version: str) -> bool:
    try:
        return satisfies(requires, plugin_version_key(version))
    except ValueError:
        return False


def plugin_needs(
    plugins: Iterable[PackagePlugin],
    *,
    index: PluginStoreIndex | None = None,
    runtime: MCMSRuntime | None = None,
) -> list[PluginNeed]:
    """
    What each plugin a theme needs requires on this installation.

    The plugin store is asked only when a plugin is missing or too old
    (``index`` avoids asking again). Nothing is changed.
    """
    manager = (runtime or get_runtime()).plugin_manager
    bundled = dict(manager.plugin_registry.items())
    needs: list[PluginNeed] = []
    store: PluginStoreIndex | None = index
    store_problem = ""
    for plugin in plugins:
        if plugin.identifier in bundled:
            found = bundled[plugin.identifier]
            ready = _fits(plugin.requires, found.version)
            needs.append(
                PluginNeed(
                    plugin.identifier,
                    found.name,
                    plugin.requires,
                    PluginStatus.READY if ready else PluginStatus.MISSING,
                    installed=found.version,
                    bundled=True,
                    reason="" if ready else f"MCMS ships version {found.version}.",
                )
            )
            continue
        record = (
            manager.repository.get(plugin.identifier)
            if manager.repository.exists(plugin.identifier)
            else None
        )
        if record is not None and _fits(plugin.requires, record.version):
            status = PluginStatus.READY if record.active else PluginStatus.TURN_ON
            needs.append(
                PluginNeed(
                    plugin.identifier,
                    record.name,
                    plugin.requires,
                    status,
                    installed=record.version,
                )
            )
            continue
        name = record.name if record is not None else plugin.identifier
        installed = record.version if record is not None else ""
        if not manager.configured:
            needs.append(
                PluginNeed(
                    plugin.identifier,
                    name,
                    plugin.requires,
                    PluginStatus.MISSING,
                    installed=installed,
                    reason="Plugins cannot be installed here: set MCMS_PLUGINS_ROOT.",
                )
            )
            continue
        if store is None and not store_problem:
            try:
                store = manager.store_index()
            except PluginError as error:
                store_problem = f"The plugin store cannot be read: {error}"
        listed = store.get(plugin.identifier) if store is not None else None
        release = None
        if listed is not None:
            fitting = [
                item
                for item in listed.releases
                if item.compatible and _fits(plugin.requires, item.version)
            ]
            if fitting:
                release = max(
                    fitting, key=lambda item: plugin_version_key(item.version)
                )
        if release is None:
            if store is None:
                reason = store_problem
            elif listed is None:
                reason = "The plugin store does not list it."
            else:
                reason = (
                    "The plugin store has no release of it for this MCMS that fits."
                )
            needs.append(
                PluginNeed(
                    plugin.identifier,
                    listed.name if listed is not None else name,
                    plugin.requires,
                    PluginStatus.MISSING,
                    installed=installed,
                    reason=reason,
                )
            )
            continue
        needs.append(
            PluginNeed(
                plugin.identifier,
                listed.name if listed is not None else name,
                plugin.requires,
                PluginStatus.UPDATE if record is not None else PluginStatus.INSTALL,
                installed=installed,
                version=release.version,
            )
        )
    return needs


def provide_plugins(
    needs: Iterable[PluginNeed],
    *,
    installed_by: str = "",
    runtime: MCMSRuntime | None = None,
) -> list[str]:
    """
    Install, update and turn on the plugins ``needs`` asks for; return what was done.

    Raises
    ------
    ThemeStoreError
        If a plugin cannot be provided; plugins provided before it stay.
    """
    manager = (runtime or get_runtime()).plugin_manager
    done: list[str] = []
    for need in needs:
        if need.status == PluginStatus.MISSING:
            raise ThemeStoreError(f"Plugin {need.describe()}")
        if need.status not in PROVIDABLE:
            continue
        try:
            if need.status in (PluginStatus.INSTALL, PluginStatus.UPDATE):
                manager.install_from_store(
                    need.identifier, version=need.version, installed_by=installed_by
                )
                done.append(f"plugin {need.name} {need.version} installed")
            manager.activate(need.identifier)
        except PluginError as error:
            raise ThemeStoreError(f"Plugin {need.name}: {error}") from error
        done.append(f"plugin {need.name} turned on")
    return done


def _require_plugins(
    package: ThemePackage,
    *,
    with_plugins: bool,
    installed_by: str,
    runtime: MCMSRuntime,
) -> list[PluginNeed]:
    """Check (and with ``with_plugins``, provide) the plugins ``package`` needs."""
    needs = plugin_needs(package.plugins, runtime=runtime)
    missing = [need for need in needs if need.status == PluginStatus.MISSING]
    if missing:
        raise ThemeStoreError(
            f"{package.name} {package.version} needs plugins that cannot be provided: "
            + "; ".join(need.describe() for need in missing)
        )
    pending = [need for need in needs if need.status in PROVIDABLE]
    if pending and not with_plugins:
        raise PluginsNeededError(
            f"{package.name} {package.version} needs plugins: "
            + "; ".join(need.describe() for need in pending)
            + ". Install with the plugins, or provide them first.",
            list(needs),
        )
    if pending:
        provide_plugins(pending, installed_by=installed_by, runtime=runtime)
    return needs


# --- Installing ---------------------------------------------------------------------------


def _new_theme_identifier(package: ThemePackage) -> tuple[str, str]:
    """The identifier and name the new version is installed under."""
    if not ThemeModel.objects.filter(identifier=package.identifier).exists():
        return package.identifier, package.name
    identifier = f"{package.identifier}-{package.version.replace('.', '-')}"
    if ThemeModel.objects.filter(identifier=identifier).exists():
        raise ThemeStoreError(
            f"A theme with the identifier {identifier!r} exists already; rename or "
            "delete it to install this version."
        )
    return identifier, f"{package.name} {package.version}"


def install_package(
    package: ThemePackage,
    *,
    release: StoreRelease | None = None,
    installed_by: str = "",
    with_plugins: bool = False,
    runtime: MCMSRuntime | None = None,
) -> StoreThemeModel:
    """
    Install a checked package as a new theme, beside any other version.

    With ``with_plugins``, the plugins it needs from the plugin store are
    installed (or updated) and turned on first.

    Raises
    ------
    PluginsNeededError
        If it needs plugins that are not ready and ``with_plugins`` is false;
        nothing is installed.
    ThemeStoreError
        If this version is installed already, needs another MCMS, needs a
        plugin that cannot be provided, or its theme cannot be stored.
    """
    if StoreThemeModel.objects.filter(
        store_identifier=package.identifier, version=package.version
    ).exists():
        raise ThemeStoreError(f"{package.name} {package.version} is installed already.")
    if not satisfies(package.requires_mcms):
        raise ThemeStoreError(
            f"{package.name} {package.version} needs MCMS "
            f"{normalise(package.requires_mcms)}; this site runs MCMS {running_version()}."
        )
    runtime = runtime or get_runtime()
    identifier, name = _new_theme_identifier(package)
    _require_plugins(
        package, with_plugins=with_plugins, installed_by=installed_by, runtime=runtime
    )
    data = copy.deepcopy(package.theme)
    metadata = dict(data.get("metadata", {}))
    metadata.update(identifier=identifier, name=name, version=package.version)
    if package.author and not metadata.get("author"):
        metadata["author"] = package.author
    data["metadata"] = metadata
    with transaction.atomic():
        try:
            import_theme(data, runtime.theme_repository)
        except ThemeImportError as error:
            raise ThemeStoreError(f"The theme could not be stored: {error}") from error
        model = ThemeModel.objects.get(identifier=identifier)
        return StoreThemeModel.objects.create(
            theme=model,
            store_identifier=package.identifier,
            version=package.version,
            repository=release.repository if release else "",
            commit=release.commit if release else "",
            sha256=package.digest,
            package=package.to_data(),
            installed_by=installed_by,
        )


def install_from_store(
    identifier: str,
    *,
    version: str | None = None,
    installed_by: str = "",
    with_plugins: bool = False,
    client: ThemeStoreClient | None = None,
) -> StoreThemeModel:
    """
    Download, check and install a store release (default: the latest).

    ``with_plugins``: as for :func:`install_package`.

    Raises
    ------
    PluginsNeededError
        If it needs plugins and ``with_plugins`` is false.
    ThemeStoreError
        If the theme or version is not listed, needs another MCMS, or what was
        downloaded is not exactly what was reviewed.
    """
    client = client or store_client()
    index = store_index(refresh=True, client=client)
    listed = index.get(identifier)
    if listed is None:
        raise ThemeStoreError(f"The store has no theme {identifier!r}.")
    release = listed.release(version) if version else listed.latest
    if release is None:
        raise ThemeStoreError(f"The store has no version {version} of {listed.name}.")
    if not release.compatible:
        raise ThemeStoreError(
            f"{listed.name} {release.version} needs MCMS {normalise(release.requires_mcms)}; "
            f"this site runs MCMS {running_version()}. Update MCMS first."
        )
    package = check_package(read_zip(client.download(release), release.path))
    if package.identifier != identifier or package.version != release.version:
        raise ThemeStoreError(
            f"The download is {package.identifier} {package.version}, not the reviewed "
            f"{identifier} {release.version}; nothing was installed."
        )
    if package.digest != release.sha256:
        raise ThemeStoreError(
            f"The downloaded files of {listed.name} {release.version} are not the ones "
            "that were reviewed (their checksum differs); nothing was installed."
        )
    return install_package(
        package, release=release, installed_by=installed_by, with_plugins=with_plugins
    )


def read_package(source: Path, subdirectory: str = "") -> ThemePackage:
    """
    Read and check a package from a folder or a ZIP file.

    Raises
    ------
    ThemePackageError
        If it is not a valid package.
    """
    source = Path(source)
    if source.is_dir():
        return check_package(read_folder(source, subdirectory))
    if source.is_file():
        return check_package(read_zip(source.read_bytes(), subdirectory))
    raise ThemePackageError(f"{source} is neither a folder nor a ZIP file.")


# --- Starters -----------------------------------------------------------------------------


@dataclass(slots=True)
class PlannedLayout:
    """A starter layout and the identifier it will have on the site."""

    layout: PackageLayout
    identifier: str

    @property
    def renamed(self) -> bool:
        """Whether its identifier was taken on the site."""
        return self.identifier != self.layout.identifier


@dataclass(slots=True)
class PlannedPage:
    """A starter page and its identifier, path and slug on the site."""

    page: PackagePage
    identifier: str
    path: str
    slug: str
    layout: str | None

    @property
    def renamed(self) -> bool:
        """Whether its path or identifier was taken on the site."""
        return self.path != self.page.path or self.identifier != self.page.identifier


@dataclass(slots=True)
class PlannedSection:
    """A starter shared section and the identifier it will have on the site."""

    section: PackageSection
    identifier: str

    @property
    def renamed(self) -> bool:
        """Whether its identifier was taken on the site."""
        return self.identifier != self.section.identifier


@dataclass(slots=True)
class StarterPlan:
    """What loading a starter into a site will add."""

    install: StoreThemeModel
    site_id: int
    layouts: list[PlannedLayout] = field(default_factory=list)
    sections: list[PlannedSection] = field(default_factory=list)
    pages: list[PlannedPage] = field(default_factory=list)
    #: The plugins the theme needs; those not ready are reported, not provided.
    plugins: list[PluginNeed] = field(default_factory=list)

    @property
    def section_names(self) -> dict[str, str]:
        """Package section identifier → its identifier on the site."""
        return {item.section.identifier: item.identifier for item in self.sections}

    def missing_plugins(self) -> list[PluginNeed]:
        """Needed plugins that are not ready (their parts of the pages do nothing)."""
        return [need for need in self.plugins if need.status != PluginStatus.READY]

    def summary(self) -> list[str]:
        """One line per layout, shared section and page."""
        lines = []
        for item in self.layouts:
            note = (
                f" (as '{item.identifier}': '{item.layout.identifier}' is taken)"
                if item.renamed
                else ""
            )
            lines.append(f"layout '{item.layout.name}'{note}")
        for section in self.sections:
            note = (
                f" (as '{section.identifier}': '{section.section.identifier}' is taken)"
                if section.renamed
                else ""
            )
            lines.append(f"shared section '{section.section.name}'{note}")
        for page in self.pages:
            note = (
                f" (at {page.path}: {page.page.path} is taken)" if page.renamed else ""
            )
            lines.append(f"page '{page.page.title}' {page.page.path}{note}")
        return lines


def _free(name: str, taken: set[str]) -> str:
    """``name``, or ``name-2``, ``name-3``… whichever is free."""
    if name not in taken:
        return name
    number = 2
    while f"{name}-{number}" in taken:
        number += 1
    return f"{name}-{number}"


def _free_path(path: str, slug: str, taken: set[str]) -> str:
    """A free path: ``/about/`` → ``/about-2/``; ``/`` → ``/home/`` or ``/home-2/``."""
    if path not in taken:
        return path
    parts = [part for part in path.strip("/").split("/") if part] or [slug]
    base = "/".join(parts[:-1])
    prefix = f"/{base}/" if base else "/"
    candidates = {item for item in taken if item.startswith(prefix)}
    name = parts[-1]
    if f"{prefix}{name}/" not in candidates:
        return f"{prefix}{name}/"
    number = 2
    while f"{prefix}{name}-{number}/" in candidates:
        number += 1
    return f"{prefix}{name}-{number}/"


def plan_starter(
    install: StoreThemeModel, site_id: int, *, check_plugins: bool = True
) -> StarterPlan:
    """
    What loading ``install``'s starter into the site ``site_id`` would add.

    With ``check_plugins``, the plan also says which plugins the theme needs
    are not ready (the plugin store is not asked: missing ones are only
    reported).
    """
    layouts, pages, _credits = starter_from_data(install.package)
    plan = StarterPlan(install=install, site_id=site_id)
    if check_plugins:
        plan.plugins = plugin_needs(
            plugins_from_data(install.package), index=PluginStoreIndex(plugins=())
        )
    taken_sections = set(
        SharedSectionModel.objects.filter(site_id=site_id).values_list(
            "identifier", flat=True
        )
    )
    for section in sections_from_data(install.package):
        identifier = _free(section.identifier, taken_sections)
        taken_sections.add(identifier)
        plan.sections.append(PlannedSection(section=section, identifier=identifier))
    taken_layouts = set(
        LayoutModel.objects.filter(site_id=site_id).values_list("identifier", flat=True)
    )
    renamed: dict[str, str] = {}
    for layout in layouts:
        identifier = _free(layout.identifier, taken_layouts)
        taken_layouts.add(identifier)
        renamed[layout.identifier] = identifier
        plan.layouts.append(PlannedLayout(layout=layout, identifier=identifier))

    existing = PageModel.objects.filter(site_id=site_id).values_list(
        "identifier", "path"
    )
    taken_ids = {identifier for identifier, _path in existing}
    taken_paths = {path for _identifier, path in existing}
    for page in pages:
        identifier = _free(page.identifier, taken_ids)
        taken_ids.add(identifier)
        path = _free_path(page.path, page.slug, taken_paths)
        taken_paths.add(path)
        slug = path.strip("/").split("/")[-1] if path != "/" else page.slug
        plan.pages.append(
            PlannedPage(
                page=page,
                identifier=identifier,
                path=path,
                slug=slug or page.slug,
                layout=renamed.get(page.layout) if page.layout else None,
            )
        )
    return plan


def _rename_sections(
    tree: Mapping[str, Any], names: Mapping[str, str]
) -> dict[str, Any]:
    """A copy of a stored tree whose shared-section elements use the site's names."""
    data = copy.deepcopy(dict(tree))

    def walk(node: Any) -> None:
        if not isinstance(node, dict):
            return
        values = node.get("values")
        if node.get("component_id") == SHARED_SECTION and isinstance(values, dict):
            current = str(values.get(SECTION_FIELD) or "")
            if current in names:
                values[SECTION_FIELD] = names[current]
        for child in node.get("children") or []:
            walk(child)

    walk(data.get("tree"))
    return data


def load_starter(
    install: StoreThemeModel,
    site_id: int,
    *,
    use_theme: bool = False,
    publish: bool = False,
    runtime: MCMSRuntime | None = None,
) -> list[str]:
    """
    Add ``install``'s starter to the site ``site_id``; return what was added.

    Pages are drafts unless ``publish``; shared sections are always published
    (they are new, and only the starter's pages place them). ``use_theme``
    makes the installed theme the site's theme. Plugins are not provided
    here (see :func:`install_package`).

    Raises
    ------
    StarterError
        If a layout or page cannot be stored; nothing is saved.
    """
    runtime = runtime or get_runtime()
    plan = plan_starter(install, site_id, check_plugins=False)
    names = plan.section_names
    added: list[str] = []
    with transaction.atomic():
        if use_theme:
            SiteSettings.objects.update_or_create(
                site_id=site_id, defaults={"theme": install.theme}
            )
            added.append(f"site theme set to '{install.theme.name}'")
        sections = SectionRepository()
        for planned_section in plan.sections:
            try:
                created_section = sections.create(
                    site_id=site_id,
                    identifier=planned_section.identifier,
                    name=planned_section.section.name,
                    tree=runtime.serializer.deserialize(planned_section.section.tree),
                )
                sections.publish(created_section.id)
            except Exception as error:  # the repository raises several types
                raise StarterError(
                    f"Shared section {planned_section.section.name!r}: {error}"
                ) from error
            added.append(f"shared section '{planned_section.identifier}'")
        for planned in plan.layouts:
            try:
                runtime.layout_manager.create_new(
                    planned.layout.name,
                    planned.identifier,
                    runtime.serializer.deserialize(
                        _rename_sections(planned.layout.tree, names)
                    ),
                    site_id=site_id,
                )
            except Exception as error:  # the layout manager raises several types
                raise StarterError(
                    f"Layout {planned.layout.name!r}: {error}"
                ) from error
            added.append(f"layout '{planned.identifier}'")
        for item in plan.pages:
            page = Page(
                identifier=item.identifier,
                title=item.page.title,
                slug=item.slug,
                path=item.path,
                render_tree=runtime.serializer.deserialize(
                    _rename_sections(item.page.tree, names)
                ),
                status=PageStatus.DRAFT,
                metadata={},
                layout=item.layout,
                site_id=site_id,
            )
            try:
                created, _model = runtime.page_repository.create(page=page)
            except Exception as error:  # the repository raises several types
                raise StarterError(f"Page {item.page.title!r}: {error}") from error
            state = "draft"
            if publish and item.page.publish:
                runtime.page_repository.publish(
                    page_id=created.id, sections=runtime.sections_for(site_id)
                )
                state = "published"
            added.append(f"page '{item.path}' ({state})")
    return added


def credits_of(install: StoreThemeModel) -> list[dict[str, Any]]:
    """The package's Unsplash credits, for showing in the admin."""
    _layouts, _pages, credits = starter_from_data(install.package)
    return [
        {
            "credit": item,
            "photographer_link": f"{item.photographer_url}?utm_source=django-mcms&utm_medium=referral",
            "unsplash_link": "https://unsplash.com/?utm_source=django-mcms&utm_medium=referral",
        }
        for item in credits
    ]
