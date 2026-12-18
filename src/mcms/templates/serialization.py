"""
Serialization utilities for MCMS templates.

This module provides JSON serialization and deserialization for
TemplateDefinition instances.

Template serialization deliberately delegates RenderTree serialization
to mcms_render's RenderTreeSerializer. mcms.templates therefore does not
define or duplicate the JSON representation of a RenderTree.
"""

import json
from typing import Any

from mcms.core.exceptions import MCMSError
from mcms.render.serialization import RenderTreeSerializer
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.exceptions import TemplateValidationError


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

        ``tree`` may be the serialized RenderTree as a JSON string (what
        :meth:`to_json` writes) or as an object.

        Raises:
            TemplateValidationError:
                If the JSON is invalid, a key is missing or has the wrong
                type, or the tree is invalid. The message says which.
        """
        try:
            payload = json.loads(data)
        except (TypeError, ValueError) as error:
            raise TemplateValidationError(
                f"The template is not valid JSON: {error}"
            ) from error
        if not isinstance(payload, dict):
            raise TemplateValidationError("A template must be a JSON object.")

        for key in ("identifier", "name", "kind"):
            if not isinstance(payload.get(key), str):
                raise TemplateValidationError(
                    f"The template's '{key}' must be a string."
                )
        description = payload.get("description", "")
        if not isinstance(description, str):
            raise TemplateValidationError(
                "The template's 'description' must be a string."
            )
        try:
            kind = TemplateKind(payload["kind"])
        except ValueError as error:
            allowed = ", ".join(kind.value for kind in TemplateKind)
            raise TemplateValidationError(
                f"The template's 'kind' must be one of: {allowed}."
            ) from error

        tree_data = payload.get("tree")
        try:
            if isinstance(tree_data, str):
                tree = self.render_tree_serializer.from_json(tree_data)
            elif isinstance(tree_data, dict):
                tree = self.render_tree_serializer.deserialize(tree_data)
            else:
                raise TemplateValidationError("The template has no 'tree'.")
        except TemplateValidationError:
            raise
        except (MCMSError, ValueError, TypeError, KeyError) as error:
            raise TemplateValidationError(
                f"The template's tree is invalid: {error}"
            ) from error

        return TemplateDefinition(
            identifier=payload["identifier"],
            name=payload["name"],
            kind=kind,
            description=description,
            tree=tree,
        )
