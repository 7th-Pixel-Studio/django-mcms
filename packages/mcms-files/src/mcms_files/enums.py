from enum import StrEnum


class FileStatus(StrEnum):
    """
    Represents the lifecycle state of a managed file.
    """

    ACTIVE = "active"
    ARCHIVED = "archived"