"""Resolver (mcms.design.styles)."""

from mcms.core.exceptions import RegistryItemNotFoundError
from mcms.design.exceptions import DesignValidationError
from mcms.design.styles.style import Style
from mcms.design.styles.values.token_reference import TokenReference
from mcms.design.theme import Theme


class StyleResolver:
    """
    Resolves and validates styles.

    Resolution consists of:

        1. Resolving style inheritance.
        2. Merging parent and child styles.
        3. Validating the complete style tree.

    Token values are never substituted into styles.

    Token references remain intact so that styles can later be
    exported as CSS custom-property references.
    """

    def resolve(
        self,
        style: Style,
        theme: Theme,
    ) -> Style:
        """
        Resolve and validate a style.

        The returned style retains TokenReference values.
        """

        style = self._resolve_inheritance(
            style,
            theme,
        )

        self._validate_style(
            style,
            theme,
        )

        return style

    def apply_effects(self, style: Style, theme: Theme) -> Style:
        """
        Return ``style`` with its effects merged in underneath it.

        Effects apply in the order listed; the style's own properties, states
        and responsive rules win over them. An effect the theme does not
        declare is skipped (the checker reports it).
        """
        if not style.effects:
            return style
        merged = Style()
        for name in style.effects:
            effect = theme.effects.get(name)
            if effect is not None:
                merged = self._merge(merged, effect)
        own = Style(
            properties=style.properties,
            states=style.states,
            responsive=style.responsive,
            animations=style.animations,
        )
        return self._merge(merged, own)

    def _resolve_inheritance(
        self,
        style: Style,
        theme: Theme,
        visited: set[str] | None = None,
    ) -> Style:
        """
        Resolve style inheritance recursively.
        """

        if style.extends is None:
            return style

        if visited is None:
            visited = set()

        parent_identifier = style.extends

        if parent_identifier in visited:
            raise DesignValidationError(
                f"Circular style inheritance detected for '{parent_identifier}'."
            )

        visited = {
            *visited,
            parent_identifier,
        }

        try:
            parent = theme.styles.get(
                parent_identifier,
            )
        except RegistryItemNotFoundError as exc:
            raise DesignValidationError(
                f"Unknown parent style '{parent_identifier}'."
            ) from exc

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

        responsive = dict(
            parent.responsive,
        )

        for identifier, child_style in child.responsive.items():
            parent_style = responsive.get(
                identifier,
            )

            if parent_style is None:
                responsive[identifier] = child_style
            else:
                responsive[identifier] = self._merge(
                    parent_style,
                    child_style,
                )

        states = dict(
            parent.states,
        )

        for identifier, child_style in child.states.items():
            parent_style = states.get(
                identifier,
            )

            if parent_style is None:
                states[identifier] = child_style
            else:
                states[identifier] = self._merge(
                    parent_style,
                    child_style,
                )

        return Style(
            properties={
                **parent.properties,
                **child.properties,
            },
            states=states,
            responsive=responsive,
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

    def _validate_style(
        self,
        style: Style,
        theme: Theme,
    ) -> None:
        """
        Validate a complete style tree.

        Validation recursively traverses:

            - properties
            - responsive styles
            - state styles
        """

        self._validate_properties(
            style,
            theme,
        )

        for responsive_style in style.responsive.values():
            self._validate_style(
                responsive_style,
                theme,
            )

        for state_style in style.states.values():
            self._validate_style(
                state_style,
                theme,
            )

    def _validate_properties(
        self,
        style: Style,
        theme: Theme,
    ) -> None:
        """
        Validate all properties defined by a style.
        """

        for property_name, value in style.properties.items():
            self._validate_property(
                property_name,
                value,
                theme,
            )

    def _validate_property(
        self,
        property_name: str,
        value: object,
        theme: Theme,
    ) -> None:
        """
        Validate a single style property.
        """

        if not isinstance(
            value,
            str,
        ):
            raise DesignValidationError(
                f"Style property '{property_name}' must be a valid Style Value"
            )

    def _validate_token_reference(
        self,
        property_name: str,
        token_reference: TokenReference,
        theme: Theme,
    ) -> None:
        """
        Validate a token reference.

        Validation ensures that:

            1. The referenced token exists.
        """

        try:
            theme.tokens.get(
                token_reference.identifier,
            )
        except RegistryItemNotFoundError as exc:
            raise DesignValidationError(
                f"Style property "
                f"'{property_name}' references "
                f"unknown token "
                f"'{token_reference}'."
            ) from exc

    @staticmethod
    def _format_expected_type(
        accepted_value_type: type | tuple[type, ...],
    ) -> str:
        """
        Format an accepted value type for an error message.
        """

        if isinstance(
            accepted_value_type,
            tuple,
        ):
            return " or ".join(
                value_type.__name__ for value_type in accepted_value_type
            )

        return accepted_value_type.__name__
