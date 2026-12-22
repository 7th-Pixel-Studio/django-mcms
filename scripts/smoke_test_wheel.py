#!/usr/bin/env python3
"""
Test the built package the way a user gets it: in a new project, not the repository.

Usage (from the repository root)::

    uv run python scripts/smoke_test_wheel.py                # build, then test
    uv run python scripts/smoke_test_wheel.py --wheel dist/django_mcms-0.1.0-py3-none-any.whl
    uv run python scripts/smoke_test_wheel.py --offline      # install Django from uv's cache
    uv run python scripts/smoke_test_wheel.py --keep         # keep the project to look at

Steps:

1. Build the wheel and source package with ``uv build`` (unless ``--wheel``).
2. Check the wheel's files: everything MCMS needs at runtime is there
   (templates, static files, the default theme, bundled plugins, seed bundles,
   migrations, ``py.typed``) and nothing that must not ship is (tests, the
   demo, caches, compiled files).
3. Make a new virtual environment in a temporary folder and install the wheel
   (with its dependencies) into it.
4. Follow ``docs/Guides/01-Getting-started.md``: ``startproject``, the settings
   and URLs it gives, ``migrate``, ``mcms_seed load baseline-business``.
5. Check the result: Django's system checks, ``collectstatic``, the public home
   page, ``sitemap.xml``, ``robots.txt``, a 404, the admin, the page editor and
   the theme editor, and that ``mcms`` was imported from the new environment.

Exit status 0 means a user following the guide gets a working site. CI runs
this on every push (job "Package") and before every release.
"""

from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import zipfile
from pathlib import Path

#: Repository root: this file lives in <root>/scripts/.
ROOT = Path(__file__).resolve().parent.parent

#: Paths (prefixes) the wheel must contain.
REQUIRED = (
    "mcms/__init__.py",
    "mcms/py.typed",
    "mcms/installed_apps.py",
    "mcms/design/themes/default-theme.json",
    "mcms/editor/static/mcms_editor/",
    "mcms/editor/templates/mcms_editor/page_editor.html",
    "mcms/editor/templates/mcms_editor/theme_editor.html",
    "mcms/files/static/mcms_files/",
    "mcms/plugins/bundled/mcms_form/1.0.0/plugin.json",
    "mcms/plugins/bundled/mcms_navigation/1.0.0/plugin.json",
    "mcms/plugins/bundled/mcms_popup/1.0.0/plugin.json",
    "mcms/seeds/bundles/baseline-business/",
    "mcms/pages/migrations/0001_initial.py",
    "mcms/sites/migrations/",
    "mcms/management/commands/mcms_seed.py",
    "mcms/themestore/migrations/0001_initial.py",
    "mcms/themestore/templates/admin/mcms_themestore/storethememodel/store.html",
    "mcms/themestore/templates/admin/mcms_themestore/storethememodel/plugins.html",
    "mcms/themestore/static/mcms_themestore/admin/themestore.css",
)

#: Path fragments the wheel must not contain.
FORBIDDEN = (
    "tests/",
    "mcms_demo/",
    "__pycache__/",
    ".pyc",
    ".ruff_cache",
    ".mypy_cache",
    ".pytest_cache",
    ".sqlite3",
    "check-report.txt",
)

#: Added to the generated settings.py: the guide's settings, step 2.
SETTINGS = """

# --- Added by scripts/smoke_test_wheel.py, as in Getting started ---------------
from mcms.installed_apps import MCMS_APPS  # noqa: E402

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    *MCMS_APPS,
]

SITE_ID = 1

MCMS_FILES_STORAGE_ROOT = BASE_DIR / "media"
MCMS_FILES_BASE_URL = "/media/"

STATIC_ROOT = BASE_DIR / "static-collected"
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]
"""

#: The generated urls.py, replaced by the guide's, step 3.
URLS = """
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/editor/", include("mcms.editor.urls")),
    path("admin/files/", include("mcms.files.urls")),
    path("admin/", admin.site.urls),
]

urlpatterns += static(
    settings.MCMS_FILES_BASE_URL, document_root=settings.MCMS_FILES_STORAGE_ROOT
)

urlpatterns += [path("", include("mcms.urls"))]

handler404 = "mcms.views.not_found"
"""

#: Run with ``manage.py shell``: what a visitor and an editor see.
VISIT = """
import sys
from pathlib import Path

import mcms
from django.contrib.auth import get_user_model
from django.test import Client

problems = []


def expect(label, condition, detail=""):
    print(("  ok    " if condition else "  FAIL  ") + label + (f": {detail}" if detail and not condition else ""))
    if not condition:
        problems.append(label)


where = Path(mcms.__file__).resolve()
expect("mcms comes from the new environment", "site-packages" in where.parts, str(where))
expect("mcms version", bool(mcms.__version__), repr(mcms.__version__))

visitor = Client()
home = visitor.get("/")
expect("home page answers 200", home.status_code == 200, str(home.status_code))
html = home.content.decode()
expect("home page has the theme's CSS", "<style" in html or "stylesheet" in html)
expect("home page loads the bundled plugins", "/_mcms/plugins/mcms_form/" in html)
expect("sitemap.xml answers 200", visitor.get("/sitemap.xml").status_code == 200)
expect("robots.txt answers 200", visitor.get("/robots.txt").status_code == 200)
missing = visitor.get("/no-such-page/")
expect("a missing page answers 404", missing.status_code == 404, str(missing.status_code))
expect("the 404 page is MCMS's", "Page not found" in missing.content.decode())

User = get_user_model()
admin_user = User.objects.create_superuser("smoke", "smoke@example.com", "smoke-password")
editor = Client()
editor.force_login(admin_user)
expect("admin answers 200", editor.get("/admin/").status_code == 200)

from mcms.pages.models.pages import PageModel  # noqa: E402
from mcms.design.models.theme import ThemeModel  # noqa: E402

page = PageModel.objects.filter(path="/").first()
expect("the seed made a home page", page is not None)
if page is not None:
    response = editor.get(f"/admin/editor/pages/{page.pk}/edit/")
    expect("page editor answers 200", response.status_code == 200, str(response.status_code))
theme = ThemeModel.objects.first()
expect("the seed made a theme", theme is not None)
if theme is not None:
    response = editor.get(f"/admin/editor/themes/{theme.pk}/edit/")
    expect("theme editor answers 200", response.status_code == 200, str(response.status_code))

if problems:
    print(f"{len(problems)} problem(s)")
    sys.exit(1)
"""


def step(title: str) -> None:
    """Print a step heading."""
    print(f"\n== {title}", flush=True)


def run(
    command: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    shown: str | None = None,
) -> str:
    """
    Run a command; stop with its output if it fails. Return its output.

    ``shown`` replaces the command in the log (for long inline scripts).
    """
    print("$ " + (shown or " ".join(command)), flush=True)
    result = subprocess.run(
        command, cwd=cwd, env=env, capture_output=True, text=True, check=False
    )
    output = (result.stdout or "") + (result.stderr or "")
    if result.returncode != 0:
        print(textwrap.indent(output.strip(), "  "))
        raise SystemExit(f"failed (exit {result.returncode}): {' '.join(command)}")
    return output


def build(out_dir: Path) -> Path:
    """Build the sdist and wheel into ``out_dir``; return the wheel."""
    run(
        ["uv", "build", "--package", "django-mcms", "--out-dir", str(out_dir)], cwd=ROOT
    )
    wheels = sorted(out_dir.glob("django_mcms-*.whl"))
    if not wheels:
        raise SystemExit(f"no wheel was built in {out_dir}")
    return wheels[-1]


def check_wheel(wheel: Path) -> None:
    """Fail if the wheel misses a runtime file or contains one it must not."""
    names = zipfile.ZipFile(wheel).namelist()
    missing = [
        item for item in REQUIRED if not any(name.startswith(item) for name in names)
    ]
    unwanted = sorted({name for name in names for bad in FORBIDDEN if bad in name})
    print(f"  {wheel.name}: {len(names)} files")
    if missing:
        print("  missing: " + ", ".join(missing))
    if unwanted:
        print("  must not ship: " + ", ".join(unwanted[:20]))
    if missing or unwanted:
        raise SystemExit("the wheel's contents are wrong")
    print("  every required file is there; nothing unwanted")


def main(argv: list[str] | None = None) -> int:
    """Run the smoke test; return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wheel", help="Test this wheel instead of building one.")
    parser.add_argument(
        "--offline", action="store_true", help="Install from uv's cache only."
    )
    parser.add_argument(
        "--keep", action="store_true", help="Keep the temporary project."
    )
    parser.add_argument(
        "--python", default="3.13", help="Python for the new environment."
    )
    options = parser.parse_args(argv)

    if shutil.which("uv") is None:
        raise SystemExit("uv is needed: https://docs.astral.sh/uv/")

    work = Path(tempfile.mkdtemp(prefix="mcms-smoke-"))
    try:
        step("1. The package")
        if options.wheel:
            matches = glob.glob(options.wheel)
            if not matches:
                raise SystemExit(f"no wheel matches {options.wheel}")
            wheel = Path(matches[0]).resolve()
        else:
            wheel = build(work / "dist")
        check_wheel(wheel)

        step("2. A new environment with the wheel")
        venv = work / "venv"
        run(["uv", "venv", str(venv), "--python", options.python])
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        install = ["uv", "pip", "install", "--python", str(python), str(wheel)]
        if options.offline:
            install.append("--offline")
        run(install)

        step("3. A new project, as in Getting started")
        project = work / "project"
        project.mkdir()
        # A clean environment: nothing from the repository on the path.
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in ("PYTHONPATH", "DJANGO_SETTINGS_MODULE", "VIRTUAL_ENV")
        }
        run(
            [str(python), "-m", "django", "startproject", "mysite", "."],
            cwd=project,
            env=env,
        )
        with (project / "mysite" / "settings.py").open("a", encoding="utf-8") as file:
            file.write(SETTINGS)
        (project / "mysite" / "urls.py").write_text(URLS.lstrip(), encoding="utf-8")

        manage = [str(python), "manage.py"]
        run([*manage, "check"], cwd=project, env=env)
        run([*manage, "migrate", "--no-input"], cwd=project, env=env)
        print(
            textwrap.indent(
                run([*manage, "mcms_seed", "list"], cwd=project, env=env).strip(), "  "
            )
        )
        run(
            [*manage, "mcms_seed", "load", "baseline-business", "--activate-theme"],
            cwd=project,
            env=env,
        )
        print(
            textwrap.indent(
                run([*manage, "mcms_plugins", "list"], cwd=project, env=env).strip(),
                "  ",
            )
        )
        run([*manage, "collectstatic", "--no-input"], cwd=project, env=env)

        step("4. What visitors and editors see")
        print(
            run(
                [*manage, "shell", "-c", VISIT],
                cwd=project,
                env=env,
                shown="python manage.py shell -c <the visitor and editor checks>",
            ).rstrip()
        )

        print(f"\nThe package works in a new project ({wheel.name}).")
        return 0
    finally:
        if options.keep:
            print(f"\nKept: {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
