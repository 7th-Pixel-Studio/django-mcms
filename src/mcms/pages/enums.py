"""
Enumerations used by the MCMS pages package.
"""

from enum import StrEnum


class PageStatus(StrEnum):
    """
    Represents the lifecycle state of an MCMS page.

    A page starts as a draft, can be published when it is ready,
    and can subsequently be archived.
    """

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"
