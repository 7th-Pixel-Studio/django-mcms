"""
Core component implementation for django-mcms.

A Component represents a reusable visual element and, at the same time,
a node in the MCMS component tree.

Components can therefore be either:

* Leaf components, which have no children.
* Composite components, which contain other Components.

The same model is used for both cases.

Examples of leaf components include:

* Text
* Image
* Button

Examples of composite components include:

* Container
* Grid
* Row
* Column
* Header
* Hero
* Card

The component tree is recursive because every child is itself a Component.
"""

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

from mcms_content.fields.base import Field

from mcms_components.metadata import ComponentMetadata
from mcms_components.html import HTMLTagMap
from mcms_components.global_fields import get_global_fields, get_global_attribute_fields

@dataclass(
    frozen=True,
    slots=True,
)
class Component:
    """
    Immutable definition of an MCMS component.

    A Component represents both a reusable visual component and a node
    in the MCMS render tree. Components may be leaf components, such as
    Text, Image and Button, or composite components containing other
    components, such as Container, Grid, Header and Hero.

    A component describes the information required by the renderer to
    produce its HTML representation:

    ``html_tag``
        Defines the HTML element produced by the component. For example,
        a Button may use ``"button"``, a Link may use ``"a"``, and a
        Container may use ``"div"``.

    ``fields``
        Defines the content values accepted by the component. Fields are
        instances of ``mcms_content.Field`` and are responsible for
        describing, validating, serializing and deserializing their
        respective values. The component does not redefine the type or
        validation rules of these values.

    ``defaults``
        Provides the default values for the component's fields. Defaults
        belong to the component definition and are used when no runtime
        value has been supplied.

    ``attribute_fields``
        Maps HTML attribute names to component field names. This tells the
        renderer where a field's value should appear in the generated
        HTML. For example, ``{"href": "href"}`` means that the value of
        the component's ``href`` field should be rendered as the HTML
        ``href`` attribute.

    ``content_field``
        Optionally identifies a field whose value should be rendered as
        the element's direct textual content. For example, a Button may
        define ``content_field="label"`` so that the value of its
        ``label`` field becomes the content of the ``<button>`` element.

    ``style``
        Defines the component's default design styling using the
        ``mcms_design.Style`` abstraction. Styling is part of the
        component definition but is resolved by the rendering/design
        system.

    ``children``
        Contains the component's child components. Every child is itself
        a Component, making the component tree recursive. This allows
        both simple components and complex layouts to be represented by
        the same render-tree model.

    The Component does not render itself. It describes the structure and
    semantics of a renderable node, while ``mcms_render`` is responsible
    for recursively interpreting the component tree and producing HTML.

    For example, a Link component may conceptually be defined as:

        Link
        ├── html_tag = "a"
        ├── fields
        │   ├── href
        │   └── label
        ├── attribute_fields
        │   └── href → href
        └── content_field = "label"

    This allows the renderer to produce:

        <a href="...">...</a>

    without requiring the renderer to contain component-specific logic
    such as ``if component.name == "link"``.
    """

    metadata: ComponentMetadata

    html_tag: str | HTMLTagMap | None = "div"

    fields: Mapping[str, Field] = field(
        default_factory=dict,
    )

    defaults: Mapping[str, Any] = field(
        default_factory=dict,
    )

    attribute_fields: Mapping[str, str] = field(
        default_factory=dict,
    )

    content_field: str | None = None

    children: tuple["Component", ...] = ()

    def __post_init__(self) -> None:
        """
        Normalize mutable input collections.

        The Component itself is frozen, but dictionaries passed into the
        constructor would otherwise remain mutable.

        We therefore:

        * copy ``fields`` and ``defaults``;
        * expose them through read-only mapping proxies;
        * normalize children to a tuple.

        The Field objects themselves remain the domain objects owned by
        mcms_content. This class does not attempt to duplicate or wrap
        their behavior.
        """
        global_fields = get_global_fields() if self.html_tag != None else {}
        object.__setattr__(
            self,
            "fields",
            MappingProxyType(
                dict({**global_fields, **self.fields}),
            ),
        )

        global_attribute_fields = get_global_attribute_fields() if self.html_tag != None else {}

        object.__setattr__(
            self,
            "attribute_fields",
            MappingProxyType(
                dict({**global_attribute_fields, **self.attribute_fields}),
            )
        )

        object.__setattr__(
            self,
            "defaults",
            MappingProxyType(
                dict(self.defaults),
            ),
        )

        object.__setattr__(
            self,
            "children",
            tuple(self.children),
        )

    @property
    def name(self) -> str:
        """
        Return the stable component identifier.
        """
        return self.metadata.name

    @property
    def label(self) -> str:
        """
        Return the human-readable component label.
        """
        return self.metadata.label

    @property
    def is_leaf(self) -> bool:
        """
        Return whether the component has no child components.
        """
        return not self.children

    @property
    def is_composite(self) -> bool:
        """
        Return whether the component contains child components.
        """
        return bool(self.children)

    @property
    def name(self) -> str:
        """
        Return the stable component identifier.
        """
        return self.metadata.identifier

    def field(self, name: str) -> Field:
        """
        Return a configured field by name.

        Parameters
        ----------
        name:
            Name of the field to retrieve.

        Returns
        -------
        Field
            The configured MCMS field.

        Raises
        ------
        KeyError
            If the component does not define the requested field.
        """
        return self.fields[name]

    def has_field(self, name: str) -> bool:
        """
        Return whether the component defines a field with the given name.
        """
        return name in self.fields

    def resolve_html_tag(
        self,
        values: dict[str, Any],
    ) -> str | None:
        """
        Resolve the HTML tag for a component instance.
        """
        if self.html_tag is None:
            return None

        if isinstance(self.html_tag, str):
            return self.html_tag

        value = values[self.html_tag.field]

        return self.html_tag.resolve(value)