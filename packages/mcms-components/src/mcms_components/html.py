"""
HTML representation helpers for MCMS components.

This module contains declarative objects used by components to describe
how their values map to HTML.
"""

from dataclasses import dataclass
from typing import Any
from mcms_components.exceptions import ComponentTagUndefinedError


@dataclass(
    frozen=True,
    slots=True,
)
class HTMLTagMap:
    """
    Declaratively maps a component field value to an HTML tag.

    A component normally has a static HTML tag, such as ``"button"`` or
    ``"div"``. Some components, however, need to determine their HTML
    element from one of their field values.

    ``HTMLTagMap`` provides that behaviour without introducing rendering
    logic into the component definition.

    For example, a Heading component can define:

        HTMLTagMap(
            field="level",
            values={
                1: "h1",
                2: "h2",
                3: "h3",
                4: "h4",
                5: "h5",
                6: "h6",
            },
        )

    The renderer can then resolve the HTML tag from the component's
    runtime values.
    """

    #: Name of the component field whose value determines the tag.
    field: str

    #: Mapping between field values and HTML tags.
    values: dict[Any, str]

    def serialize(self) -> dict[str, Any]:
        return {
            "field": self.field,
            "values": dict(self.values)
        }

    def resolve(
        self,
        value: Any,
    ) -> str:
        """
        Resolve an HTML tag from a field value.

        Parameters
        ----------
        value:
            Runtime value of the configured field.

        Returns
        -------
        str
            The HTML tag associated with the value.

        Raises
        ------
        ComponentTagUndefinedError
            If no HTML tag has been defined for the supplied value.
        """
        try:
            return self.values[value]
        except KeyError as exc:
            raise ComponentTagUndefinedError(
                f"No HTML tag is defined for value {value!r} "
                f"for field '{self.field}'."
            ) from exc