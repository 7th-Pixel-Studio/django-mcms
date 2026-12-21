"""
Image sizes, smaller copies and what a page needs to show an image well.

With Pillow installed (``pip install "django-mcms[images]"``), each uploaded
JPEG, PNG or WebP image gets smaller copies ("renditions") in WebP, one for
each width in ``MCMS_IMAGE_WIDTHS`` narrower than the image. The original is
never changed. Pages then list the copies in ``srcset`` and the browser picks
the smallest one that is sharp on its screen. Without Pillow, images are shown
at their original size, as before; nothing else changes.

Settings
--------
``MCMS_IMAGE_WIDTHS``
    Widths of the copies, in pixels. Default: 480, 800, 1200, 1600, 2400.
``MCMS_IMAGE_QUALITY``
    WebP quality of the copies, 1 to 100. Default: 80.
``MCMS_IMAGE_MAX_PIXELS``
    Larger images (width × height) are stored but not read: no size and no
    copies. Protects the server from images made to use up its memory.
    Default: 50 million (for example 8660 × 5773).

The copies are stored next to the files, under ``renditions/<file id>/``, and
deleted with their file. ``manage.py mcms_images rebuild`` makes them for
images uploaded before Pillow was installed, or after the settings change.
"""

from __future__ import annotations

import importlib.util
import io
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final

from django.conf import settings

from mcms.files.file import File

if TYPE_CHECKING:
    from mcms.files.storage.base import FileStorage

logger = logging.getLogger(__name__)

#: Default widths of the smaller copies, in pixels.
DEFAULT_WIDTHS: Final[tuple[int, ...]] = (480, 800, 1200, 1600, 2400)

#: Default WebP quality of the copies.
DEFAULT_QUALITY: Final[int] = 80

#: Default largest image that is read, in pixels (width × height).
DEFAULT_MAX_PIXELS: Final[int] = 50_000_000

#: Image types that get smaller copies. GIF (often animated), SVG (drawn at
#: any size), ICO and AVIF are shown as they are.
RESIZABLE_TYPES: Final[frozenset[str]] = frozenset(
    {"image/jpeg", "image/png", "image/webp"}
)

#: Image types whose size is read. Others (SVG, ICO, AVIF) are shown as
#: they are, without a size.
READABLE_TYPES: Final[frozenset[str]] = RESIZABLE_TYPES | {"image/gif"}

#: Where a file's copies are stored: ``renditions/<file id>/<width>w.webp``.
RENDITIONS_FOLDER: Final[str] = "renditions"

#: The key in ``File.metadata`` listing the copies.
RENDITIONS_KEY: Final[str] = "renditions"

#: ``sizes`` written with ``srcset``: lazy images are sized from their layout
#: (``auto``), others take the screen's width.
DEFAULT_SIZES: Final[str] = "auto, 100vw"


def pillow_available() -> bool:
    """Whether Pillow is installed."""
    return importlib.util.find_spec("PIL") is not None


def image_widths() -> tuple[int, ...]:
    """The widths of the copies, from ``MCMS_IMAGE_WIDTHS``: positive, sorted, unique."""
    configured: Sequence[int] = getattr(settings, "MCMS_IMAGE_WIDTHS", DEFAULT_WIDTHS)
    return tuple(sorted({int(width) for width in configured if int(width) > 0}))


def image_quality() -> int:
    """The WebP quality of the copies, from ``MCMS_IMAGE_QUALITY`` (1 to 100)."""
    quality = int(getattr(settings, "MCMS_IMAGE_QUALITY", DEFAULT_QUALITY))
    return min(max(quality, 1), 100)


def max_pixels() -> int:
    """The largest image that is read, from ``MCMS_IMAGE_MAX_PIXELS``."""
    return int(getattr(settings, "MCMS_IMAGE_MAX_PIXELS", DEFAULT_MAX_PIXELS))


def rendition_key(file: File, width: int) -> str:
    """Return the storage key of ``file``'s copy ``width`` pixels wide."""
    return f"{RENDITIONS_FOLDER}/{file.id}/{width}w.webp"


@dataclass(frozen=True, slots=True)
class Rendition:
    """One smaller copy of an image."""

    width: int
    height: int
    key: str

    def as_data(self) -> dict[str, object]:
        """Return the copy as stored in ``File.metadata``."""
        return {"width": self.width, "height": self.height, "key": self.key}


def renditions_of(file: File) -> list[Rendition]:
    """Return the copies recorded on ``file``, narrowest first."""
    found: list[Rendition] = []
    stored = file.metadata.get(RENDITIONS_KEY)
    if not isinstance(stored, list):
        return found
    for item in stored:
        if not isinstance(item, dict):
            continue
        width, height, key = item.get("width"), item.get("height"), item.get("key")
        if isinstance(width, int) and isinstance(height, int) and isinstance(key, str):
            found.append(Rendition(width, height, key))
    return sorted(found, key=lambda rendition: rendition.width)


def process_image(file: File, storage: FileStorage) -> File:
    """
    Read ``file``'s size and make its smaller copies; return the updated file.

    Old copies are deleted first. Nothing is raised: an image Pillow cannot
    read (or Pillow missing) is kept as it is, without a size or copies, and
    the reason is logged.
    """
    if file.mime_type not in READABLE_TYPES or not pillow_available():
        return file
    delete_renditions(file, storage)
    file.metadata = {
        key: value for key, value in file.metadata.items() if key != RENDITIONS_KEY
    }
    try:
        size, renditions = _read_and_resize(file, storage)
    except Exception:
        logger.warning(
            "MCMS could not read the image %s (%s); it is shown at its original size.",
            file.name,
            file.id,
            exc_info=True,
        )
        return file
    if size is not None:
        file.width, file.height = size
    if renditions:
        file.metadata = {
            **file.metadata,
            RENDITIONS_KEY: [rendition.as_data() for rendition in renditions],
        }
    return file


def _read_and_resize(
    file: File, storage: FileStorage
) -> tuple[tuple[int, int] | None, list[Rendition]]:
    """Return the image's size (as shown) and its new copies."""
    from PIL import Image, ImageOps

    limit = max_pixels()
    # Pillow reads the size from the header without decoding the pixels.
    with storage.open(file.storage_key) as stream:
        image: Any = Image.open(stream)
        width, height = image.size
        if width * height > limit:
            logger.warning(
                "The image %s is %d × %d pixels, over MCMS_IMAGE_MAX_PIXELS; it "
                "is shown at its original size.",
                file.name,
                width,
                height,
            )
            return None, []
        # Phones store photos sideways with an "orientation" tag; browsers
        # turn them, so the size and the copies are taken turned too.
        orientation = image.getexif().get(0x0112, 1)
        if orientation in (5, 6, 7, 8):
            width, height = height, width
        if file.mime_type not in RESIZABLE_TYPES or getattr(
            image, "is_animated", False
        ):
            return (width, height), []
        image = ImageOps.exif_transpose(image)
        if image.mode not in ("RGB", "RGBA"):
            has_alpha = image.mode in ("LA", "PA", "P") and (
                image.mode != "P" or "transparency" in image.info
            )
            image = image.convert("RGBA" if has_alpha else "RGB")
        renditions = []
        quality = image_quality()
        for target in image_widths():
            if target >= width:
                break
            target_height = max(1, round(height * target / width))
            copy = image.resize((target, target_height), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            copy.save(buffer, format="WEBP", quality=quality, method=4)
            buffer.seek(0)
            key = rendition_key(file, target)
            storage.save(key, buffer)
            renditions.append(Rendition(target, target_height, key))
        return (width, height), renditions


def delete_renditions(file: File, storage: FileStorage) -> None:
    """Delete ``file``'s copies (those recorded, and any of the current widths)."""
    if not file.is_image:
        return
    keys = {rendition.key for rendition in renditions_of(file)}
    keys |= {rendition_key(file, width) for width in image_widths()}
    for key in keys:
        try:
            storage.delete(key)
        except Exception:
            logger.warning("MCMS could not delete the image copy %s.", key)


@dataclass(frozen=True, slots=True)
class ImageDetails:
    """What a page needs to show a library image well (see :class:`ImageLibrary`)."""

    #: ``url 480w, url 800w, …``; empty without copies.
    srcset: str
    #: The ``sizes`` to write with ``srcset``.
    sizes: str
    width: int | None
    height: int | None
    alt_text: str
    focal_x: int
    focal_y: int

    @property
    def focal_point(self) -> str:
        """The focal point as a CSS position (``"30% 20%"``); ``""`` for the centre."""
        if (self.focal_x, self.focal_y) == (50, 50):
            return ""
        return f"{self.focal_x}% {self.focal_y}%"


def image_details(file: File, url_for: Any) -> ImageDetails | None:
    """
    Return how to show ``file`` (``None`` when it is not an image).

    ``url_for`` turns a storage key into its URL.
    """
    if not file.is_image:
        return None
    candidates = [
        f"{url_for(rendition.key)} {rendition.width}w"
        for rendition in renditions_of(file)
    ]
    if candidates and file.width:
        candidates.append(f"{url_for(file.storage_key)} {file.width}w")
    srcset = ", ".join(candidates) if len(candidates) > 1 else ""
    return ImageDetails(
        srcset=srcset,
        sizes=DEFAULT_SIZES if srcset else "",
        width=file.width,
        height=file.height,
        alt_text=file.alt_text,
        focal_x=file.focal_x,
        focal_y=file.focal_y,
    )
