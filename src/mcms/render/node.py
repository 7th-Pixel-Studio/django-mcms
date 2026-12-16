"""
Render node implementation for django-mcms.

A RenderNode represents a single runtime instance of an MCMS Component.

RenderNodes contain instance-specific state such as:

- Persistent node identity.
- Component reference.
- Field values.
- Instance-level styles.

RenderNodes deliberately do not know about their parent, children, or
RenderTree. Structural relationships are owned exclusively by RenderTree.
"""

from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, ClassVar
from uuid import UUID, uuid4

from mcms.data.contexts.base import DataContext
from mcms.design.styles.style import Style
from mcms.render.exceptions import RenderNodeValidationError


@dataclass(init=False)
class RenderNode:
    """
    Represents a single instance of an MCMS Component.

    A RenderNode is the runtime representation of a component instance
    within a RenderTree.

    The node owns component-instance state, but it does not own any
    structural relationships. Parent and child relationships are managed
    exclusively by RenderTree.

    Every RenderNode has a persistent UUID which acts as the canonical
    identity of the node.

    The UUID is also used as the value of the component's global
    ``id`` field. The following invariant must therefore always hold:

        node.id == node.values["id"]

    The node identity is immutable after construction. Other node state,
    including field values and instance-level styles, remains mutable.

    Parameters
    ----------
    component_id:
        string value representing the component identifier in the component registry.

    values:
        Values supplied to the component's fields.

        The component's global ``id`` field is automatically populated
        using the RenderNode UUID. Callers therefore do not normally need
        to provide an ``id`` value.

    style:
        Optional instance-level style override.

    id:
        Optional persistent UUID. This is primarily useful when
        reconstructing a RenderNode from persisted or serialized data.

    Raises
    ------
    ValueError
        If an explicitly supplied ``id`` value conflicts with the
        RenderNode UUID.

    FieldValidationError
        If supplied values do not satisfy the component's field
        definitions.
    """

    component_id: str

    values: dict[str, Any] = field(
        default_factory=dict,
    )

    style: Style | None = field(
        default_factory=Style,
    )

    data_context: DataContext | None = None

    _id: UUID = field(
        default_factory=uuid4,
        repr=False,
        init=False,
    )

    def serialize(self) -> dict[str, Any]:
        """
        Serialize the RenderNode to a dictionary.

        Returns
        -------
        dict[str, Any]
            Serialized representation of the RenderNode.
        """
        return {
            "component_id": self.component_id,
            "values": self.values,
            "style": self.style.serialize() if self.style else None,
            "data_context": self.data_context.serialize()
            if self.data_context
            else None,
            "id": str(self.id),
        }

    #: Nodes are mutable and compared by content, so they are not hashable.
    __hash__: ClassVar[None]  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        """Compare component, values, data context, style and identity."""
        if not isinstance(other, RenderNode):
            return NotImplemented
        return (
            self.component_id == other.component_id
            and self.values == other.values
            and self.data_context == other.data_context
            and self.style == other.style
            and self._id == other._id
        )

    def __init__(
        self,
        component_id: str,
        values: Mapping[str, Any] | None = None,
        style: Style | None = None,
        data_context: DataContext | None = None,
        *,
        id: UUID | None = None,
    ) -> None:
        self.component_id = component_id
        # Copied, so the caller's mapping is never changed (and a shared
        # default could never be mutated).
        self.values = dict(values or {})
        self.style = style
        self.data_context = data_context
        self._id = id or uuid4()

        self.__post_init__()

    def clone(self, deep_copy: bool = False) -> RenderNode:
        """
        Return an independent copy of this node.

        Parameters
        ----------
        deep_copy:
            Keep this node's id. Otherwise the copy gets a new id.
        """
        values = {k: v for k, v in copy.deepcopy(self.values).items() if k != "id"}
        if deep_copy:
            values["id"] = self.values["id"]
        return RenderNode(
            component_id=self.component_id,
            values=values,
            style=self.style.clone() if self.style else Style(),
            data_context=self.data_context.clone() if self.data_context else None,
            id=UUID(self.values["id"]) if deep_copy else uuid4(),
        )

    @property
    def id(self) -> UUID:
        """
        Return the persistent identity of this RenderNode.

        The identity is intentionally exposed as a read-only property.
        RenderNode instances are mutable, but their identity is not.

        Returns
        -------
        UUID
            Persistent identifier for this node.
        """
        return self._id

    def __post_init__(self) -> None:
        """
        Initialise and validate the RenderNode.

        The component's global fields are expected to include the
        ``id`` field. The RenderNode owns the value of this field because
        the node UUID is the canonical identity of the component
        instance.

        User-provided values are copied before modification so that
        constructing a RenderNode does not mutate the caller's original
        dictionary.

        Validation is delegated to the Component after the identity
        value has been established.
        """
        self.values = dict(self.values)

        if self.style and self.style.is_empty:
            self.style = None

        self._set_identity_value()
        self._validate()

    def _validate(self) -> None:
        """
        Confirms that the values of the dataclass are valid
        """

        if self.style is not None:
            if not isinstance(self.style, Style):
                raise RenderNodeValidationError(
                    f"Style property must be {type(Style)} type. {type(self.style)} is not a valid type!"
                )

        if not isinstance(self._id, UUID):
            raise RenderNodeValidationError(
                f"{type(self._id)} is not a valid type for id property.Only {type(UUID)} is allowed!."
            )

    def _set_identity_value(self) -> None:
        """
        Set the component's global ``id`` value to the node UUID.

        If the caller explicitly supplied an ``id`` value, it must match
        the RenderNode UUID.

        A conflicting ID is rejected rather than silently overwritten,
        because silently correcting the value could hide invalid
        persisted or programmatically constructed data.
        """
        identity_value = str(self.id)

        if "id" not in self.values:
            self.values["id"] = identity_value
            return

        supplied_id = self.values["id"]

        if supplied_id != identity_value:
            raise RenderNodeValidationError(
                "RenderNode id must match the component "
                "'id' field. "
                f"Expected '{identity_value}', "
                f"received '{supplied_id}'."
            )
