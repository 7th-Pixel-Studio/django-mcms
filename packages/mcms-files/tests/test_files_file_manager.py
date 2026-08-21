from io import BytesIO
from pathlib import Path

import pytest

from mcms_files import File
from mcms_files.manager import FileManager
from mcms_files.repository import FileRepository
from mcms_files.storage import LocalFileStorage
from mcms_files.exceptions import FileNotFoundError


def create_file() -> File:
    return File(
        name="hero.jpg",
        mime_type="image/jpeg",
        size=11,
        storage_key="images/hero.jpg",
    )


def create_manager(tmp_path  = Path(__file__).resolve().parent) -> FileManager:
    repository = FileRepository()

    storage = LocalFileStorage(
        root=tmp_path / "files",
        base_url="/media",
    )

    return FileManager(
        repository=repository,
        storage=storage,
    )


@pytest.mark.django_db
def test_create_file(tmp_path  = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    result = manager.create(
        file,
        BytesIO(b"hello world"),
    )

    assert result.id == file.id
    assert result.name == file.name
    assert result.mime_type == file.mime_type
    assert result.size == file.size
    assert result.storage_key == file.storage_key


@pytest.mark.django_db
def test_create_file_stores_content(tmp_path  = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    with manager.storage.open(file.storage_key) as content:
        assert content.read() == b"hello world"


@pytest.mark.django_db
def test_create_file_persists_metadata(tmp_path = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    persisted = manager.repository.get(file.id)

    assert persisted.id == file.id
    assert persisted.name == file.name
    assert persisted.mime_type == file.mime_type
    assert persisted.size == file.size
    assert persisted.storage_key == file.storage_key


@pytest.mark.django_db
def test_create_file_removes_storage_when_repository_fails(
    tmp_path = Path(__file__).resolve().parent,
):
    class FailingRepository(FileRepository):

        def create(self, file):
            raise RuntimeError("Database failure")

    storage = LocalFileStorage(
        root=tmp_path / "files",
        base_url="/media",
    )

    manager = FileManager(
        repository=FailingRepository(),
        storage=storage,
    )

    file = create_file()

    with pytest.raises(RuntimeError):
        manager.create(
            file,
            BytesIO(b"hello world"),
        )

    assert not storage.exists(file.storage_key)


@pytest.mark.django_db
def test_archive_file(tmp_path = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    file.archive()

    result = manager.archive(file)

    assert result.status == file.status
    assert result.status.value == "archived"


@pytest.mark.django_db
def test_archive_file_keeps_physical_file(tmp_path = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    manager.archive(file)

    assert manager.storage.exists(file.storage_key)


@pytest.mark.django_db
def test_purge_file(tmp_path = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    manager.purge(file)

    assert not manager.storage.exists(file.storage_key)


@pytest.mark.django_db
def test_purge_file_removes_persistence(tmp_path = Path(__file__).resolve().parent):
    manager = create_manager(tmp_path)
    file = create_file()

    manager.create(
        file,
        BytesIO(b"hello world"),
    )

    manager.purge(file)

    with pytest.raises(FileNotFoundError):
        manager.repository.get(file.id)