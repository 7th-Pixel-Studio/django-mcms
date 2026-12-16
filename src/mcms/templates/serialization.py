"""
Serialization utilities for MCMS templates.

This module provides JSON serialization and deserialization for
TemplateDefinition instances.

Template serialization deliberately delegates RenderTree serialization
to mcms_render's RenderTreeSerializer. mcms.templates therefore does not
define or duplicate the JSON representation of a RenderTree.
"""

from typing import Any

from mcms.render.serialization import RenderTreeSerializer
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


class TemplateSerializer:
    """
    Serializes and deserializes TemplateDefinition instances.

    The template serializer owns only the JSON representation of
    template-level metadata. Serialization of the underlying RenderTree
    is delegated to RenderTreeSerializer.
    """

    render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

    def to_json(self, template: TemplateDefinition) -> str:
        """
        Serialize a template definition to JSON.

        The resulting JSON contains the template metadata together with
        the serialized RenderTree.

        Args:
            template:
                The template definition to serialize.

        Returns:
            A JSON string representing the template.
        """
        import json

        data: dict[str, Any] = {
            "identifier": template.identifier,
            "name": template.name,
            "kind": template.kind.value,
            "description": template.description,
            "tree": self.render_tree_serializer.to_json(template.tree),
        }

        return json.dumps(data)

    def from_json(self, data: str) -> TemplateDefinition:
        """
        Deserialize a template definition from JSON.

        The RenderTree contained within the serialized template is
        reconstructed using RenderTreeSerializer.

        Args:
            data:
                A JSON string representing a TemplateDefinition.

        Returns:
            A reconstructed TemplateDefinition.

        Raises:
            ValueError:
                If the JSON is invalid or contains invalid template
                metadata.
        """
        import json

        payload: dict[str, Any] = json.loads(data)

        return TemplateDefinition(
            identifier=payload["identifier"],
            name=payload["name"],
            kind=TemplateKind(payload["kind"]),
            description=payload.get("description", ""),
            tree=self.render_tree_serializer.from_json(payload["tree"]),
        )
