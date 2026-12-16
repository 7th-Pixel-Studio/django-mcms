"""
The changes the editor can make to a render tree or a theme.

Tree operations are applied with :func:`apply_validated_tree_operation`, which
works on a **copy** of the tree and validates the result before handing it
back. The caller saves only the returned tree, so an operation that fails, or
would leave the tree or a node invalid, changes nothing.

Operations receive the request's JSON body. Bad input (a missing key, an id
that is not a UUID, an unknown component) raises
:class:`~mcms.editor.endpoints.EndpointError` with status 422, so the editor
shows a clear message instead of a 500.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, Protocol
from uuid import UUID

from mcms.core.event_codes import EventCode
from mcms.core.exceptions import MCMSError
from mcms.design.theme import Theme
from mcms.editor.endpoints import EndpointError
from mcms.render.node import RenderNode
from mcms.render.protocols import ComponentLookup
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree

#: Tree operations the editor may send.
TREE_OPERATIONS = frozenset(
    {
        "add_child",
        "add_template",
        "update_node",
        "remove",
        "move",
        "reorder",
        "save",
        "publish",
    }
)

#: Theme operations ("sections") the editor may send.
THEME_SECTIONS = frozenset(
    {"token", "token_add", "breakpoint", "style", "style_add", "save"}
)


class TemplateLookup(Protocol):
    """What tree operations need from the template registry."""

    def get(self, name: str, /) -> Any:
        """Return the template registered as ``name`` (has a ``tree``)."""
        ...


_serializer = RenderTreeSerializer()


def invalid(message: str, *, node_id: UUID | str | None = None) -> EndpointError:
    """Return a 422 ``editor.operation_invalid`` error."""
    return EndpointError(
        422,
        EventCode.EDITOR_OPERATION_INVALID,
        message,
        node_id=str(node_id) if node_id is not None else None,
    )


def require(data: Mapping[str, Any], key: str) -> Any:
    """Return ``data[key]``; raise a 422 error naming the key if it is missing."""
    if key not in data:
        raise invalid(f"The request is missing '{key}'.")
    return data[key]


def require_uuid(data: Mapping[str, Any], key: str) -> UUID:
    """Return ``data[key]`` as a UUID; raise a 422 error if it is not one."""
    value = require(data, key)
    try:
        return UUID(str(value))
    except ValueError as error:
        raise invalid(f"'{key}' must be a node id, not {value!r}.") from error


def require_mapping(data: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    """Return ``data[key]``; raise a 422 error if it is not a JSON object."""
    value = require(data, key)
    if not isinstance(value, Mapping):
        raise invalid(f"'{key}' must be an object.")
    return value


def tree_operation_name(data: Mapping[str, Any]) -> str:
    """Return the request's tree operation; raise a 422 error if unknown."""
    operation = data.get("operation")
    if operation not in TREE_OPERATIONS:
        raise invalid(f"Unknown tree operation: {operation!r}.")
    return str(operation)


def apply_tree_operation(
    tree: RenderTree,
    operation: str,
    data: Mapping[str, Any],
    *,
    component_registry: ComponentLookup,
    template_registry: TemplateLookup,
) -> list[UUID]:
    """
    Apply ``operation`` to ``tree`` in place.

    Returns
    -------
    list[UUID]
        The nodes whose values were created or changed, which the caller
        validates against their components.

    Raises
    ------
    EndpointError
        422 for bad input.
    MCMSError
        From the tree, if the operation breaks one of its rules (e.g. moving
        a node under itself).
    """
    if operation == "add_child":
        component_id = str(require(data, "componentId"))
        try:
            component = component_registry.get(component_id)
        except (MCMSError, KeyError) as error:
            raise invalid(f"Component '{component_id}' is not installed.") from error
        default_values = {
            key: value.default
            for key, value in component.fields.items()
            if value.default is not None and key != "id"
        }
        node = RenderNode(component_id, values=default_values)
        tree.add_child(parent_id=require_uuid(data, "parentId"), child=node)
        return [node.id]

    if operation == "add_template":
        name = str(require(data, "template"))
        try:
            template = template_registry.get(name)
        except (MCMSError, KeyError) as error:
            raise invalid(f"Template '{name}' does not exist.") from error
        root = tree.insert_tree(
            parent_id=require_uuid(data, "parentId"), tree=template.tree
        )
        return tree.subtree_ids(root.id)

    if operation == "update_node":
        node_id = require_uuid(data, "nodeId")
        node = tree.get_node(node_id)
        values = require_mapping(data, "nodeValues")
        if "id" in values and str(values["id"]) != str(node_id):
            raise invalid("A node's id cannot be changed.", node_id=node_id)
        node.values = {**node.values, **values}
        if "style" in data:
            style = data["style"]
            if style is not None and not isinstance(style, Mapping):
                raise invalid("'style' must be an object or null.", node_id=node_id)
            node.style = _serializer.deserialize_style(style) if style else None
        if "dataContext" in data:
            node.data_context = _serializer.deserialize_data_context(
                data["dataContext"] or None
            )
        return [node_id]

    if operation == "remove":
        tree.remove(node_id=require_uuid(data, "nodeId"))
        return []

    if operation == "move":
        tree.move(
            node_id=require_uuid(data, "nodeId"),
            new_parent_id=require_uuid(data, "newParentId"),
        )
        return []

    if operation == "reorder":
        index = require(data, "index")
        if not isinstance(index, int) or isinstance(index, bool):
            raise invalid("'index' must be a whole number.")
        tree.reorder(node_id=require_uuid(data, "nodeId"), index=index)
        return []

    if operation in ("save", "publish"):
        return []

    raise invalid(f"Unknown tree operation: {operation!r}.")


def apply_validated_tree_operation(
    tree: RenderTree,
    operation: str,
    data: Mapping[str, Any],
    *,
    component_registry: ComponentLookup,
    template_registry: TemplateLookup,
) -> RenderTree:
    """
    Apply ``operation`` to a copy of ``tree`` and return the validated copy.

    ``tree`` itself is never changed. Only the nodes the operation created or
    changed are validated against their components, so an old problem
    elsewhere in the tree does not block an unrelated edit (the renderer
    reports such problems on the canvas instead).

    Raises
    ------
    EndpointError
        422 ``editor.operation_invalid`` if the input is bad or the result
        would be invalid; the message says why.
    """
    working = tree.clone(deep_copy=True)
    touched: list[UUID] = []
    try:
        touched = apply_tree_operation(
            working,
            operation,
            data,
            component_registry=component_registry,
            template_registry=template_registry,
        )
        working.validate()
    except EndpointError:
        raise
    except (MCMSError, ValueError, TypeError) as error:
        raise invalid(
            f"The {operation} operation could not be applied: {error}"
        ) from error

    for node_id in touched:
        try:
            working.validate_values(component_registry, [node_id])
        except (MCMSError, ValueError, TypeError, KeyError) as error:
            node = working.get_node(node_id)
            raise invalid(
                f"'{node.component_id}' would have invalid values: {error}",
                node_id=node_id,
            ) from error
    return working


def theme_section_name(data: Mapping[str, Any]) -> str:
    """Return the request's theme section; raise a 422 error if unknown."""
    section = data.get("section")
    if section not in THEME_SECTIONS:
        raise invalid(f"Unknown theme operation: {section!r}.")
    return str(section)


def apply_theme_operation(
    theme: Theme,
    section: str,
    data: Mapping[str, Any],
    *,
    importer: Any,
    save: Callable[[Theme], object],
) -> None:
    """
    Apply one theme editor operation to ``theme`` (the editor's working copy).

    Only ``save`` stores anything: it passes the theme to ``save``. The other
    sections change the working copy so the editor can preview it.

    Raises
    ------
    EndpointError
        422 if the input is bad or the importer rejects it.
    """
    identifier = ""
    if section != "save":
        identifier = require(data, "identifier")
        if not isinstance(identifier, str) or not identifier:
            raise invalid("'identifier' must be a non-empty string.")
    try:
        if section == "token":
            theme.tokens.update(
                identifier, importer.import_token(identifier, data.get("token"))
            )
        elif section == "token_add":
            theme.tokens.register_token(
                importer.import_token(identifier, data.get("token"))
            )
        elif section == "breakpoint":
            theme.breakpoints.update(
                identifier,
                importer.import_breakpoint(identifier, data.get("breakpoint")),
            )
        elif section == "style":
            theme.styles.update(identifier, importer.import_style(data.get("style")))
        elif section == "style_add":
            theme.styles.register(identifier, importer.import_style(data.get("style")))
        elif section == "save":
            save(theme)
        else:
            raise invalid(f"Unknown theme operation: {section!r}.")
    except EndpointError:
        raise
    except (MCMSError, ValueError, TypeError, KeyError) as error:
        raise invalid(
            f"The theme {section} operation could not be applied: {error}"
        ) from error
