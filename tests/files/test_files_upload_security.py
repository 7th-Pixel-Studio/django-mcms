"""
Upload checks and file picker access (review item S2).

The file type is decided from the extension against an allow-list, never from
the browser's ``Content-Type``; files that browsers can run (HTML, SVG) are
refused by default; and only editors can list or upload files.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from mcms.core.permissions import EDITORS_GROUP_NAME
from mcms.files.exceptions import InvalidFileError
from mcms.files.factory import FileFactory
from mcms.files.models.file import FileModel
from mcms.files.validation import mime_type_for, validate_upload

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper

User = get_user_model()


def _upload(
    name: str, content: bytes = b"data", content_type: str = "text/plain"
) -> Any:
    return SimpleUploadedFile(name, content, content_type=content_type)


# --- validate_upload ---------------------------------------------------------


@pytest.mark.parametrize("name", ["photo.jpg", "Photo.PNG", "report.pdf", "clip.mp4"])
def test_allowed_types_pass(name: str) -> None:
    validate_upload(_upload(name))


@pytest.mark.parametrize(
    "name", ["page.html", "page.htm", "script.js", "logo.svg", "run.exe", "noextension"]
)
def test_risky_or_unknown_types_are_refused(name: str) -> None:
    with pytest.raises(InvalidFileError, match="cannot be uploaded"):
        validate_upload(_upload(name))


def test_svg_can_be_allowed_by_setting(settings: SettingsWrapper) -> None:
    settings.MCMS_FILES_ALLOW_SVG = True

    validate_upload(_upload("logo.svg"))


def test_allowed_types_can_be_replaced_by_setting(settings: SettingsWrapper) -> None:
    settings.MCMS_FILES_ALLOWED_EXTENSIONS = {".pdf"}

    validate_upload(_upload("report.pdf"))
    with pytest.raises(InvalidFileError):
        validate_upload(_upload("photo.jpg"))


def test_files_over_the_size_limit_are_refused(settings: SettingsWrapper) -> None:
    settings.MCMS_FILES_MAX_UPLOAD_SIZE = 10

    with pytest.raises(InvalidFileError, match="largest allowed"):
        validate_upload(_upload("photo.jpg", content=b"x" * 11))


def test_files_without_a_name_are_refused() -> None:
    with pytest.raises(InvalidFileError, match="no name"):
        validate_upload(_upload(" "))


# --- MIME type comes from the extension ---------------------------------------


def test_mime_type_is_decided_by_extension() -> None:
    assert mime_type_for("photo.JPG") == "image/jpeg"
    assert mime_type_for("photo.webp") == "image/webp"
    assert mime_type_for("mystery.zzz") == "application/octet-stream"


def test_factory_ignores_the_browser_content_type() -> None:
    uploaded = _upload("photo.jpg", content_type="text/html")

    assert FileFactory().create(uploaded).mime_type == "image/jpeg"


# --- File picker views ---------------------------------------------------------


def _client(*, editor: bool) -> Client:
    user: Any = User.objects.create_user(
        username=f"user-{uuid4().hex[:8]}", password="x", is_staff=True
    )
    if editor:
        user.groups.add(Group.objects.get(name=EDITORS_GROUP_NAME))
    client = Client()
    client.force_login(user)
    return client


@pytest.mark.django_db
@pytest.mark.parametrize(
    "name", ["mcms_files:file_picker", "mcms_files:file_picker_upload"]
)
def test_picker_refuses_anonymous_users(name: str) -> None:
    client = Client()
    url = reverse(name)

    response = client.get(url) if name.endswith("picker") else client.post(url)

    assert response.status_code == 401


@pytest.mark.django_db
def test_picker_refuses_staff_who_are_not_editors() -> None:
    response = _client(editor=False).get(reverse("mcms_files:file_picker"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_editor_can_list_files() -> None:
    response = _client(editor=True).get(reverse("mcms_files:file_picker"))

    assert response.status_code == 200
    assert "results" in json.loads(response.content)


@pytest.mark.django_db
def test_editor_upload_of_a_refused_type_stores_nothing() -> None:
    response = _client(editor=True).post(
        reverse("mcms_files:file_picker_upload"),
        {"file": _upload("page.html", b"<script>alert(1)</script>", "image/png")},
    )

    assert response.status_code == 400
    assert "cannot be uploaded" in json.loads(response.content)["error"]
    assert not FileModel.objects.exists()


@pytest.mark.django_db
def test_editor_can_upload_an_allowed_file() -> None:
    response = _client(editor=True).post(
        reverse("mcms_files:file_picker_upload"),
        {"file": _upload("notes.txt", b"hello")},
    )

    assert response.status_code == 200
    assert FileModel.objects.count() == 1
    assert FileModel.objects.get().mime_type == "text/plain"


@pytest.mark.django_db
def test_the_admin_shows_why_files_were_refused_and_stores_none(
    settings: SettingsWrapper,
) -> None:
    """C76: refused files were not stored, but no reason was shown."""
    settings.MCMS_FILES_MAX_UPLOAD_SIZE = 1024
    admin_user = User.objects.create_superuser("root", "root@example.com", "x")
    client = Client()
    client.force_login(admin_user)

    response = client.post(
        reverse("admin:mcms_files_filemodel_add"),
        {
            "upload": [
                SimpleUploadedFile("test.html", b"<p>x</p>"),
                SimpleUploadedFile("photo.png", b"\x89PNG\r\n\x1a\n"),
                SimpleUploadedFile("big.pdf", b"%PDF" + b"0" * 2048),
            ]
        },
    )

    assert response.status_code == 200
    html = response.content.decode()
    assert "Nothing was uploaded" in html
    assert "test.html" in html and "cannot be uploaded" in html
    assert "big.pdf" in html and "largest allowed upload" in html
    assert not FileModel.objects.exists()
