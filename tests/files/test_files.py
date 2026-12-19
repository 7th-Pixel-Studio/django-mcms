import pytest

from mcms.files import File, FileStatus
from mcms.files.exceptions import InvalidFileInfoError


def create_file() -> File:
    return File(
        name="hero-image.jpg",
        mime_type="image/jpeg",
        size=1024,
        storage_key="uploads/hero-image.jpg",
    )


def test_file_creation() -> None:
    file = create_file()

    assert file.name == "hero-image.jpg"
    assert file.mime_type == "image/jpeg"
    assert file.size == 1024
    assert file.storage_key == "uploads/hero-image.jpg"
    assert file.status is FileStatus.ACTIVE


def test_file_extension() -> None:
    file = create_file()

    assert file.extension == "jpg"


def test_file_is_image() -> None:
    file = create_file()

    assert file.is_image is True


def test_file_archive() -> None:
    file = create_file()

    file.archive()

    assert file.status is FileStatus.ARCHIVED


def test_file_activate() -> None:
    file = create_file()

    file.archive()
    file.activate()

    assert file.status is FileStatus.ACTIVE


def test_file_rejects_negative_size() -> None:
    with pytest.raises(InvalidFileInfoError):
        File(
            name="document.pdf",
            mime_type="application/pdf",
            size=-1,
            storage_key="documents/document.pdf",
        )
