"""
Folders of the file library (M12a): paths stored on each file, shown in the
library and the picker, chosen on upload, and changed in bulk.
"""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from mcms.files.exceptions import InvalidFileError
from mcms.files.folders import all_folders, normalize_folder, subfolders
from mcms.files.models.file import FileModel

User = get_user_model()


@pytest.mark.parametrize(
    ("text", "folder"),
    [
        ("", ""),
        ("  ", ""),
        ("blog", "blog"),
        (" Blog / 2026/ ", "Blog/2026"),
        ("/a//b/", "a/b"),
        ("a\\b", "a/b"),
    ],
)
def test_folder_paths_are_tidied(text: str, folder: str) -> None:
    assert normalize_folder(text) == folder


@pytest.mark.parametrize("text", ["..", "a/./b", "a?b", "x" * 61, "a\x00b"])
def test_folder_names_that_are_not_allowed(text: str) -> None:
    with pytest.raises(InvalidFileError):
        normalize_folder(text)


def test_all_folders_include_the_folders_around_them() -> None:
    assert all_folders(["blog/2026", "Shop", "blog/2025/june"]) == [
        "blog",
        "blog/2025",
        "blog/2025/june",
        "blog/2026",
        "Shop",
    ]


def test_subfolders_are_the_folders_directly_inside() -> None:
    folders = ["blog", "blog/2025", "blog/2025/june", "blog/2026", "shop"]

    assert subfolders(folders, "") == ["blog", "shop"]
    assert subfolders(folders, "blog") == ["blog/2025", "blog/2026"]
    assert subfolders(folders, "shop") == []


def _file(name: str, folder: str = "") -> FileModel:
    return FileModel.objects.create(
        id=uuid.uuid4(),
        name=name,
        mime_type="text/plain",
        category="document",
        size=1,
        storage_key=f"{name}.txt",
        status="active",
        folder=folder,
    )


@pytest.fixture
def admin_client(db: None) -> Client:
    user: Any = User.objects.create_superuser("admin", "a@example.com", "x")
    client = Client()
    client.force_login(user)
    return client


def test_the_picker_lists_a_folder_and_the_folders_inside_it(
    admin_client: Client,
) -> None:
    _file("top")
    _file("post", "blog")
    _file("june", "blog/2025")
    _file("shop", "shop")
    url = reverse("mcms_files:file_picker")

    def names(folder: str) -> list[str]:
        data = admin_client.get(url, {"folder": folder}).json()
        return sorted(item["name"] for item in data["results"])

    assert names("") == ["june", "post", "shop", "top"]
    assert names("/") == ["top"]
    assert names("blog") == ["june", "post"]
    assert names("blog/2025") == ["june"]
    data = admin_client.get(url).json()
    assert data["folders"] == ["blog", "blog/2025", "shop"]
    assert data["results"][0]["folder"] in {"", "blog", "blog/2025", "shop"}


def test_the_picker_uploads_into_the_chosen_folder(admin_client: Client) -> None:
    upload = SimpleUploadedFile("notes.txt", b"hello")

    response = admin_client.post(
        reverse("mcms_files:file_picker_upload"),
        {"file": upload, "folder": " Blog / 2026 "},
    )

    assert response.status_code == 200
    assert response.json()["file"]["folder"] == "Blog/2026"
    assert FileModel.objects.get().folder == "Blog/2026"


def test_the_picker_refuses_a_folder_that_is_not_allowed(
    admin_client: Client,
) -> None:
    response = admin_client.post(
        reverse("mcms_files:file_picker_upload"),
        {"file": SimpleUploadedFile("a.txt", b"x"), "folder": "../up"},
    )

    assert response.status_code == 400
    assert not FileModel.objects.exists()


def test_the_library_uploads_into_a_folder(admin_client: Client) -> None:
    response = admin_client.post(
        reverse("admin:mcms_files_filemodel_add"),
        {"upload": SimpleUploadedFile("price.txt", b"1"), "folder": "shop/2026"},
    )

    assert response.status_code == 302
    assert FileModel.objects.get(name="price.txt").folder == "shop/2026"


def test_the_library_filters_by_folder(admin_client: Client) -> None:
    _file("top")
    _file("post", "blog")
    _file("june", "blog/2025")
    url = reverse("admin:mcms_files_filemodel_changelist")

    blog = admin_client.get(url, {"folder": "blog"})
    top = admin_client.get(url, {"folder": "/"})

    assert {item.file.name for item in blog.context["file_items"]} == {"post", "june"}
    assert {item.file.name for item in top.context["file_items"]} == {"top"}


def test_selected_files_move_to_a_folder(admin_client: Client) -> None:
    first, second, other = _file("a"), _file("b"), _file("c")

    response = admin_client.post(
        reverse("admin:mcms_files_filemodel_changelist"),
        {
            "action": "move_to_folder",
            "_selected_action": [str(first.pk), str(second.pk)],
            "folder": "archive/2024",
        },
    )

    assert response.status_code == 302
    assert set(FileModel.objects.filter(folder="archive/2024")) == {first, second}
    other.refresh_from_db()
    assert other.folder == ""


def test_moving_needs_the_change_permission(db: None) -> None:
    user: Any = User.objects.create_user("viewer", password="x", is_staff=True)
    user.user_permissions.add(Permission.objects.get(codename="view_filemodel"))
    client = Client()
    client.force_login(user)
    file = _file("a")

    response = client.post(
        reverse("admin:mcms_files_filemodel_changelist"),
        {"action": "move_to_folder", "_selected_action": [str(file.pk)], "folder": "x"},
    )

    assert response.status_code == 403
    file.refresh_from_db()
    assert file.folder == ""
