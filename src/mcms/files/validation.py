"""
Checks applied to every uploaded file before it is stored.

The file type is decided from the file name's extension against an allow-list,
never from the ``Content-Type`` the browser sends, which the uploader controls.
Types that browsers can execute when the file is opened directly (HTML,
JavaScript, and SVG, which may contain scripts) are not allowed by default.

Settings
--------
``MCMS_FILES_MAX_UPLOAD_SIZE``
    Largest accepted file in bytes. Default: 20 MiB.
``MCMS_FILES_ALLOWED_EXTENSIONS``
    Replaces the default allow-list. A collection of lowercase extensions
    including the dot, e.g. ``{".jpg", ".pdf"}``.
``MCMS_FILES_ALLOW_SVG``
    Set to ``True`` to accept ``.svg`` files. Only do this if every uploader
    is trusted, because an SVG can run scripts when opened.
"""

from __future__ import annotations

import mimetypes
from collections.abc import Collection
from pathlib import PurePath
from typing import Protocol

from django.conf import settings

from mcms.files.exceptions import InvalidFileError

#: Default largest upload, in bytes (20 MiB).
DEFAULT_MAX_UPLOAD_SIZE: int = 20 * 1024 * 1024

#: Extensions accepted by default, grouped by the kind of file.
DEFAULT_ALLOWED_EXTENSIONS: frozenset[str] = frozenset(
    {
        # Images
        ".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".ico",
        # Documents
        ".pdf", ".txt", ".csv", ".doc", ".docx", ".xls", ".xlsx",
        ".ppt", ".pptx", ".odt", ".ods", ".odp", ".rtf",
        # Video
        ".mp4", ".webm", ".mov", ".m4v", ".ogv",
        # Audio
        ".mp3", ".wav", ".ogg", ".oga", ".m4a", ".aac", ".flac",
        # Fonts
        ".woff", ".woff2", ".ttf", ".otf",
        # Archives
        ".zip",
    }
)  # fmt: skip

#: MIME types for extensions the standard library may not know.
_EXTRA_MIME_TYPES: dict[str, str] = {
    ".webp": "image/webp",
    ".avif": "image/avif",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".m4a": "audio/mp4",
    ".oga": "audio/ogg",
    ".ogv": "video/ogg",
    ".flac": "audio/flac",
}


class UploadLike(Protocol):
    """The parts of an uploaded file the checks need (Django's UploadedFile)."""

    @property
    def name(self) -> str | None:
        """The file name the browser sent."""
        ...

    @property
    def size(self) -> int | None:
        """The size in bytes."""
        ...


def allowed_extensions() -> frozenset[str]:
    """Return the extensions accepted under the current settings."""
    configured: Collection[str] | None = getattr(
        settings, "MCMS_FILES_ALLOWED_EXTENSIONS", None
    )
    extensions = (
        frozenset(extension.lower() for extension in configured)
        if configured is not None
        else DEFAULT_ALLOWED_EXTENSIONS
    )
    if getattr(settings, "MCMS_FILES_ALLOW_SVG", False):
        extensions = extensions | {".svg"}
    return extensions


def max_upload_size() -> int:
    """Return the largest accepted upload in bytes under the current settings."""
    return int(getattr(settings, "MCMS_FILES_MAX_UPLOAD_SIZE", DEFAULT_MAX_UPLOAD_SIZE))


def mime_type_for(name: str) -> str:
    """
    Return the MIME type for a file name, decided by its extension.

    Parameters
    ----------
    name:
        File name, e.g. ``"photo.JPG"``.

    Returns
    -------
    str
        The MIME type, or ``"application/octet-stream"`` when unknown.
    """
    extension = PurePath(name).suffix.lower()
    if extension in _EXTRA_MIME_TYPES:
        return _EXTRA_MIME_TYPES[extension]
    guessed, _encoding = mimetypes.guess_type(f"file{extension}")
    return guessed or "application/octet-stream"


def validate_upload(uploaded_file: UploadLike) -> None:
    """
    Check an uploaded file's name, type and size.

    Parameters
    ----------
    uploaded_file:
        The uploaded file, usually a Django ``UploadedFile``.

    Raises
    ------
    InvalidFileError
        If the file has no name, an extension that is not allowed, or is too
        large. The message says which, and is safe to show to the uploader.
    """
    name = uploaded_file.name or ""
    if not name.strip():
        raise InvalidFileError("The uploaded file has no name.")

    extension = PurePath(name).suffix.lower()
    if extension not in allowed_extensions():
        shown = extension or "(none)"
        raise InvalidFileError(
            f"'{name}': files of type '{shown}' cannot be uploaded. "
            "Allowed types: " + ", ".join(sorted(allowed_extensions())) + "."
        )

    limit = max_upload_size()
    size = uploaded_file.size or 0
    if size > limit:
        raise InvalidFileError(
            f"'{name}' is {size / 1_048_576:.1f} MB; "
            f"the largest allowed upload is {limit / 1_048_576:.1f} MB."
        )
