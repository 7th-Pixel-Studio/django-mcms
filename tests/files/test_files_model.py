import pytest

from mcms.files import File
from mcms.files.exceptions import FileNotFoundError
from mcms.files.repository import FileRepository


@pytest.fixture
def repository():
    return FileRepository()


def create_file() -> File:
    return File(
        name="hero.jpg",
        mime_type="image/jpeg",
        size=1024,
        storage_key="images/hero.jpg",
    )


@pytest.mark.django_db
def test_create(repository):
    file = create_file()

    result = repository.create(file)

    assert result.id == file.id
    assert result.name == "hero.jpg"


@pytest.mark.django_db
def test_get(repository):
    file = create_file()

    repository.create(file)

    result = repository.get(file.id)

    assert result.id == file.id
    assert result.name == file.name
    assert result.storage_key == file.storage_key


@pytest.mark.django_db
def test_save(repository):
    file = create_file()

    repository.create(file)

    file.name = "updated.jpg"

    result = repository.save(file)

    assert result.name == "updated.jpg"


@pytest.mark.django_db
def test_get_missing_file(repository):
    import uuid

    with pytest.raises(FileNotFoundError):
        repository.get(uuid.uuid4())


@pytest.mark.django_db
def test_delete(repository):
    file = create_file()

    repository.create(file)

    repository.delete(file.id)

    with pytest.raises(FileNotFoundError):
        repository.get(file.id)
