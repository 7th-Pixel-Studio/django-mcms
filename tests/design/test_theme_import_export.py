"""
Importing and exporting themes (M9): the admin's Export and Import, the
choice to replace or copy when the identifier is taken, permissions, and
``mcms_theme export`` / ``import``.
"""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.test import Client
from django.urls import reverse

from mcms.design.admin import DEFAULT_THEME_PATH
from mcms.design.models.theme import ThemeModel
from mcms.design.repository import ThemeRepository
from mcms.design.transfer import (
    OnConflict,
    ThemeExistsError,
    ThemeImportError,
    import_theme,
    theme_file_text,
)


def _repository() -> ThemeRepository:
    manager = apps.get_app_config("mcms_design").manager  # type: ignore[attr-defined]
    return ThemeRepository(manager.importer, manager.exporter)


def _file(identifier: str = "studio", name: str = "Studio") -> dict[str, Any]:
    data: dict[str, Any] = json.loads(DEFAULT_THEME_PATH.read_text(encoding="utf-8"))
    data["metadata"].update(identifier=identifier, name=name)
    return data


@pytest.fixture
def admin_client(db: None) -> Client:
    user: Any = get_user_model().objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


def _upload(client: Client, data: dict[str, Any], **extra: str) -> Any:
    upload = SimpleUploadedFile(
        "theme.json", json.dumps(data).encode(), content_type="application/json"
    )
    return client.post(
        reverse("admin:mcms_design_thememodel_import"), {"upload": upload, **extra}
    )


# --- The service --------------------------------------------------------------


@pytest.mark.django_db
def test_a_new_theme_is_created() -> None:
    result = import_theme(_file(), _repository())

    assert not result.replaced
    assert ThemeModel.objects.get(identifier="studio").name == "Studio"


@pytest.mark.django_db
def test_a_taken_identifier_needs_a_choice() -> None:
    import_theme(_file(), _repository())

    with pytest.raises(ThemeExistsError):
        import_theme(_file(name="Again"), _repository())
    assert ThemeModel.objects.filter(identifier="studio").count() == 1


@pytest.mark.django_db
def test_replacing_keeps_the_id_and_the_active_flag() -> None:
    first = import_theme(_file(), _repository()).theme
    _repository().set_active(first.id)
    changed = _file(name="Studio 2")
    changed["tokens"]["color"]["accent"]["value"] = "#C2410C"

    result = import_theme(changed, _repository(), on_conflict=OnConflict.REPLACE)

    stored = ThemeModel.objects.get(identifier="studio")
    assert result.replaced and stored.id == first.id and stored.active
    assert stored.name == "Studio 2"
    assert stored.tokens["color"]["accent"]["value"] == "#C2410C"


@pytest.mark.django_db
def test_a_copy_gets_its_own_identifier_and_name() -> None:
    import_theme(_file(), _repository())

    result = import_theme(
        _file(),
        _repository(),
        on_conflict=OnConflict.COPY,
        copy_identifier="studio-2",
    )

    assert result.theme.identifier == "studio-2"
    assert result.theme.name == "Studio (copy)"
    assert ThemeModel.objects.count() == 2


@pytest.mark.django_db
@pytest.mark.parametrize("identifier", ["Studio Two", "studio"])
def test_a_copy_needs_a_free_valid_identifier(identifier: str) -> None:
    import_theme(_file(), _repository())

    with pytest.raises(ThemeImportError):
        import_theme(
            _file(),
            _repository(),
            on_conflict=OnConflict.COPY,
            copy_identifier=identifier,
        )


@pytest.mark.django_db
def test_a_theme_with_errors_saves_nothing() -> None:
    data = _file()
    data["styles"]["button"]["properties"]["color"] = "var(--color-nope)"

    with pytest.raises(ThemeImportError) as raised:
        import_theme(data, _repository())

    assert [problem.path for problem in raised.value.problems] == [
        "styles.button.properties.color"
    ]
    assert not ThemeModel.objects.exists()


# --- The admin ----------------------------------------------------------------------


@pytest.mark.django_db
def test_export_downloads_the_theme_file(admin_client: Client) -> None:
    theme = import_theme(_file(), _repository()).theme

    response = admin_client.get(
        reverse("admin:mcms_design_thememodel_export", args=[theme.id])
    )

    assert response.status_code == 200
    assert response["Content-Disposition"] == 'attachment; filename="studio.json"'
    data = json.loads(response.content)
    assert data["metadata"]["identifier"] == "studio"
    assert "lift" in data["effects"]


@pytest.mark.django_db
def test_the_list_offers_import_and_export(admin_client: Client) -> None:
    import_theme(_file(), _repository())

    page = admin_client.get(reverse("admin:mcms_design_thememodel_changelist"))

    content = page.content.decode()
    assert reverse("admin:mcms_design_thememodel_import") in content
    assert ">Export</a>" in content


@pytest.mark.django_db
def test_import_then_replace_in_the_admin(admin_client: Client) -> None:
    first = _upload(admin_client, _file())
    assert first.status_code == 302
    assert ThemeModel.objects.filter(identifier="studio").exists()

    asked = _upload(admin_client, _file(name="Studio 2"))
    assert asked.status_code == 200
    assert "A theme with the identifier" in asked.content.decode()
    text = asked.context["form"].initial["theme_text"]

    done = admin_client.post(
        reverse("admin:mcms_design_thememodel_import"),
        {"theme_text": text, "on_conflict": "replace"},
    )

    assert done.status_code == 302
    assert ThemeModel.objects.get(identifier="studio").name == "Studio 2"


@pytest.mark.django_db
def test_import_as_a_copy_in_the_admin(admin_client: Client) -> None:
    _upload(admin_client, _file())
    text = json.dumps(_file())

    bad = admin_client.post(
        reverse("admin:mcms_design_thememodel_import"),
        {"theme_text": text, "on_conflict": "copy", "copy_identifier": "Bad Id"},
    )
    assert bad.status_code == 200
    assert "lowercase letters" in bad.content.decode()

    done = admin_client.post(
        reverse("admin:mcms_design_thememodel_import"),
        {"theme_text": text, "on_conflict": "copy", "copy_identifier": "studio-copy"},
    )
    assert done.status_code == 302
    assert ThemeModel.objects.filter(identifier="studio-copy").exists()


@pytest.mark.django_db
def test_errors_are_listed_with_their_place(admin_client: Client) -> None:
    data = _file()
    del data["tokens"]["color"]["accent"]

    response = _upload(admin_client, data)

    content = response.content.decode()
    assert response.status_code == 200
    assert "tokens.color.accent" in content
    assert not ThemeModel.objects.exists()


@pytest.mark.django_db
def test_staff_without_theme_permissions_cannot_transfer(db: None) -> None:
    user: Any = get_user_model().objects.create_user("staff", password="x")
    user.is_staff = True
    user.save()
    user.user_permissions.add(Permission.objects.get(codename="change_thememodel"))
    client = Client()
    client.force_login(user)
    theme = import_theme(_file(), _repository()).theme

    assert client.get(reverse("admin:mcms_design_thememodel_import")).status_code == 403
    assert (
        client.get(
            reverse("admin:mcms_design_thememodel_export", args=[theme.id])
        ).status_code
        == 403
    )


# --- The command ------------------------------------------------------------------------


@pytest.mark.django_db
def test_the_command_exports_and_imports(tmp_path: Path) -> None:
    import_theme(_file(), _repository())
    target = tmp_path / "studio.json"

    call_command("mcms_theme", "export", "studio", "--output", str(target))
    assert json.loads(target.read_text())["metadata"]["identifier"] == "studio"

    with pytest.raises(CommandError, match="--replace or --as-copy"):
        call_command("mcms_theme", "import", str(target), stdout=StringIO())

    out = StringIO()
    call_command(
        "mcms_theme", "import", str(target), "--as-copy", "studio-b", stdout=out
    )
    assert "Imported" in out.getvalue()

    out = StringIO()
    call_command("mcms_theme", "import", str(target), "--replace", stdout=out)
    assert "Replaced" in out.getvalue()
    assert ThemeModel.objects.count() == 2


@pytest.mark.django_db
def test_the_command_exports_to_the_terminal() -> None:
    theme = import_theme(_file(), _repository()).theme
    out = StringIO()

    call_command("mcms_theme", "export", "studio", stdout=out)

    # The same file as the theme that was imported. Compared as data: Postgres
    # stores JSON fields as jsonb, which does not keep the order of keys, so the
    # stored theme's text may list them in another order.
    text = out.getvalue()
    assert json.loads(text) == json.loads(theme_file_text(theme, _repository()))
    assert text.startswith('{\n  "mcms_theme_format": 1,')
    assert text.endswith("}\n")


@pytest.mark.django_db
def test_checking_a_stored_theme_knows_its_effects() -> None:
    data = _file()
    data["styles"]["header"]["effects"] = ["glass"]
    import_theme(data, _repository())
    out = StringIO()

    call_command("mcms_theme", "check", "studio", stdout=out)

    assert "studio: OK" in out.getvalue()
