"""Importer (mcms.design.serialization)."""

import json
from pathlib import Path
from typing import Any

# from mcms.design.animations.animation import Animation
# from mcms.design.animations.registry import AnimationRegistry
# from mcms.design.effects.effect import Effect
# from mcms.design.effects.registry import EffectRegistry
from mcms.design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms.design.styles.breakpoint import Breakpoint
from mcms.design.styles.breakpoints.registry import BreakpointRegistry
from mcms.design.styles.registry import StyleRegistry
from mcms.design.styles.style import Style
from mcms.design.theme import Theme
from mcms.design.tokens.registry import TokenRegistry
from mcms.design.tokens.token import Token


class JSONImporter:
    """
    Imports Theme objects from JSON.

    The importer performs no validation beyond ensuring the JSON
    structure can be converted into the domain model.
    """

    def __init__(
        self,
        value_serialization_registry: ValueSerializationRegistry,
    ) -> None:
        self.value_serialization_registry = value_serialization_registry

    def import_file(
        self,
        path: Path,
        *,
        check: bool = True,
    ) -> Theme:
        """
        Import a theme from a JSON file (checked unless ``check=False``).
        """

        with path.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

        return self.import_dict(data, check=check)

    def import_dict(
        self,
        data: dict[str, Any],
        *,
        check: bool = True,
    ) -> Theme:
        """
        Import a theme from a dictionary.

        The theme is checked first (:mod:`mcms.design.checker`); pass
        ``check=False`` only for data that was checked already.

        Raises
        ------
        ThemeCheckError
            If the checker finds errors; ``problems`` lists them.
        """
        if check:
            from mcms.design.checker import check_theme, errors
            from mcms.design.exceptions import ThemeCheckError

            found = errors(check_theme(data))
            if found:
                raise ThemeCheckError(found)

        metadata = self._import_metadata(data.get("metadata", {}))

        cleaned_metadata = {
            k: v
            for k, v in metadata.items()
            if k
            not in [
                "identifier",
                "name",
                "description",
                "version",
                "author",
                "breakpoints",
            ]
        }

        return Theme(
            identifier=metadata["identifier"],
            name=metadata["name"],
            description=metadata.get("description") or "",
            version=metadata.get("version") or "",
            author=metadata.get("author") or "",
            metadata=cleaned_metadata,
            tokens=self._import_tokens(
                data.get("tokens", {}),
            ),
            styles=self._import_styles(
                data.get("styles", {}),
            ),
            breakpoints=self._import_breakpoints(metadata.get("breakpoints", {})),
            animations=self.import_animations(data.get("animations") or {}),
            effects=self.import_effects(data.get("effects") or {}),
        )

    def import_breakpoints(self, data: dict[str, Any]) -> BreakpointRegistry:
        """Import breakpoints from theme JSON data."""
        breakpoint_registry = BreakpointRegistry()

        if not data:
            # A theme without breakpoints gets the standard mobile-first set.
            from mcms.design.roles import DEFAULT_BREAKPOINTS

            data = dict(DEFAULT_BREAKPOINTS)

        if data:
            for id, value in data.items():
                breakpoint_registry.register_breakpoint(
                    self.import_breakpoint(id, value)
                )

        return breakpoint_registry

    def import_breakpoint(self, identifier: str, value: Any) -> Breakpoint:
        """Import breakpoint from theme JSON data."""
        return Breakpoint(identifier=identifier, query=value)

    def import_tokens(self, data: dict[str, Any]) -> TokenRegistry:
        """Import tokens from theme JSON data."""
        return self._import_tokens(data)

    def import_styles(self, data: dict[str, Any]) -> StyleRegistry:
        """Import styles from theme JSON data."""
        return self._import_styles(data)

    def import_metadata(self, data: dict[str, Any]) -> dict[str, str]:
        """Import metadata from theme JSON data."""
        return self._import_metadata(data)

    def import_animations(self, data: Any) -> dict[str, dict[str, dict[str, str]]]:
        """Import keyframe animations (name → keyframe → properties)."""
        if not isinstance(data, dict):
            return {}
        return {
            str(name): {
                str(frame): {
                    str(prop): str(value) for prop, value in properties.items()
                }
                for frame, properties in frames.items()
                if isinstance(properties, dict)
            }
            for name, frames in data.items()
            if isinstance(frames, dict)
        }

    # def import_effects(
    #     self,
    #     data: dict[str, Any]
    # ) -> EffectsRegistry:
    #     return self._import_effects(data)

    # def import_animations(
    #     self,
    #     data: dict[str, Any]
    # ) -> AnimationRegistry:
    #     return self._import_animations(data)

    def _import_breakpoints(self, data: dict[str, Any] | None) -> BreakpointRegistry:
        """
        Import breakpoints
        """

        breakpoint_registry = BreakpointRegistry()

        if not data:
            # A theme without breakpoints gets the standard mobile-first set.
            from mcms.design.roles import DEFAULT_BREAKPOINTS

            data = dict(DEFAULT_BREAKPOINTS)

        if data:
            for id, value in data.items():
                breakpoint_registry.register_breakpoint(
                    Breakpoint(identifier=id, query=value)
                )

        return breakpoint_registry

    def _import_metadata(
        self,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Import theme metadata.
        """

        responsive = metadata.get("responsive", {})

        return {
            "identifier": metadata["identifier"],
            "name": metadata["name"],
            "description": metadata.get(
                "description",
            ),
            "version": metadata.get(
                "version",
            ),
            "author": metadata.get(
                "author",
            ),
            "breakpoints": responsive.get(
                "breakpoints",
            ),
        }

    def _import_tokens(
        self,
        data: dict[str, Any],
    ) -> TokenRegistry:
        """
        Import theme tokens.
        """
        registry = TokenRegistry()

        for main_identifier, token_dict in data.items():
            for identifier, token_data in token_dict.items():
                registry.register_token(
                    self.import_token(
                        str(main_identifier) + "." + str(identifier), token_data
                    )
                )

        return registry

    def import_token(self, identifier: str, data: dict[str, Any]) -> Token:
        """Import token from theme JSON data."""
        return Token(
            identifier=str(identifier),
            value=self.value_serialization_registry.deserialize(
                data,
            ),
        )

    def _import_styles(
        self,
        data: dict[str, Any],
    ) -> StyleRegistry:
        """
        Import theme styles.
        """

        registry = StyleRegistry()

        for identifier, style_data in data.items():
            registry.register(identifier, self.import_style(style_data))

        return registry

    def import_style(self, data: dict[str, Any]) -> Style:
        """Import style from theme JSON data."""
        return self._create_style(data)

    def import_effects(self, data: Any) -> dict[str, Style]:
        """Import effects (name → style without ``extends`` or effects)."""
        if not isinstance(data, dict):
            return {}
        return {
            str(name): self.import_effect(style)
            for name, style in data.items()
            if isinstance(style, dict)
        }

    def import_effect(self, data: Any) -> Style:
        """Import one effect: a style's properties, states and responsive rules."""
        if not isinstance(data, dict):
            raise TypeError("An effect must be an object.")
        style = self._create_style(data)
        return Style(
            properties=style.properties,
            states=style.states,
            responsive=style.responsive,
        )

    def _create_style(
        self,
        data: dict[str, Any],
    ) -> Style:
        """
        Recursively create a Style object.
        """

        return Style(
            properties=dict(
                data.get(
                    "properties",
                    {},
                ),
            ),
            states={
                identifier: self._create_style(
                    style,
                )
                for identifier, style in data.get(
                    "states",
                    {},
                ).items()
            },
            responsive={
                identifier: self._create_style(
                    style,
                )
                for identifier, style in data.get(
                    "responsive",
                    {},
                ).items()
            },
            effects=tuple(
                data.get(
                    "effects",
                    (),
                ),
            ),
            animations=tuple(
                data.get(
                    "animations",
                    (),
                ),
            ),
            extends=data.get(
                "extends",
            ),
        )

    # def _import_effects(
    #     self,
    #     data: dict[str, Any],
    # ) -> EffectRegistry:
    #     """
    #     Import theme effects.
    #     """

    #     registry = EffectRegistry()

    #     for identifier, effect_data in data.items():
    #         registry.register(
    #             identifier,
    #             Effect(
    #                 identifier=identifier,
    #                 **effect_data,
    #             ),
    #         )

    #     return registry

    # def _import_animations(
    #     self,
    #     data: dict[str, Any],
    # ) -> AnimationRegistry:
    #     """
    #     Import theme animations.
    #     """

    #     registry = AnimationRegistry()

    #     for identifier, animation_data in data.items():
    #         registry.register(
    #             identifier,
    #             Animation(
    #                 identifier=identifier,
    #                 **animation_data,
    #             ),
    #         )

    #     return registry
