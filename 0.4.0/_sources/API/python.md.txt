# Python

Extension points and helpers a project may use. Import each name from the
module shown. Registration happens in an `AppConfig.ready()` of an app
listed **after** `*MCMS_APPS`.

Every MCMS app keeps its registry on its app config:

```python
from django.apps import apps

apps.get_app_config("mcms_components").component_registry
```

## Registries

All registries share one interface (`mcms.core.registry.Registry`):
`register(name, item)`, `get(name)`, `unregister(name)`, `name in registry`,
`len()`, iteration over names, `keys()`, `values()`, `items()`.
Registering a name twice raises `RegistryItemAlreadyRegisteredError`; a
missing name raises `RegistryItemNotFoundError`.

### Components

`apps.get_app_config("mcms_components").component_registry`

| Name | Module | Use |
| --- | --- | --- |
| `register_component(component)` | registry method | Adds a component; its key is `component.metadata.identifier` |
| `Component` | `mcms.components.component` | `metadata`, `html_tag` (`str` or `HTMLTagMap`), `fields`, `defaults`, `attribute_fields`, `content_field` |
| `ComponentMetadata` | `mcms.components.metadata` | `identifier`, `label`, `description`, `category`, `icon`, `tags`, `variants` |
| `HTMLTagMap` | `mcms.components.html` | `HTMLTagMap(field="level", values={1: "h1", …})`: the tag chosen by a field's value |

Guide: [Adding components](../Guides/05-Adding-components.md).

### Data sources

`apps.get_app_config("mcms_data").data_registry`

```python
register(
    name: str,
    model: type[Model] | DataSource,
    *,
    fields: Iterable[str],            # required for a model: the allow-list
    lookup_fields: Iterable[str] = (),
    queryset: Callable[[], QuerySet] | None = None,
    ordering: Sequence[str] = ("-pk",),
    max_limit: int = 100,
    label: str = "",
    access: AccessRule = OPEN,          # who may read it (mcms.core.access)
    for_viewer: Callable[[QuerySet, Viewer], QuerySet] | None = None,
    field_access: Mapping[str, AccessRule] | None = None,  # rules per field
) -> None
```

A viewer the `access` rule refuses sees no records (a required lookup is a
404); `for_viewer` narrows the records per viewer (a member's own orders);
`field_access` restricts single fields: a refused viewer reads them as empty
and cannot filter or order by them (they cannot be lookup or default
ordering fields). `describe()` marks them `"restricted": true`.

Raises `UnsupportedDataModelError` (from `mcms.data.exceptions`) for a field
that does not exist or cannot be read. Guide:
[Showing your data](../Guides/04-Showing-your-data.md); the query format is
in [mcms.data](../Packages/data.md#queries).

### Field types

`apps.get_app_config("mcms_content").field_registry`

| Name | Use |
| --- | --- |
| `create(identifier, **options)` | A configured field of a registered type: `create("integer", name="count", minimum=0)` |
| `register(field_class)` | Adds a `Field` subclass, keyed by its `metadata.identifier` |

The field classes, their options and validation are in
[mcms.content](../Packages/content.md); import them from
`mcms.content.fields`.

### Templates

`apps.get_app_config("mcms_templates").template_registry`

| Name | Module | Use |
| --- | --- | --- |
| `register_template(template)` | registry method | Validates and adds a template, keyed by its identifier |
| `TemplateDefinition` | `mcms.templates.definition` | `identifier`, `name`, `kind`, `tree`, `description`; `instantiate()` returns a copy of the tree with new node ids |
| `TemplateKind` | `mcms.templates.enums` | `COMPONENT`, `SECTION`, `PAGE`, `LAYOUT` (layout editor only) |
| `TemplateSerializer` | `mcms.templates.serialization` | `to_json(template)`, `from_json(text)` |

### Form handlers

```python
from mcms.pages.forms import FormResult, FormSubmission, form_handlers


def handler(request: HttpRequest, submission: FormSubmission) -> FormResult: ...


form_handlers.register("subscribe", handler)
```

| Name | Fields |
| --- | --- |
| `FormSubmission` | `form` (the hidden `form` field), `data` (field → value or list of values), `site_id`, `page_path` |
| `FormResult` | `ok` (default `True`), `message`, `errors` (field → problem) |

The handler `store` (saves to **Form submissions**) is registered by MCMS.
Details: [mcms.pages](../Packages/pages.md#forms).

## Rendering pages

```python
from mcms.runtime import get_runtime

runtime = get_runtime()
response = runtime.page_response(request)  # page, redirect or 404
```

`get_runtime()` returns the process-wide `MCMSRuntime`, built on first use
from the apps' registries. Its public methods:

| Method | Returns |
| --- | --- |
| `page_response(request)` | What `mcms.urls` answers for `request.path`: an `HttpResponse` (page, redirect or 404) |
| `find(request)` | `PageMatch(page, parameters)` or `RedirectMatch(location, permanent)` for `request.path` on the request's site; raises `Http404` when nothing matches |
| `render_page(request, page, event_collector=None, mode=RenderMode.PUBLIC, url_parameters=None, viewer=None, report=None)` | The page as a complete HTML document (`str`), for `viewer` (default: the request's). The page's own access rule is not checked here; its elements' rules are. `report` (`RenderReport`) is filled in with `viewer_dependent` |
| `locked_response(request, page, viewer)` | What a visitor the page's rule refuses gets: sign in, another page, 404, or 403 "No access" (private) |
| `not_found_response(request, event_collector=None)` | `HttpResponseNotFound` with the site's 404 page (Site settings), or the default "Page not found" page |
| `active_theme(site_id=None)` | The site's `Theme` |
| `menus_for(site_id=None)` | The site's menus (`SiteMenus`), as the renderer uses them; `None` without a site |
| `sections_for(site_id=None)` | The site's published shared sections (`SiteSections`), as the renderer and search use them; `None` without a site |

`RenderMode` is in `mcms.render.renderer`; `PageMatch` and `RedirectMatch`
are in `mcms.pages.routing`.

## Permissions and sites

| Name | Module | Use |
| --- | --- | --- |
| `is_editor(user)` | `mcms.core.permissions` | Staff, active, and in the **MCMS Editors** group (or a superuser) |
| `EDITORS_GROUP_NAME` | `mcms.core.permissions` | `"MCMS Editors"` |
| `editor_required` | `mcms.core.permissions` | Decorator for function views: JSON 401/403 for others |
| `EditorRequiredMixin` | `mcms.core.permissions` | For class-based views: login page for anonymous users, 403 for others |
| `current_site(request)` | `mcms.sites.services` | The request's `Site` (`SITE_ID`, or by domain; 404 for an unknown domain) |
| `can_edit_site(user, site_id)` | `mcms.sites.services` | Whether the user may edit that site's pages and layouts |
| `editable_site_ids(user)` | `mcms.sites.services` | The ids the user may edit; `None` means all (superusers) |

## Access

From `mcms.core.access` ([ADR-018](../Architecture/Architecture-Decision-Records/ADR-018-Viewer-Context-and-Access-Rules.md)):

| Name | Use |
| --- | --- |
| `Viewer(signed_in, staff, groups, name, extra)` | Who a page is for; `value(field)`, `as_data()` |
| `viewer_for(request)` | The request's viewer (built once, with `MCMS_VIEWER_CONTEXT`) |
| `GUEST`, `EVERYTHING` | A visitor who is not signed in; the editor's viewer, which every rule allows |
| `AccessRule(audience, groups=(), field="", operator=Operator.EQUALS, value=None)` | Who may see something; `allows(viewer)`, `to_dict()`, `from_dict(data)`, `from_values(values)` |
| `Audience` | `EVERYONE`, `GUESTS`, `SIGNED_IN`, `STAFF`, `GROUPS`, `CONDITION` |
| `Operator` | `EQUALS`, `NOT_EQUALS`, `IN`, `AT_LEAST`, `AT_MOST` |
| `OPEN` | The rule of everything without one |
| `PageAccess(rule, locked=LockedAction.SIGN_IN, locked_page="")` | A page's rule and what others get (`LockedAction.SIGN_IN`, `PAGE`, `NOT_FOUND`) |
| `AccessRuleError` | A rule's data is not valid |

`Renderer.render(…, viewer=None, report=None)` renders for `viewer` (a
guest when omitted) and fills `report.viewer_dependent`.

`Renderer.render(…, sections=None)` shows `shared_section` elements from
`sections`, anything with `section_tree(identifier) -> RenderTree | None`
(`mcms.render.protocols.SectionLookup`); without it they show nothing.
`Renderer.render(…, menus=None)` shows `menu` elements from `menus`,
anything with `menu(identifier) -> Sequence[MenuLink] | None`
(`mcms.render.protocols.MenuLookup`, `mcms.render.menus.MenuLink`); the
request's path marks the current page.

`Renderer(component_registry, data_context_executor, image_lookup=None)`:
`image_lookup` is anything with `image_for_url(url) -> ImageDetails | None`
(`mcms.files.images.ImageDetails`); the runtime's renderer uses the file
library, so `<img>` elements showing library files get `srcset`, sizes,
alt text and focal point (see [Pages and scripts](frontend.md#images)).

## Events

| Name | Module | Use |
| --- | --- | --- |
| `MCMSEventCollector` | `mcms.core.event_collector` | One per operation: `emit(severity=, code=, message=, operation=, …)`, `events`, `has_errors`, `serialize()` |
| `MCMSEvent` | `mcms.core.events` | `id` (the error id), `severity`, `code`, `message`, `operation`, optional `details`, `traceback`, `node_id`, `component_id`, `field` |
| `Severity` | `mcms.core.events` | `DEBUG`, `INFO`, `SUCCESS`, `WARNING`, `ERROR`, `FATAL` |
| `EventCode` | `mcms.core.event_codes` | Every code MCMS emits; see [Codes](codes.md) |

Warnings and errors are logged to the `mcms.events` logger with their
error id.

## Exceptions

Every MCMS exception derives from `mcms.core.exceptions.MCMSError`, so
`except MCMSError` catches them all. Each package has its own base:

| Base | Module | Raised for |
| --- | --- | --- |
| `ConfigurationError` | `mcms.core.exceptions` | Unusable configuration |
| `RegistryError` | `mcms.core.exceptions` | Registry misuse (duplicate or missing names) |
| `ContentError` | `mcms.content.exceptions` | Field problems; `FieldValidationError` for invalid values |
| `ComponentError` | `mcms.components.exceptions` | Component definitions and lookups |
| `DataError` | `mcms.data.exceptions` | Data sources, queries and expressions |
| `DesignSystemError` | `mcms.design.exceptions` | Themes; `ThemeCheckError` for a theme with errors |
| `RenderError` | `mcms.render.exceptions` | Render trees and nodes |
| `TemplateError` | `mcms.templates.exceptions` | Templates; `TemplateValidationError` |
| `PageError` | `mcms.pages.exceptions` | Pages; `PageRepositoryError` when one is not found |
| `MCMSLayoutError` | `mcms.layouts.exceptions` | Layouts |
| `FileError` | `mcms.files.exceptions` | Files; `InvalidFileError` for a refused upload |
| `PluginError` | `mcms.plugins.exceptions` | Plugins: package, manifest, dependency and store problems |
| `SectionError` | `mcms.sections.exceptions` | Shared sections; `SectionNotFoundError` when one does not exist |
| `MenuError` | `mcms.menus.exceptions` | A menu's links are not valid |
| `SeedError` | `mcms.seeds.bundle` | Seed bundles |
| `ThemeStoreError` | `mcms.themestore.exceptions` | The theme store; `ThemePackageError` for an invalid package, `StarterError` when a starter cannot be loaded, `PluginsNeededError` (with `needs`) when a theme needs plugins that are not ready |

The messages are written to be shown to the person who caused them.

## Other public names

| Name | Module | Use |
| --- | --- | --- |
| `MCMS_APPS` | `mcms.installed_apps` | The MCMS apps, in order, for `INSTALLED_APPS` |
| `FilePickerWidget(category=None)` | `mcms.files.widgets.picker` | A text input with the file picker, for your own admin forms (include `mcms_files/picker.html` in the form's template) |
| `check_theme(data)` | `mcms.design.checker` | The problems (`level`, `path`, `message`) of a theme's JSON data |
| `SiteMenus`, `clean_items` | `mcms.menus.lookup`, `mcms.menus.items` | Menus from code: the links a site's menu shows; checking links before storing them (see [mcms.menus](../Packages/menus.md)) |
| `SectionRepository`, `SiteSections`, `section_usages` | `mcms.sections.repository`, `mcms.sections.lookup`, `mcms.sections.usages` | Shared sections from code: create, publish, find where one is used (see [mcms.sections](../Packages/sections.md)) |
| `check_package`, `read_folder`, `read_zip` | `mcms.themestore.package` | Check a theme package, as the store does (see [mcms.themestore](../Packages/themestore.md)) |
| `install_from_store`, `install_package`, `plan_starter`, `load_starter` | `mcms.themestore.manager` | Install store themes (with `with_plugins=True`, their plugins too) and load their starters from code |
| `plugin_needs`, `provide_plugins`, `PluginNeed`, `PluginStatus` | `mcms.themestore.manager` | What a theme's plugins need on this installation, and providing them |
| `register_template_provider`, `provided_templates`, `ProvidedTemplate` | `mcms.templates.providers` | Offer site-dependent templates in the editor (the theme store offers a site's theme's templates) |
| `export_package` | `mcms.themestore.export` | A stored theme, and a site's pages, as a theme package |
| `__version__` | `mcms` | The installed version |
