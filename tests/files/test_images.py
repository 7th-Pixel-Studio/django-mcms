"""
Images (M12a): sizes, smaller copies for srcset, and how a page shows a
library image. Needs Pillow (the ``images`` extra); the tests without it
check that images are kept as they are.
"""

from __future__ import annotations

import io
from pathlib import Path
from uuid import uuid4

import pytest

from mcms.files import images
from mcms.files.file import File
from mcms.files.images import (
    DEFAULT_SIZES,
    image_details,
    process_image,
    rendition_key,
    renditions_of,
)
from mcms.files.storage.local import LocalFileStorage

PIL = pytest.importorskip("PIL", reason="needs Pillow (django-mcms[images])")
from PIL import Image  # noqa: E402


def _image_bytes(size: tuple[int, int], fmt: str = "JPEG", **save: object) -> bytes:
    mode = "RGBA" if fmt == "PNG" else "RGB"
    image = Image.new(mode, size, (200, 80, 40, 100)[: len(mode)])
    buffer = io.BytesIO()
    image.save(buffer, format=fmt, **save)
    return buffer.getvalue()


def _stored(
    tmp_path: Path, data: bytes, mime_type: str = "image/jpeg", name: str = "a.jpg"
) -> tuple[File, LocalFileStorage]:
    storage = LocalFileStorage(root=tmp_path, base_url="/media")
    file = File(
        name=name, mime_type=mime_type, size=len(data), storage_key=f"{uuid4()}.x"
    )
    storage.save(file.storage_key, io.BytesIO(data))
    return file, storage


def test_copies_are_made_for_each_narrower_width(tmp_path: Path) -> None:
    file, storage = _stored(tmp_path, _image_bytes((1300, 650)))

    file = process_image(file, storage)

    assert (file.width, file.height) == (1300, 650)
    copies = renditions_of(file)
    assert [(copy.width, copy.height) for copy in copies] == [
        (480, 240),
        (800, 400),
        (1200, 600),
    ]
    for copy in copies:
        assert copy.key == rendition_key(file, copy.width)
        with Image.open(tmp_path / copy.key) as stored:
            assert stored.format == "WEBP"
            assert stored.size == (copy.width, copy.height)


def test_a_small_image_has_a_size_but_no_copies(tmp_path: Path) -> None:
    file, storage = _stored(tmp_path, _image_bytes((300, 200)))

    file = process_image(file, storage)

    assert (file.width, file.height) == (300, 200)
    assert renditions_of(file) == []
    assert image_details(file, lambda key: f"/media/{key}").srcset == ""  # type: ignore[union-attr]


def test_a_transparent_png_keeps_its_transparency(tmp_path: Path) -> None:
    file, storage = _stored(
        tmp_path, _image_bytes((900, 900), "PNG"), "image/png", "a.png"
    )

    file = process_image(file, storage)

    with Image.open(tmp_path / renditions_of(file)[0].key) as copy:
        assert copy.mode == "RGBA"


def test_a_photo_taken_sideways_is_measured_as_shown(tmp_path: Path) -> None:
    exif = Image.Exif()
    exif[0x0112] = 6  # turned 90°: browsers show it 600 wide, 1000 high
    file, storage = _stored(tmp_path, _image_bytes((1000, 600), exif=exif))

    file = process_image(file, storage)

    assert (file.width, file.height) == (600, 1000)
    assert [(c.width, c.height) for c in renditions_of(file)] == [(480, 800)]


def test_a_gif_gets_its_size_only(tmp_path: Path) -> None:
    file, storage = _stored(
        tmp_path, _image_bytes((1000, 500), "GIF"), "image/gif", "a.gif"
    )

    file = process_image(file, storage)

    assert (file.width, file.height) == (1000, 500)
    assert renditions_of(file) == []


def test_an_unreadable_image_is_kept_as_it_is(tmp_path: Path) -> None:
    file, storage = _stored(tmp_path, b"not an image")

    file = process_image(file, storage)

    assert file.width is None
    assert renditions_of(file) == []


def test_an_image_over_the_pixel_limit_is_not_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(images, "max_pixels", lambda: 1000)
    file, storage = _stored(tmp_path, _image_bytes((900, 900)))

    file = process_image(file, storage)

    assert file.width is None
    assert renditions_of(file) == []


def test_without_pillow_nothing_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(images, "pillow_available", lambda: False)
    file, storage = _stored(tmp_path, _image_bytes((1300, 650)))

    file = process_image(file, storage)

    assert file.width is None
    assert not (tmp_path / "renditions").exists()


def test_rebuilding_replaces_the_copies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    file, storage = _stored(tmp_path, _image_bytes((1300, 650)))
    file = process_image(file, storage)
    monkeypatch.setattr(images, "image_widths", lambda: (640,))

    file = process_image(file, storage)

    assert [copy.width for copy in renditions_of(file)] == [640]
    assert not (tmp_path / rendition_key(file, 480)).exists()


def test_the_details_list_the_copies_and_the_original(tmp_path: Path) -> None:
    file, storage = _stored(tmp_path, _image_bytes((1300, 650)))
    file = process_image(file, storage)
    file.alt_text = "A red square"
    file.focal_x, file.focal_y = 30, 70

    details = image_details(file, lambda key: f"/media/{key}")

    assert details is not None
    assert details.srcset == ", ".join(
        [
            f"/media/{rendition_key(file, 480)} 480w",
            f"/media/{rendition_key(file, 800)} 800w",
            f"/media/{rendition_key(file, 1200)} 1200w",
            f"/media/{file.storage_key} 1300w",
        ]
    )
    assert details.sizes == DEFAULT_SIZES
    assert (details.width, details.height) == (1300, 650)
    assert details.alt_text == "A red square"
    assert details.focal_point == "30% 70%"


def test_a_document_has_no_image_details() -> None:
    file = File(name="a.pdf", mime_type="application/pdf", size=1, storage_key="k")

    assert image_details(file, str) is None


def test_the_centre_is_not_written_as_a_focal_point() -> None:
    file = File(name="a.svg", mime_type="image/svg+xml", size=1, storage_key="k")

    details = image_details(file, str)

    assert details is not None
    assert details.focal_point == ""
    assert details.srcset == ""


def test_a_storage_finds_the_key_of_its_urls(tmp_path: Path) -> None:
    storage = LocalFileStorage(root=tmp_path, base_url="/media/")

    assert storage.key_for_url("/media/abc.jpg") == "abc.jpg"
    assert storage.key_for_url("/media/abc.jpg?v=2#top") == "abc.jpg"
    assert storage.key_for_url("/media/") is None
    assert storage.key_for_url("/static/abc.jpg") is None
    assert storage.key_for_url("https://example.com/media/abc.jpg") is None
