"""
A file's details in the library (M12a): alt text, folder and focal point,
saved from the file's page; the library finds the image behind a page's URL.
"""

from __future__ import annotations

import io
import uuid
from typing import Any

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from mcms.files.manager import FileManager
from mcms.files.models.file import FileModel
from mcms.runtime import LibraryImages

User = get_user_model()


def _manager() -> FileManager:
    config: Any = apps.get_app_config("mcms_files")
    manager: FileManager = config.file_manager
    return manager


def _image(**fields: Any) -> FileModel:
    """A library image; ``fields`` replace the defaults."""
    values: dict[str, Any] = {
        "id": uuid.uuid4(),
        "name": "photo.jpg",
        "mime_type": "image/jpeg",
        "category": "image",
        "size": 1,
        "storage_key": f"{uuid.uuid4()}.jpg",
        "status": "active",
    }
    return FileModel.objects.create(**{**values, **fields})


@pytest.fixture
def admin_client(db: None) -> Client:
    user: Any = User.objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


def test_the_details_are_saved_from_the_file_s_page(admin_client: Client) -> None:
    file = _image()
    url = reverse("admin:mcms_files_filemodel_change", args=[file.pk])

    response = admin_client.post(
        url,
        {
            "alt_text": "  A red\nbicycle  ",
            "folder": " shop / bikes ",
            "focal_x": "30",
            "focal_y": "75",
        },
    )

    assert response.status_code == 302
    file.refresh_from_db()
    assert file.alt_text == "A red bicycle"
    assert file.folder == "shop/bikes"
    assert (file.focal_x, file.focal_y) == (30, 75)


def test_details_that_are_not_allowed_are_refused(admin_client: Client) -> None:
    file = _image()
    url = reverse("admin:mcms_files_filemodel_change", args=[file.pk])

    response = admin_client.post(
        url, {"alt_text": "", "folder": "..", "focal_x": "130", "focal_y": "0"}
    )

    assert response.status_code == 200
    form = response.context["details_form"]
    assert set(form.errors) == {"folder", "focal_x"}
    file.refresh_from_db()
    assert (file.folder, file.focal_x) == ("", 50)


def test_the_file_s_page_shows_the_form_only_to_who_may_change(db: None) -> None:
    file = _image()
    user: Any = User.objects.create_user("viewer", password="x", is_staff=True)
    user.user_permissions.add(Permission.objects.get(codename="view_filemodel"))
    client = Client()
    client.force_login(user)
    url = reverse("admin:mcms_files_filemodel_change", args=[file.pk])

    page = client.get(url)
    posted = client.post(url, {"alt_text": "x", "focal_x": "1", "focal_y": "1"})

    assert page.status_code == 200
    assert b"Save details" not in page.content
    assert posted.status_code == 403


def test_the_library_finds_the_image_behind_a_url(db: None) -> None:
    file = _image(alt_text="A red bicycle", focal_x=20, width=1000, height=500)
    url = _manager().get_url(file.storage_key)

    details = LibraryImages().image_for_url(url)

    assert details is not None
    assert details.alt_text == "A red bicycle"
    assert details.focal_point == "20% 50%"
    assert (details.width, details.height) == (1000, 500)
    assert LibraryImages().image_for_url("/media/mcms/unknown.jpg") is None
    assert LibraryImages().image_for_url("https://example.com/a.jpg") is None


def test_an_uploaded_image_gets_its_size_and_copies(admin_client: Client) -> None:
    image = pytest.importorskip("PIL.Image")
    buffer = io.BytesIO()
    image.new("RGB", (1000, 400), (10, 20, 30)).save(buffer, format="JPEG")
    upload = SimpleUploadedFile("wide.jpg", buffer.getvalue())

    response = admin_client.post(
        reverse("mcms_files:file_picker_upload"), {"file": upload}
    )

    assert response.status_code == 200
    data = response.json()["file"]
    assert (data["width"], data["height"]) == (1000, 400)
    file = FileModel.objects.get()
    assert [copy["width"] for copy in file.metadata["renditions"]] == [480, 800]
    manager = _manager()
    for copy in file.metadata["renditions"]:
        assert manager.storage.exists(copy["key"])

    manager.delete(file.id)

    for copy in file.metadata["renditions"]:
        assert not manager.storage.exists(copy["key"])
    storage: Any = manager.storage
    assert not (storage.root / "renditions" / str(file.id)).exists()


def test_the_command_rebuilds_images_without_a_size(db: None) -> None:
    from django.core.management import call_command

    image = pytest.importorskip("PIL.Image")
    buffer = io.BytesIO()
    image.new("RGB", (900, 300)).save(buffer, format="PNG")
    file = _image(mime_type="image/png")
    _manager().storage.save(file.storage_key, io.BytesIO(buffer.getvalue()))
    out = io.StringIO()

    call_command("mcms_images", "rebuild", "--missing", stdout=out)
    call_command("mcms_images", "status", stdout=out)

    file.refresh_from_db()
    assert (file.width, file.height) == (900, 300)
    assert [copy["width"] for copy in file.metadata["renditions"]] == [480, 800]
    assert "Rebuilt 1 image(s); 1 could be read." in out.getvalue()
    assert "1 image(s): 1 with a known size, 1 with smaller copies." in out.getvalue()
