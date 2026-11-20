from io import BytesIO

import pytest

from mcms_files.exceptions import FileStorageError
from mcms_files.storage import LocalFileStorage


def create_storage(tmp_path):
    return LocalFileStorage(
        root=tmp_path / "files",
        base_url="/media",
    )


def test_save_file(tmp_path):
    storage = create_storage(tmp_path)

    storage.save(
        "images/hero.jpg",
        BytesIO(b"hello world"),
    )

    assert storage.exists("images/hero.jpg")


def test_open_file(tmp_path):
    storage = create_storage(tmp_path)

    storage.save(
        "images/hero.jpg",
        BytesIO(b"hello world"),
    )

    with storage.open("images/hero.jpg") as file:
        assert file.read() == b"hello world"


def test_delete_file(tmp_path):
    storage = create_storage(tmp_path)

    storage.save(
        "images/hero.jpg",
        BytesIO(b"hello world"),
    )

    storage.delete("images/hero.jpg")

    assert not storage.exists("images/hero.jpg")


def test_save_creates_parent_directories(tmp_path):
    storage = create_storage(tmp_path)

    storage.save(
        "images/2026/hero.jpg",
        BytesIO(b"hello world"),
    )

    assert storage.exists("images/2026/hero.jpg")


def test_url(tmp_path):
    storage = create_storage(tmp_path)

    assert (
        storage.url(
            "images/hero.jpg",
        )
        == "/media/images/hero.jpg"
    )


def test_storage_key_cannot_escape_root(tmp_path):
    storage = create_storage(tmp_path)

    with pytest.raises(FileStorageError):
        storage.save(
            "../outside.txt",
            BytesIO(b"malicious"),
        )
