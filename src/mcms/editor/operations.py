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

import json
from collections.abc import Callable, Mapping
from typing import Any, Protocol
from uuid import UUID

from mcms.components.components.structure.shared_section import (
    SECTION_FIELD,
    SHARED_SECTION_COMPONENT,
)
from mcms.core.event_codes import EventCode
from mcms.core.exceptions import MCMSError
from mcms.design.checker import IDENTIFIER, check_element_style, check_value
from mcms.design.theme import Theme
from mcms.editor.endpoints import EndpointError
from mcms.render.node import RenderNode
from mcms.render.protocols import ComponentLookup, SectionLookup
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
        "duplicate",
        "paste",
        "restore",
        "save",
        "publish",
        "detach_section",
    }
)

#: Tree operations that create a new subtree; the endpoint reports its root.
CREATING_OPERATIONS = frozenset(
    {"add_child", "add_template", "duplicate", "paste", "detach_section"}
)

#: Theme operations ("sections") the editor may send.
THEME_SECTIONS = frozenset(
    {
        "token",
        "token_add",
        "breakpoint",
        "style",
        "style_add",
        "animation",
        "animation_add",
        "animation_delete",
        "effect",
        "effect_add",
        "effect_delete",
        "preview",
        "save",
    }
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


def optional_index(data: Mapping[str, Any]) -> int | None:
    """Return the optional ``index`` key: a whole number of at least 0, or ``None``."""
    index = data.get("index")
    if index is None:
        return None
    if not isinstance(index, int) or isinstance(index, bool) or index < 0:
        raise invalid("'index' must be a whole number of at least 0.")
    return index


def read_tree(data: Mapping[str, Any]) -> RenderTree:
    """
    Read a serialized tree sent by the editor (the format of :func:`tree_state`).

    Raises
    ------
    EndpointError
        422 if the data is not a valid tree.
    """
    try:
        return _serializer.deserialize(data)
    except (MCMSError, ValueError, TypeError, KeyError) as error:
        raise invalid(f"The tree is not valid: {error}") from error


def tree_state(tree: RenderTree) -> dict[str, Any]:
    """
    Return ``tree`` in the serialized form the editor keeps for undo and copy.

    It is the format pages are stored in, so :func:`read_tree` reads it back.
    """
    return _serializer.serialize(tree)


def created_root(before: RenderTree, after: RenderTree) -> UUID | None:
    """
    Return the root of the subtree that ``after`` has and ``before`` lacks.

    That is the new node whose parent already existed; ``None`` if nothing
    was added.
    """
    for node_id, parent_id in after.parent_mapping.items():
        if node_id in before.parent_mapping:
            continue
        if parent_id is None or parent_id in before.parent_mapping:
            return node_id
    return None


def _node_fingerprint(node: RenderNode) -> tuple[str, str]:
    """Return what a node holds (without its id) in a comparable form."""
    values = {key: value for key, value in node.values.items() if key != "id"}
    data_context = node.data_context.serialize() if node.data_context else None
    return (
        node.component_id,
        json.dumps(
            [values, _serializer.serialize_style(node.style), data_context],
            sort_keys=True,
            default=str,
        ),
    )


def restore_tree(
    tree: RenderTree,
    data: Mapping[str, Any],
    *,
    component_registry: ComponentLookup,
) -> RenderTree:
    """
    Return the tree in ``data["tree"]`` to replace ``tree`` (undo and redo).

    The new tree must keep the current root. Nodes that are new, or hold
    something different from the current tree, are validated against their
    components, as if they had been edited one by one; unchanged nodes are
    not, so an old problem does not block undo.

    Raises
    ------
    EndpointError
        422 if the tree is not valid, has another root or has invalid values.
    """
    restored = read_tree(require_mapping(data, "tree"))
    if restored.root_id != tree.root_id:
        raise invalid("The restored tree must keep the same root node.")

    for node_id in restored.parent_mapping:
        node = restored.get_node(node_id)
        if node_id in tree.parent_mapping and _node_fingerprint(
            node
        ) == _node_fingerprint(tree.get_node(node_id)):
            continue
        try:
            restored.validate_values(component_registry, [node_id])
        except (MCMSError, ValueError, TypeError, KeyError) as error:
            raise invalid(
                f"'{node.component_id}' would have invalid values: {error}",
                node_id=node_id,
            ) from error
    return restored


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
    sections: SectionLookup | None = None,
) -> list[UUID]:
    """
    Apply ``operation`` to ``tree`` in place.

    ``sections`` (the site's published shared sections) is needed by
    ``detach_section``, which replaces a shared section element with a copy
    of the section's content.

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
            if style:
                # The same rules as theme styles: an element's states and
                # responsive rules are written into a <style> element.
                problems = [
                    problem
                    for problem in check_element_style(style)
                    if problem.level == "error"
                ]
                if problems:
                    first = problems[0]
                    where = first.path.removeprefix("style.")
                    raise invalid(f"Style {where}: {first.message}", node_id=node_id)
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

    if operation == "duplicate":
        node_id = require_uuid(data, "nodeId")
        parent = tree.get_parent(node_id)
        if parent is None:
            raise invalid("The root node cannot be duplicated.", node_id=node_id)
        position = tree.children_mapping[parent.id].index(node_id) + 1
        root = tree.insert_tree(parent.id, tree.subtree(node_id), index=position)
        return tree.subtree_ids(root.id)

    if operation == "paste":
        fragment = read_tree(require_mapping(data, "tree"))
        root = tree.insert_tree(
            require_uuid(data, "parentId"),
            fragment,
            index=optional_index(data),
        )
        return tree.subtree_ids(root.id)

    if operation == "detach_section":
        node_id = require_uuid(data, "nodeId")
        node = tree.get_node(node_id)
        if node.component_id != SHARED_SECTION_COMPONENT:
            raise invalid(
                "Only a shared section can be made part of the page.", node_id=node_id
            )
        parent = tree.get_parent(node_id)
        if parent is None:
            raise invalid("The root node cannot be replaced.", node_id=node_id)
        identifier = str(node.values.get(SECTION_FIELD) or "").strip()
        section = sections.section_tree(identifier) if sections and identifier else None
        if section is None:
            raise invalid(
                f"The shared section {identifier!r} is not published on this "
                "site, so there is nothing to copy.",
                node_id=node_id,
            )
        position = tree.children_mapping[parent.id].index(node_id)
        root = tree.insert_tree(parent.id, section, index=position)
        tree.remove(node_id=node_id)
        return tree.subtree_ids(root.id)

    if operation == "restore":
        raise invalid("'restore' replaces the whole tree; use the endpoint.")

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
    sections: SectionLookup | None = None,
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
    if operation == "restore":
        return restore_tree(tree, data, component_registry=component_registry)

    working = tree.clone(deep_copy=True)
    touched: list[UUID] = []
    try:
        touched = apply_tree_operation(
            working,
            operation,
            data,
            component_registry=component_registry,
            template_registry=template_registry,
            sections=sections,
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


def _check_token(identifier: str, token: object) -> None:
    """
    Refuse a token value the theme checker would refuse (C72).

    Checked here, before the working copy changes: a bad value used to be
    accepted into the working copy and returned to the editor, and every
    later request (which sends the working copy back) then failed with "The
    theme is not valid", even for good values.
    """
    if not isinstance(token, Mapping):
        raise invalid("'token' must be an object with 'type' and 'value'.")
    problem = check_value(str(token.get("type") or "string"), token.get("value"))
    if problem:
        raise invalid(f"{identifier}: {problem}")


def _check_name(identifier: str, kind: str) -> None:
    """Refuse an animation or effect name the checker would refuse."""
    if not IDENTIFIER.fullmatch(identifier):
        raise invalid(f"{kind} names use lowercase letters, digits and '-'.")


def _apply_animation(
    theme: Theme,
    section: str,
    identifier: str,
    data: Mapping[str, Any],
    importer: Any,
) -> None:
    """Replace (``animation``) or add (``animation_add``) one animation."""
    _check_name(identifier, "Animation")
    if section == "animation_add" and identifier in theme.animations:
        raise invalid(f"An animation named {identifier!r} already exists.")
    if section == "animation" and identifier not in theme.animations:
        raise invalid(f"The theme has no animation {identifier!r}.")
    frames = data.get("animation")
    if not isinstance(frames, Mapping) or not frames:
        raise invalid("'animation' maps keyframes (from, to, 50%) to properties.")
    imported = importer.import_animations({identifier: dict(frames)})
    theme.animations[identifier] = imported[identifier]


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

    Only ``save`` stores anything: it passes the theme to ``save``. ``preview``
    changes nothing (the editor sends it after undo and redo to get the CSS);
    the other sections change the working copy so the editor can preview it.

    Raises
    ------
    EndpointError
        422 if the input is bad or the importer rejects it.
    """
    identifier = ""
    if section not in ("save", "preview"):
        identifier = require(data, "identifier")
        if not isinstance(identifier, str) or not identifier:
            raise invalid("'identifier' must be a non-empty string.")
    if section in ("token", "token_add"):
        _check_token(identifier, data.get("token"))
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
        elif section in ("animation", "animation_add"):
            _apply_animation(theme, section, identifier, data, importer)
        elif section in ("effect", "effect_add"):
            if section == "effect_add" and identifier in theme.effects:
                raise invalid(f"An effect named {identifier!r} already exists.")
            if section == "effect" and identifier not in theme.effects:
                raise invalid(f"The theme has no effect {identifier!r}.")
            _check_name(identifier, "Effect")
            theme.effects[identifier] = importer.import_effect(data.get("effect") or {})
        elif section in ("animation_delete", "effect_delete"):
            items: dict[str, Any] = (
                theme.animations if section == "animation_delete" else theme.effects
            )
            if identifier not in items:
                raise invalid(f"{identifier!r} does not exist.")
            del items[identifier]
        elif section == "preview":
            pass  # Only compile the working copy (used after undo and redo).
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
