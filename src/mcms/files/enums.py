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
    """

    DOCUMENT = "document"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    OTHER = "file"
