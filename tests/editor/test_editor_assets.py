"""
Editor assets carry a version that follows their content (review item C51).

After an upgrade, a browser kept its cached ``picker.js`` while the page came
from the new template, so the file picker requested ``…/undefined`` and showed
nothing. Every MCMS script and style of the editors, and every ES module they
import, is now requested with ``?v=<content hash>``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from django.template import Context, Template
from django.template.loader import render_to_string
from django.test import RequestFactory

from mcms.editor.templatetags.mcms_assets import (
    EDITOR_STATIC,
    content_version,
    import_map,
    versioned_url,
)

EDITOR_TEMPLATES = Path(EDITOR_STATIC).parent / "templates" / "mcms_editor"


def test_a_versioned_url_carries_the_content_hash() -> None:
    url = versioned_url("mcms_editor/editor.css")
    file = EDITOR_STATIC / "mcms_editor" / "editor.css"

    assert url == f"/static/mcms_editor/editor.css?v={content_version(file)}"


def test_the_version_changes_with_the_content(tmp_path: Path) -> None:
    file = tmp_path / "x.js"
    file.write_text("one")
    first = content_version(file)
    file.write_text("two!")

    assert content_version(file) != first


def test_files_the_finders_do_not_know_stay_unversioned() -> None:
    assert versioned_url("nowhere/missing.js") == "/static/nowhere/missing.js"


def test_the_import_map_versions_every_editor_module() -> None:
    modules = sorted((EDITOR_STATIC / "mcms_editor").rglob("*.js"))
    imports = import_map()["imports"]

    assert len(imports) == len(modules)
    for module in modules:
        path = module.relative_to(EDITOR_STATIC).as_posix()
        assert imports[f"/static/{path}"] == versioned_url(path)


def test_the_import_map_tag_renders_a_script_element() -> None:
    html = Template("{% load mcms_assets %}{% mcms_import_map %}").render(Context())
    body = re.search(r'<script type="importmap">(.*)</script>', html, re.S)

    assert body is not None
    assert json.loads(body.group(1)) == import_map()


def test_the_editor_templates_use_versioned_mcms_assets() -> None:
    for name in ("page_editor.html", "theme_editor.html"):
        text = (EDITOR_TEMPLATES / name).read_text(encoding="utf-8")

        assert "{% mcms_import_map %}" in text
        assert not re.search(r"\{% static '(mcms_editor|mcms_files)/", text), name


def test_the_picker_template_carries_its_urls_and_a_csrf_token() -> None:
    request = RequestFactory().get("/")

    html = render_to_string("mcms_files/picker.html", request=request)

    assert 'data-url="/admin/files/picker/"' in html
    assert 'data-upload-url="/admin/files/picker/upload/"' in html
    assert 'name="csrfmiddlewaretoken"' in html
