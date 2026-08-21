"""
Serialization utilities for MCMS pages.

This module is responsible for converting Page instances to and from
JSON-compatible dictionaries.

RenderTree serialization is delegated entirely to RenderTreeSerializer.
The pages package does not duplicate or reimplement RenderTree's
serialization format.
"""

from typing import Any
from uuid import UUID

from mcms_pages.enums import PageStatus
from mcms_pages.page import Page
from mcms_render import RenderTreeSerializer
from mcms_pages.exceptions import PageSerializationError


class PageSerializer:
    """
    Serialize and deserialize Page instances.

    The serializer handles page-level fields while delegating the
    serialization of the contained RenderTree to RenderTreeSerializer.
    """

    render_tree_serializer = RenderTreeSerializer()

    def to_json(self, page: Page) -> dict[str, Any]:
        """
        Serialize a Page to a JSON-compatible dictionary.

        Args:
            page:
                Page instance to serialize.

        Returns:
            A dictionary containing the complete serialized page.
        """

        try:
            render_tree = self.render_tree_serializer.to_json(
                page.render_tree,
            )
        except Exception as exc:
            raise PageSerializationError(
                "Failed to serialize the page's RenderTree."
            ) from exc

        return {
            "id": str(page.id),
            "identifier": page.identifier,
            "title": page.title,
            "slug": page.slug,
            "path": page.path,
            "status": page.status.value,
            "metadata": page.metadata,
            "render_tree": render_tree,
        }

    def from_json(self, data: dict[str, Any]) -> Page:
        """
        Deserialize a Page from a JSON-compatible dictionary.

        Args:
            data:
                Serialized page data.

        Returns:
            A reconstructed Page instance.

        Raises:
            PageSerializationError:
                If the supplied data cannot be converted into a Page.
        """

        try:
            page_id = UUID(data["id"])

            render_tree = self.render_tree_serializer.from_json(
                data["render_tree"],
            )

            status = PageStatus(data["status"])

            metadata = data.get("metadata", {})

            if not isinstance(metadata, dict):
                raise PageSerializationError(
                    "Page metadata must be a dictionary."
                )

            return Page(
                id=page_id,
                identifier=data["identifier"],
                title=data["title"],
                slug=data["slug"],
                path=data["path"],
                status=status,
                metadata=metadata,
                render_tree=render_tree,
            )

        except PageSerializationError:
            raise

        except (KeyError, TypeError, ValueError) as exc:
            raise PageSerializationError(
                "Invalid serialized page data."
            ) from exc