"""
Files (M7a): error types, categories, uploads read from the upload itself,
the picker's order, and who may delete files in the library.
"""

from __future__ import annotations

import io
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from mcms.files.enums import FileCategory
from mcms.files.exceptions import (
    FileError,
    InvalidFileError,
    InvalidFileInfoError,
)
from mcms.files.file import File
from mcms.files.manager import FileManager
from mcms.files.models.file import FileModel
from mcms.files.storage.local import LocalFileStorage

User = get_user_model()


def test_invalid_file_info_is_an_invalid_file_error() -> None:
    with pytest.raises(InvalidFileError):
        File(name="", mime_type="text/plain", size=1, storage_key="k")
    assert issubclass(InvalidFileInfoError, FileError)


@pytest.mark.parametrize(
    ("mime_type", "category"),
    [
        ("image/png", FileCategory.IMAGE),
        ("video/mp4", FileCategory.VIDEO),
        ("audio/mpeg", FileCategory.AUDIO),
        ("application/pdf", FileCategory.DOCUMENT),
        ("application/octet-stream", FileCategory.DOCUMENT),
    ],
)
def test_category_comes_from_the_mime_type(
    mime_type: str, category: FileCategory
) -> None:
    file = File(name="x", mime_type=mime_type, size=1, storage_key="k")
    assert file.category is category
    assert file.is_document is (category is FileCategory.DOCUMENT)


class _Repository:
    """Records what is created; fails when asked."""

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.created: list[File] = []

    def create(self, file: File) -> File:
        if self.fail:
            raise RuntimeError("database down")
        self.created.append(file)
        return file


def test_uploads_are_read_from_the_upload_itself(tmp_path: Path) -> None:
    """Django's uploads (not only their ``.file``) can be stored."""
    storage = LocalFileStorage(root=tmp_path, base_url="/media/")
    manager = FileManager(repository=_Repository(), storage=storage)  # type: ignore[arg-type]
    upload = SimpleUploadedFile("a.txt", b"hello upload")
    file = File(name="a.txt", mime_type="text/plain", size=12, storage_key="k/a.txt")

    manager.create(file, upload)

    assert (tmp_path / "k" / "a.txt").read_bytes() == b"hello upload"
    assert manager.get_url("k/a.txt") == "/media/k/a.txt"


def test_a_failed_record_removes_the_stored_bytes(tmp_path: Path) -> None:
    storage = LocalFileStorage(root=tmp_path, base_url="/media")
    manager = FileManager(repository=_Repository(fail=True), storage=storage)  # type: ignore[arg-type]
    file = File(name="a.txt", mime_type="text/plain", size=3, storage_key="a.txt")

    with pytest.raises(RuntimeError):
        manager.create(file, io.BytesIO(b"abc"))

    assert not storage.exists("a.txt")


# --- With the database -------------------------------------------------------------------


def _record(name: str, minutes_ago: int) -> FileModel:
    model = FileModel.objects.create(
        id=uuid4(),
        name=name,
        mime_type="image/png",
        category="image",
        size=1,
        storage_key=f"{name}.png",
        status="active",
    )
    FileModel.objects.filter(pk=model.pk).update(
        created_at=timezone.now() - timedelta(minutes=minutes_ago)
    )
    return model


@pytest.mark.django_db
def test_the_picker_lists_the_newest_files_first() -> None:
    superuser = User.objects.create_superuser(username="root", password="x")
    client = Client()
    client.force_login(superuser)
    for index, name in enumerate(["oldest", "middle", "newest"]):
        _record(name, minutes_ago=30 - index * 10)

    data = client.get(reverse("mcms_files:file_picker")).json()

    assert [item["name"] for item in data["results"]] == ["newest", "middle", "oldest"]


@pytest.mark.django_db
def test_deleting_from_the_library_needs_the_delete_permission() -> None:
    viewer = User.objects.create_user(username="viewer", password="x", is_staff=True)
    viewer.user_permissions.add(
        Permission.objects.get(
            codename="view_filemodel", content_type__app_label="mcms_files"
        )
    )
    client = Client()
    client.force_login(viewer)
    model = _record("kept", minutes_ago=1)
    changelist = reverse("admin:mcms_files_filemodel_changelist")

    for action in ("delete_selected", "confirm_delete_selected"):
        response = client.post(
            changelist, {"action": action, "_selected_action": [str(model.pk)]}
        )
        assert response.status_code == 403

    assert FileModel.objects.filter(pk=model.pk).exists()


@pytest.mark.django_db
def test_bad_ids_in_a_bulk_delete_are_ignored() -> None:
    superuser = User.objects.create_superuser(username="root", password="x")
    client = Client()
    client.force_login(superuser)
    model = _record("gone", minutes_ago=1)

    response = client.post(
        reverse("admin:mcms_files_filemodel_changelist"),
        {
            "action": "confirm_delete_selected",
            "_selected_action": [str(model.pk), "not-a-uuid"],
        },
        follow=True,
    )

    assert b"1 file(s) deleted." in response.content
    assert not FileModel.objects.filter(pk=model.pk).exists()
