"""Exporter (mcms.design.serialization)."""

import json
from pathlib import Path
from typing import Any

from mcms.design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms.design.styles.style import Style
from mcms.design.theme import Theme


class JSONExporter:
    """
    Exports Theme objects to JSON.
    """

    def __init__(
        self,
        value_serialization_registry: ValueSerializationRegistry,
    ) -> None:
        self.value_serialization_registry = value_serialization_registry

    def export_file(
        self,
        theme: Theme,
        path: Path,
    ) -> None:
        """
        Export a theme to a JSON file.
        """

        with path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                self.export_dict(theme),
                file,
                indent=4,
                sort_keys=False,
            )

    def export_dict(
        self,
        theme: Theme,
    ) -> dict[str, Any]:
        """
        Export a theme to a dictionary.
        """

        return {
            "breakpoints": self._export_breakpoints(theme),
            "metadata": self._export_metadata(theme),
            "tokens": self._export_tokens(theme),
            "styles": self._export_styles(theme),
            "animations": self.export_animations(theme),
            "effects": self.export_effects(theme),
        }

    def export_metadata(self, theme: Theme) -> dict[str, Any]:
        """Export the theme's metadata."""
        return self._export_metadata(theme)

    def export_tokens(self, theme: Theme) -> dict[str, Any]:
        """Export the theme's tokens."""
        return self._export_tokens(theme)

    def export_styles(self, theme: Theme) -> dict[str, Any]:
        """Export the theme's styles."""
        return self._export_styles(theme)

    def export_breakpoints(self, theme: Theme) -> dict[str, Any]:
        """Export the theme's breakpoints."""
        return self._export_breakpoints(theme)

    def export_effects(self, theme: Theme) -> dict[str, Any]:
        """Export effects (name → style)."""
        return {
            name: self._remove_empty(self._export_style(style))
            for name, style in theme.effects.items()
        }

    def export_effect(self, style: Style) -> dict[str, Any]:
        """Export one effect."""
        return self._remove_empty(self._export_style(style))

    def export_animations(self, theme: Theme) -> dict[str, Any]:
        """Export keyframe animations."""
        return {
            name: {frame: dict(properties) for frame, properties in frames.items()}
            for name, frames in theme.animations.items()
        }

    def _export_breakpoints(self, theme: Theme) -> dict[str, Any]:
        breakpoint_dict = {}
        for key, breakpoint in theme.breakpoints.items():
            breakpoint_dict[key] = breakpoint.query

        return breakpoint_dict

    def _export_metadata(
        self,
        theme: Theme,
    ) -> dict[str, Any]:
        """
        Export theme metadata.
        """

        breakpoint_dict = self._export_breakpoints(theme)

        metadata: dict[str, Any] = {
            "identifier": theme.identifier,
            "name": theme.name,
            "description": theme.description,
            "version": theme.version,
            "author": theme.author,
        }

        if breakpoint_dict:
            metadata["responsive"] = {"breakpoints": breakpoint_dict}

        return metadata

    def _export_tokens(
        self,
        theme: Theme,
    ) -> dict[str, Any]:
        """
        Export theme tokens.
        """

        res_json: dict[str, dict[str, Any]] = {}

        for token in theme.tokens:
            parent_token = token.split(".")[0]
            main_token = ".".join(token.split(".")[1:])

            if parent_token not in res_json.keys():
                res_json[parent_token] = {}

            res_json[parent_token] |= {
                main_token: self.value_serialization_registry.serialize(
                    theme.tokens.get(token).value,
                )
            }

        return self._remove_empty(res_json)

    def _export_styles(
        self,
        theme: Theme,
    ) -> dict[str, Any]:
        """
        Export theme styles.
        """

        # A style without properties yet is kept: it was just added in the
        # theme editor ("Add Style"), and dropping it lost it (C75).
        return {
            identifier: self._export_style(style)
            for identifier, style in theme.styles.items()
        }

    def _export_style(
        self,
        style: Style,
    ) -> dict[str, Any]:
        """
        Export a Style recursively.
        """

        new_style: dict[str, Any] = {}

        if style.properties:
            new_style["properties"] = dict(style.properties)

        if style.states:
            new_state = {}
            for identifier, child in style.states.items():
                new_state[identifier] = self._remove_empty(self._export_style(child))
            new_style["states"] = new_state

        if style.responsive:
            new_responsive = {}
            for identifier, child in style.responsive.items():
                new_responsive[identifier] = self._remove_empty(
                    self._export_style(child)
                )
            new_style["responsive"] = new_responsive

        if style.effects:
            new_style["effects"] = list(style.effects)

        if style.animations:
            new_style["animations"] = list(style.animations)

        if style.extends:
            new_style["extends"] = style.extends

        return new_style

    def _remove_empty(
        self,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Remove empty values from a dictionary.
        """
        if not data:
            return {}

        return {
            key: value
            for key, value in data.items()
            if value
            not in (
                None,
                {},
                [],
                (),
            )
        }

    # def _export_effects(
    #     self,
    #     theme: Theme,
    # ) -> dict[str, Any]:
    #     """
    #     Export theme effects.
    #     """

    #     return self._remove_empty({
    #         identifier: effect.to_dict()
    #         for identifier, effect
    #         in theme.effects.items()
    #     })

    # def _export_animations(
    #     self,
    #     theme: Theme,
    # ) -> dict[str, Any]:
    #     """
    #     Export theme animations.
    #     """

    #     return self._remove_empty({
    #         identifier: animation.to_dict()
    #         for identifier, animation
    #         in theme.animations.items()
    #     })
