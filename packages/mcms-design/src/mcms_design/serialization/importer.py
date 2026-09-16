import json
from pathlib import Path
from typing import Any

# from mcms_design.animations.animation import Animation
# from mcms_design.animations.registry import AnimationRegistry
# from mcms_design.effects.effect import Effect
# from mcms_design.effects.registry import EffectRegistry
from mcms_design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms_design.styles.registry import StyleRegistry
from mcms_design.styles.style import Style
from mcms_design.theme import Theme, default_breakpoint_registry
from mcms_design.tokens.registry import TokenRegistry
from mcms_design.tokens.token import Token

from mcms_design.styles.breakpoint import Breakpoint
from mcms_design.styles.breakpoints.registry import BreakpointRegistry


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
        self.value_serialization_registry = (
            value_serialization_registry
        )

    def import_file(
        self,
        path: Path,
    ) -> Theme:
        """
        Import a theme from a JSON file.
        """

        with path.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

        return self.import_dict(data)

    def import_dict(
        self,
        data: dict[str, Any],
    ) -> Theme:
        """
        Import a theme from a dictionary.
        """

        metadata = self._import_metadata(data.get("metadata", {}))

        cleaned_metadata = {k: v for k, v in metadata.items() if k not in ['identifier', 'name', 'description', 'version', 'author', 'breakpoints']}

        return Theme(
            identifier=metadata["identifier"],
            name=metadata["name"],
            description=metadata.get("description"),
            version=metadata.get("version"),
            author=metadata.get("author"),
            metadata=cleaned_metadata,

            tokens=self._import_tokens(
                data.get("tokens", {}),
            ),
            styles=self._import_styles(
                data.get("styles", {}),
            ),
            breakpoints=self._import_breakpoints(
                metadata.get("breakpoints", {})
            )
            # effects=self._import_effects(
            #     data.get("effects", {}),
            # ),
            # animations=self._import_animations(
            #     data.get("animations", {}),
            # ),
        )

    def import_breakpoints(
        self,
        data: dict[str, Any]
    ) -> BreakpointRegistry:
        breakpoint_registry = BreakpointRegistry()
        
        if data:
            for id, value in data.items():
                breakpoint_registry.register(self.import_breakpoint(id, value))

        return breakpoint_registry

    def import_breakpoint(
        self,
        identifier: str,
        value: Any
    ) -> Breakpoint:
        return Breakpoint(identifier=identifier,query=value)

    def import_tokens(
        self,
        data: dict[str, Any]
    ) -> TokenRegistry:
        return self._import_tokens(data)

    def import_styles(
        self,
        data: dict[str, Any]
    ) -> TokenRegistry:
        return self._import_styles(data)
    
    def import_metadata(
        self,
        data: dict[str, Any]
    ) -> dict[str, str]:
        return self._import_metadata(data)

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

    def _import_breakpoints(
        self,
        data: dict[str, Any] | None
    ) -> BreakpointRegistry:
        """
        Import breakpoints
        """

        breakpoint_registry = BreakpointRegistry()

        if data:
            for id, value in data.items():
                breakpoint_registry.register(Breakpoint(identifier=id,query=value))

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
            )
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
                registry.register(
                    self.import_token(
                        str(main_identifier) + "." + str(identifier),
                        token_data
                    )
                )

        return registry

    def import_token(
        self,
        identifier: str, data: dict[str, Any]
    ) -> Token:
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
            registry.register(
                identifier,
                self.import_style(style_data)
            )

        return registry

    def import_style(
        self,
        data: dict[str, Any]
    ) -> Style:
        return self._create_style(
            data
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