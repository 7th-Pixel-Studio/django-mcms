from io import BytesIO

import pytest

from mcms.files.exceptions import FileStorageError
from mcms.files.storage import LocalFileStorage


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


def test_delete_removes_the_folders_it_leaves_empty(tmp_path):
    storage = LocalFileStorage(root=tmp_path / "files", base_url="/media")
    storage.save("renditions/abc/480w.webp", BytesIO(b"a"))
    storage.save("renditions/abc/800w.webp", BytesIO(b"b"))
    storage.save("renditions/def/480w.webp", BytesIO(b"c"))

    storage.delete("renditions/abc/480w.webp")
    assert (tmp_path / "files" / "renditions" / "abc").is_dir()  # not empty yet

    storage.delete("renditions/abc/800w.webp")
    assert not (tmp_path / "files" / "renditions" / "abc").exists()
    assert (tmp_path / "files" / "renditions" / "def").is_dir()

    storage.delete("renditions/def/480w.webp")
    assert not (tmp_path / "files" / "renditions").exists()
    assert (tmp_path / "files").is_dir()  # the root stays


def test_deleting_a_file_at_the_root_keeps_the_root(tmp_path):
    storage = LocalFileStorage(root=tmp_path / "files", base_url="/media")
    storage.save("a.txt", BytesIO(b"a"))

    storage.delete("a.txt")
    storage.delete("missing/b.txt")

    assert (tmp_path / "files").is_dir()
