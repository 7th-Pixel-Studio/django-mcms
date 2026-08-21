from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from mcms_files.enums import FileStatus
from mcms_files.exceptions import InvalidFileInfoError

@dataclass
class File:
    """
    Represents a file managed by MCMS.

    File represents the CMS-level asset and does not know about
    the physical storage backend containing its bytes.
    """

    name: str
    mime_type: str
    size: int
    storage_key: str

    id: UUID = field(default_factory=uuid4)
    status: FileStatus = FileStatus.ACTIVE
    metadata: dict[str, object] = field(default_factory=dict)

    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.name:
            raise InvalidFileInfoError("File name cannot be empty.")

        if not self.mime_type:
            raise InvalidFileInfoError("File MIME type cannot be empty.")

        if not self.storage_key:
            raise InvalidFileInfoError("File storage key cannot be empty.")

        if self.size < 0:
            raise InvalidFileInfoError("File size cannot be negative.")

    @property
    def extension(self) -> str:
        """
        Return the file extension without the leading dot.
        """

        if "." not in self.name:
            return ""

        return self.name.rsplit(".", 1)[1].lower()

    @property
    def is_image(self) -> bool:
        """
        Return whether the file is an image based on its MIME type.
        """

        return self.mime_type.startswith("image/")

    def archive(self) -> None:
        """
        Archive the file.
        """

        self.status = FileStatus.ARCHIVED

    def activate(self) -> None:
        """
        Make the file active.
        """

        self.status = FileStatus.ACTIVE