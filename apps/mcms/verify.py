#!/usr/bin/env python3
"""
MCMS package integration verification.

Run this from the root of the MCMS application project (the directory containing
manage.py), inside a clean virtual environment with the MCMS packages installed
from TestPyPI.

This script uses the application settings and demo assets to exercise the packages
together. It is a smoke/integration test, not a replacement for package unit tests.
"""

from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path
from typing import Callable

# Ensure this script is run from the application root containing manage.py.
PROJECT_ROOT = Path.cwd()
MANAGE_PY = PROJECT_ROOT / "manage.py"

if not MANAGE_PY.exists():
    print("ERROR: Run verify.py from the directory containing manage.py.")
    sys.exit(2)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mcms.settings")

# Your application settings require these PostgreSQL environment variables.
# Supply real values for the validation database before running this script.
os.environ.setdefault("POSTGRES_DB", "mcms_validation")
os.environ.setdefault("POSTGRES_USER", "mcms_validation")
os.environ.setdefault("POSTGRES_PASSWORD", "mcms_validation")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.core.checks import run_checks  # noqa: E402
from django.test import Client, RequestFactory  # noqa: E402

# Application imports below are intentionally performed after django.setup().
from mcms.sandbox import create_basic_page  # noqa: E402
from mcms_render import RenderTreeSerializer, Renderer  # noqa: E402


PASS = "PASS"
FAIL = "FAIL"
SKIP = "SKIP"

results: list[tuple[str, str, str]] = []


def run_check(name: str, operation: Callable[[], str | None]) -> None:
    """Execute one verification and record its result without aborting the suite."""
    try:
        detail = operation() or ""
        results.append((PASS, name, detail))
        print(f"[{PASS}] {name}" + (f" — {detail}" if detail else ""))
    except Exception as exc:  # noqa: BLE001
        detail = f"{type(exc).__name__}: {exc}"
        results.append((FAIL, name, detail))
        print(f"[{FAIL}] {name} — {detail}")
        traceback.print_exc()


def skip_check(name: str, reason: str) -> None:
    """Record a check that is intentionally not attempted."""
    results.append((SKIP, name, reason))
    print(f"[{SKIP}] {name} — {reason}")


def application_config(app_name: str):
    """Return a Django AppConfig by its registered app label."""
    return apps.get_app_config(app_name)


def check_django_system() -> str:
    """Run Django's system checks against the installed app configuration."""
    errors = run_checks()
    if errors:
        formatted = "\n".join(str(error) for error in errors)
        raise RuntimeError(formatted)
    return "Django system checks returned no issues."


def check_package_imports() -> str:
    """Confirm all MCMS packages used by this application can be imported."""
    import mcms_core
    import mcms_content
    import mcms_data
    import mcms_design
    import mcms_files
    import mcms_components
    import mcms_render
    import mcms_templates
    import mcms_layouts
    import mcms_pages
    import mcms_plugins
    import mcms_editor

    modules = (
        mcms_core,
        mcms_content,
        mcms_data,
        mcms_design,
        mcms_files,
        mcms_components,
        mcms_render,
        mcms_templates,
        mcms_layouts,
        mcms_pages,
        mcms_plugins,
        mcms_editor,
    )
    locations = [module.__name__ for module in modules]
    return "Imported: " + ", ".join(locations)


def check_component_registry() -> str:
    """Build the basic demo tree using the application's component registry."""
    config = application_config("mcms_components")
    registry = config.component_registry
    tree = create_basic_page(registry)
    tree.validate()
    return f"Basic RenderTree validated (root component: {tree.root.component_id})."


def check_theme_compilation() -> str:
    """Load the demo theme through the design manager and compile it to CSS."""
    design_config = application_config("mcms_design")
    manager = design_config.manager
    theme_path = PROJECT_ROOT / "mcms" / "demo" / "theme.json"
    context = manager.load_theme(theme_path)
    css = context.compile()
    if not isinstance(css, str) or not css.strip():
        raise RuntimeError("Theme compilation produced empty CSS.")
    return f"Compiled demo theme to {len(css)} CSS characters."


def check_tree_serialization() -> str:
    """Load and validate a demo RenderTree through the package serializer."""
    serializer = RenderTreeSerializer()
    tree_path = PROJECT_ROOT / "mcms" / "demo" / "site.json"
    tree = serializer.from_file(tree_path)
    tree.validate()
    return "Demo RenderTree loaded from JSON and validated."


def check_layout_composition_and_render() -> str:
    """Compose the demo layout and page tree, then render the resulting tree."""
    from django.middleware.csrf import get_token
    from mcms_layouts.layout import MCMSLayout

    components_config = application_config("mcms_components")
    data_config = application_config("mcms_data")
    design_config = application_config("mcms_design")
    layout_config = application_config("mcms_layouts")

    serializer = RenderTreeSerializer()
    page_tree = serializer.from_file(PROJECT_ROOT / "mcms" / "demo" / "site.json")
    layout_tree = serializer.from_file(PROJECT_ROOT / "mcms" / "demo" / "layout.json")

    layout = MCMSLayout(
        name="Verification Layout",
        identifier="verification_layout",
        render_tree=layout_tree,
    )

    # Use the application's layout manager to exercise the composition API.
    manager = layout_config.layout_manager
    composed_tree = manager.join_layout_to_content(layout, page_tree)
    composed_tree.validate()

    # Load the demo theme and render using the application's component/data
    # registries and executor. A request object supplies request context.
    design_context = design_config.manager.load_theme(
        PROJECT_ROOT / "mcms" / "demo" / "theme.json"
    )
    request = RequestFactory().get("/verification/")
    request.csrf_token = get_token(request)

    renderer = Renderer(
        components_config.component_registry,
        data_config.data_context_executor,
    )
    rendered = renderer.render(
        composed_tree,
        design_context,
        request,
        csrf_context={"csrf_token": get_token(request)},
    )

    if not isinstance(rendered, str) or not rendered.strip():
        raise RuntimeError("RenderTree renderer returned empty output.")
    return f"Composed layout/page tree and rendered {len(rendered)} HTML characters."


def check_editor_and_plugin_apps_registered() -> str:
    """Confirm editor and plugin Django applications are present in the app registry."""
    editor_config = application_config("mcms_editor")
    plugins_config = application_config("mcms_plugins")
    return f"Registered: {editor_config.name}, {plugins_config.name}"


def check_admin_routes() -> str:
    """Check that the Django test client can resolve the application's admin endpoint."""
    client = Client()
    response = client.get("/admin/", follow=False)
    # A 302 login redirect is expected for an unauthenticated admin request.
    if response.status_code not in (200, 302):
        raise RuntimeError(f"/admin/ returned HTTP {response.status_code}.")
    return f"/admin/ returned HTTP {response.status_code}."


def check_demo_endpoint() -> str:
    """Exercise the app's demo endpoint through Django's test client."""
    client = Client()
    response = client.get("/demo/")
    if response.status_code != 200:
        raise RuntimeError(f"/demo/ returned HTTP {response.status_code}.")
    body = response.content.decode(errors="replace")
    if not body.strip():
        raise RuntimeError("/demo/ returned an empty response.")
    return f"/demo/ returned HTTP 200 ({len(body)} response bytes)."


print("=" * 72)
print("MCMS PACKAGE INTEGRATION VERIFICATION")
print(f"Project: {PROJECT_ROOT}")
print("=" * 72)

run_check("MCMS package imports", check_package_imports)
run_check("Django system checks", check_django_system)
run_check("Component registry and basic tree", check_component_registry)
run_check("Demo theme loading and CSS compilation", check_theme_compilation)
run_check("Demo RenderTree serialization", check_tree_serialization)
run_check("Layout composition and rendering", check_layout_composition_and_render)
run_check("Editor and plugin apps registered", check_editor_and_plugin_apps_registered)
run_check("Admin endpoint", check_admin_routes)
run_check("Demo endpoint", check_demo_endpoint)

print("\n" + "=" * 72)
print("SUMMARY")
print("=" * 72)

passed = sum(status == PASS for status, _, _ in results)
failed = sum(status == FAIL for status, _, _ in results)
skipped = sum(status == SKIP for status, _, _ in results)

for status, name, detail in results:
    print(f"{status:4} | {name}" + (f" | {detail}" if detail else ""))

print(f"\nPassed: {passed} | Failed: {failed} | Skipped: {skipped}")

if failed:
    sys.exit(1)

print("MCMS integration verification completed without failures.")
