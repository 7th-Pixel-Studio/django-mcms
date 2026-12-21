"""
The theme editor's sample page (6.2): every component, in every variant,
valid and rendering without errors, and no layout.
"""

from __future__ import annotations

from unittest.mock import Mock

from mcms.components.builtin import register_builtin_components
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.selection.choice import ChoiceField
from mcms.core.event_collector import MCMSEventCollector
from mcms.editor.theme_sample import PARTS, VARIANT_FIELDS, theme_sample_tree
from mcms.render.renderer import Renderer, RenderMode


def _registry() -> ComponentRegistry:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    return registry


def test_every_component_is_on_the_sample_page() -> None:
    registry = _registry()

    tree = theme_sample_tree(registry.items())

    shown = {node.component_id for node in tree.nodes.values()}
    assert {identifier for identifier, _ in registry.items()} - shown == {
        "empty",
        "shared_section",
        "menu",
    }


def test_every_variant_is_shown() -> None:
    registry = _registry()
    tree = theme_sample_tree(registry.items())

    for identifier, component in registry.items():
        if identifier in PARTS:
            continue
        for name, field in component.fields.items():
            if isinstance(field, ChoiceField) and name in VARIANT_FIELDS:
                shown = {
                    node.values.get(name)
                    for node in tree.nodes.values()
                    if node.component_id == identifier
                }
                wanted = {choice.value for choice in field.choices}
                assert wanted <= shown, f"{identifier}.{name}"


def test_the_sample_page_is_valid_and_renders_without_problems() -> None:
    registry = _registry()
    tree = theme_sample_tree(registry.items())
    events = MCMSEventCollector()

    tree.validate_values(registry)
    html = Renderer(registry, Mock()).render(
        tree, None, event_collector=events, mode=RenderMode.EDITOR
    )

    assert "Theme sample page" in html
    assert not list(events.events)


def test_a_component_the_sample_cannot_fill_in_is_left_out() -> None:
    """A plugin component whose values the sample cannot satisfy is skipped."""
    components = dict(_registry().items())
    picky = Mock()
    picky.metadata = ComponentMetadata(
        identifier="picky", label="Picky", description="", category="content"
    )
    picky.fields = {}
    picky.content_field = None
    picky.html_tag = "span"
    picky.validate_values.side_effect = ValueError("never happy")
    components["picky"] = picky

    tree = theme_sample_tree(components.items())

    shown = {node.component_id for node in tree.nodes.values()}
    assert "picky" not in shown
    assert "paragraph" in shown
