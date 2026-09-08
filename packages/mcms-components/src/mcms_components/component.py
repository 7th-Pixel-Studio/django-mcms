"""
Core component implementation for django-mcms.

A Component represents a reusable visual element that
can be rendered as part of a RenderTree.
"""

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

from mcms_content.exceptions import FieldValidationError
from mcms_components.exceptions import ComponentValidationError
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

    def serialize(self) -> dict[str, Any]:

        fields = { key: val.defn_serialize() for key, val in self.fields.items()}
        return {
            # "metadata": self.metadata.serialize(),
            "html_tag": self.html_tag.serialize() if type(self.html_tag) == HTMLTagMap else self.html_tag,
            "fields": fields,
            # "defaults": dict(self.defaults),
            "attribute_fields": dict(self.attribute_fields),
            "content_field": self.content_field
        }

    def __post_init__(self) -> None:
        """
        Normalize mutable input collections.

        The Component itself is frozen, but dictionaries passed into the
        constructor would otherwise remain mutable.

        We therefore:

        * copy ``fields`` and ``defaults``;
        * expose them through read-only mapping proxies;

        The Field objects themselves remain the domain objects owned by
        mcms_content. This class does not attempt to duplicate or wrap
        their behavior.
        """
        global_fields = get_global_fields()
        object.__setattr__(
            self,
            "fields",
            MappingProxyType(
                dict({**global_fields, **self.fields}),
            ),
        )

        global_attribute_fields = get_global_attribute_fields()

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

    def validate_values(
        self,
        values: Mapping[str, Any],
    ) -> None:
        """
        Validate values supplied to this component.

        Component fields and attribute fields together define the complete
        set of values accepted by a component.

        Validation is delegated to the individual Field instances, allowing
        each field to enforce its own type and semantic constraints.

        Parameters
        ----------
        values:
            Mapping containing values supplied to the component.

        Raises
        ------
        ComponentValidationError
            If a supplied value fails validation or a required field is
            missing.

        ValueError
            If a value is supplied for a field that is not defined by the
            component.
        """
        expected_fields = self.fields
        expected_attribute_fields = self.attribute_fields

        expected_values = {
            *expected_fields.keys(),
            *expected_attribute_fields.keys(),
        }

        supplied_values = set(values.keys())

        unknown_values = supplied_values - expected_values

        if unknown_values:
            unknown = ", ".join(
                sorted(unknown_values),
            )

            raise ComponentValidationError(
                f"Component '{self.metadata.identifier}' received "
                f"undefined value(s): {unknown}."
            )

        for name, field in expected_fields.items():
            if name not in values:
                if field.required:
                    try:
                        field.validate(None)
                    except FieldValidationError:
                        raise ComponentValidationError(
                            f"'{field.name} is required for Component '{self.name}'"
                        )

                continue

            field.validate(values[name])

        for name, field_name in expected_attribute_fields.items():
            field = expected_fields[field_name]

            if name not in values:
                if field.required:
                    field.validate(None)

                continue

            field.validate(values[name])