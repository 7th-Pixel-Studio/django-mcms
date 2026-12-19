"""Lifecycle states and categories of files."""

from enum import StrEnum


class FileStatus(StrEnum):
    """
    Represents the lifecycle state of a managed file.
    """

    ACTIVE = "active"
    ARCHIVED = "archived"


class FileCategory(StrEnum):
    """
    High-level category used when presenting files in the CMS.

    The category comes from the MIME type (see :attr:`File.category`); files
    that are not images, videos or audio are documents. ``OTHER`` is kept for
    records stored by earlier versions.
    """

    DOCUMENT = "document"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    OTHER = "file"
