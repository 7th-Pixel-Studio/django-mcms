from __future__ import annotations

from copy import deepcopy

from mcms_design.styles.style import Style
from mcms_design.theme import Theme
from mcms_design.exceptions import DesignValidationError


class StyleResolver:
    """
    Resolves styles into their final computed representation.

    Resolution is performed in a fixed pipeline:

        1. Inheritance
        2. Property overrides
        3. Responsive overrides
        4. State overrides
        5. Token resolution

    Every stage returns a new Style instance.
    """

    def resolve(
        self,
        style: Style,
        theme: Theme,
    ) -> Style:
        """
        Resolve a style into its final representation.
        """

        style = self._resolve_inheritance(
            style,
            theme,
        )

        style = self._resolve_properties(style)

        style = self._resolve_responsive(style)

        style = self._resolve_states(style)

        style = self._resolve_tokens(style, theme)

        return style
    
    def _resolve_inheritance(
        self,
        style: Style,
        theme: Theme,
        visited: set[str] | None = None,
    ) -> Style:
        """
        Resolve style inheritance.
        """

        if style.extends is None:
            return style

        if visited is None:
            visited = set()

        if style.extends in visited:
            raise DesignValidationError(
                f"Circular style inheritance detected for '{style.extends}'."
            )

        visited.add(style.extends)

        parent = theme.styles.get(style.extends)

        if parent is None:
            raise DesignValidationError(
                f"Unknown parent style '{style.extends}'."
            )

        parent = self._resolve_inheritance(
            parent,
            theme,
            visited,
        )

        return self._merge(
            parent,
            style,
        )


    def _merge(
        self,
        parent: Style,
        child: Style,
    ) -> Style:
        """
        Merge two styles.

        The child style overrides the parent style while inheriting
        all unspecified values from the parent.
        """

        responsive = dict(parent.responsive)

        for identifier, style in child.responsive.items():
            if identifier in responsive:
                responsive[identifier] = self._merge(
                    responsive[identifier],
                    style,
                )
            else:
                responsive[identifier] = style

        states = dict(parent.states)

        for identifier, style in child.states.items():
            if identifier in states:
                states[identifier] = self._merge(
                    states[identifier],
                    style,
                )
            else:
                states[identifier] = style

        return Style(
            properties={
                **parent.properties,
                **child.properties,
            },
            responsive=responsive,
            states=states,
            effects=tuple(
                dict.fromkeys(
                    (
                        *parent.effects,
                        *child.effects,
                    )
                )
            ),
            animations=tuple(
                dict.fromkeys(
                    (
                        *parent.animations,
                        *child.animations,
                    )
                )
            ),
            extends=None,
        )
    
    def _resolve_properties(
        self,
        style: Style,
    ) -> Style:
        return style
    
    def _resolve_responsive(
        self,
        style: Style,
    ) -> Style:
        return style
    
    def _resolve_states(
        self,
        style: Style,
    ) -> Style:
        return style
    
    def _resolve_tokens(
        self,
        style: Style,
        theme: Theme,
    ) -> Style:
        return style