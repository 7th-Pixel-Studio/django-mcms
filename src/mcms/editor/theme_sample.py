"""
The theme editor's sample page: every component, in every variant.

A theme is judged by how it styles everything a page can hold, so the theme
editor previews it on this page by default (or on a page the editor chooses).
The page is built from the component registry each time, so components added
later, also by plugins, are shown too; it is never stored, never published and
uses no layout.

- Components are grouped by category, each under its name.
- A component with a *variant-like* choice field (``variant``, ``level``,
  ``type``…, or the field that chooses its HTML tag) is shown once per value.
- Components that only make sense inside another (a list item, a table cell,
  an option) are shown inside it; containers are shown with sample content.
- Overlays (dialogs, modals) are closed until opened, as on a page.
- Given the theme's animations and effects, two last sections show each one
  on a card: animations play on load (the editor's **Play** replays them);
  effects are switched on, so hovering a card shows its effect.
"""

from __future__ import annotations

import base64
import struct
import zlib
from collections.abc import Callable, Iterable, Mapping
from typing import Any

from mcms.components.component import Component
from mcms.components.html import HTMLTagMap
from mcms.content.fields.selection.choice import ChoiceField
from mcms.design.styles.style import Style
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree

#: Choice fields that change how a component looks (shown once per value).
VARIANT_FIELDS = frozenset(
    {"variant", "level", "type", "size", "tone", "direction", "data-direction"}
)

#: Components never shown on their own: shown inside their parent instead,
#: or with no look of their own (``empty``), and those showing a site's
#: content (``shared_section``, ``menu``).
PARTS = frozenset(
    {
        "empty",
        "shared_section",
        "menu",
        "list_item",
        "option",
        "legend",
        "figcaption",
        "caption",
        "table_head",
        "table_body",
        "table_foot",
        "table_row",
        "table_header",
        "table_cell",
    }
)

#: Components that hold others: shown with three sample children.
CONTAINERS = frozenset(
    {
        "container",
        "grid",
        "row",
        "column",
        "cluster",
        "stack",
        "content",
        "primary",
        "section",
        "article",
        "sidebar",
        "header",
        "footer",
        "navigation",
        "main",
        "alert",
        "toast",
        "dialog",
        "modal",
    }
)

#: Category order (others follow, alphabetically).
CATEGORY_ORDER = (
    "content",
    "display",
    "feedback",
    "form",
    "media",
    "navigation",
    "structure",
    "layout",
    "overlay",
)


def _png(width: int, height: int, rgb: tuple[int, int, int]) -> str:
    """Return a solid-colour PNG as a ``data:`` URL (allowed where images load)."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    row = b"\x00" + bytes(rgb) * width
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(row * height, 9))
        + chunk(b"IEND", b"")
    )
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


#: A placeholder picture for images and avatars.
SAMPLE_IMAGE = _png(320, 180, (203, 213, 225))
SAMPLE_AVATAR = _png(64, 64, (148, 163, 184))


def _sample_value(component: Component, name: str, field: Any) -> Any:
    """A value for a required field without a default."""
    if name == "src":
        return (
            SAMPLE_AVATAR if component.metadata.identifier == "avatar" else SAMPLE_IMAGE
        )
    kind = getattr(field, "identifier", "text")
    if isinstance(field, ChoiceField) and field.choices:
        return field.choices[0].value
    if kind == "boolean":
        return False
    if kind in ("integer", "float", "decimal"):
        return 1
    if kind == "url":
        return "#"
    return f"Sample {name.replace('-', ' ')}"


def _values(component: Component, **overrides: Any) -> dict[str, Any]:
    """The component's defaults, sample values for the rest, then ``overrides``."""
    values: dict[str, Any] = {}
    for name, field in component.fields.items():
        if name == "id":
            continue
        if field.default is not None:
            values[name] = field.default
        elif field.required:
            values[name] = _sample_value(component, name, field)
    if name_ := component.content_field:
        if not values.get(name_):
            values[name_] = component.metadata.label
    if component.metadata.identifier in ("image", "avatar"):
        values["src"] = values.get("src") or SAMPLE_IMAGE
        values["alt"] = values.get("alt") or "Sample picture"
    values.update(overrides)
    return values


class _Builder:
    """Builds the sample tree from a component registry."""

    def __init__(
        self,
        components: Mapping[str, Component],
        root: RenderNode | None = None,
        *,
        animations: Iterable[str] = (),
        effects: Iterable[str] = (),
    ) -> None:
        self.components = components
        self.tree = RenderTree(root=root or RenderNode("container"))
        self.animations = list(animations)
        self.effects = list(effects)

    # --- nodes ----------------------------------------------------------

    def node(self, parent: RenderNode, component_id: str, **values: Any) -> RenderNode:
        """Add a node of ``component_id`` (with sample values) under ``parent``."""
        component = self.components[component_id]
        node = RenderNode(component_id, _values(component, **values))
        self.tree.add_child(parent.id, node)
        return node

    def text(self, parent: RenderNode, component_id: str, text: str) -> RenderNode:
        """Add a component with ``text`` as its content."""
        field = self.components[component_id].content_field or "content"
        return self.node(parent, component_id, **{field: text})

    def has(self, *component_ids: str) -> bool:
        return all(component_id in self.components for component_id in component_ids)

    # --- children of composite components --------------------------------

    def children(self, node: RenderNode) -> None:
        """Add the content a composite component needs to show itself."""
        fill: dict[str, Callable[[RenderNode], None]] = {
            "list": self._list,
            "table": self._table,
            "select": self._options,
            "data_list": self._options,
            "field_set": self._field_set,
            "form": self._form,
            "figure": self._figure,
        }
        if node.component_id in fill:
            fill[node.component_id](node)
        elif node.component_id in CONTAINERS and self.has("paragraph"):
            for number in (1, 2, 3):
                self.text(node, "paragraph", f"Item {number}")

    def _list(self, node: RenderNode) -> None:
        if self.has("list_item"):
            for text in ("First item", "Second item", "Third item"):
                self.text(node, "list_item", text)

    def _options(self, node: RenderNode) -> None:
        if self.has("option"):
            for text in ("First option", "Second option", "Third option"):
                self.text(node, "option", text)

    def _table(self, node: RenderNode) -> None:
        if not self.has("table_head", "table_body", "table_row"):
            return
        if self.has("caption"):
            self.text(node, "caption", "A sample table")
        head_row = self.node(self.node(node, "table_head"), "table_row")
        for text in ("Name", "Value"):
            if self.has("table_header"):
                self.text(head_row, "table_header", text)
        body = self.node(node, "table_body")
        for number in (1, 2):
            row = self.node(body, "table_row")
            for text in (f"Row {number}", str(number * 10)):
                if self.has("table_cell"):
                    self.text(row, "table_cell", text)
        if self.has("table_foot", "table_cell"):
            foot_row = self.node(self.node(node, "table_foot"), "table_row")
            for text in ("Total", "30"):
                self.text(foot_row, "table_cell", text)

    def _field_set(self, node: RenderNode) -> None:
        if self.has("legend"):
            self.text(node, "legend", "A group of fields")
        self._labelled_input(node)

    def _form(self, node: RenderNode) -> None:
        self._labelled_input(node)
        if self.has("button"):
            self.node(node, "button", content="Send", type="submit")

    def _labelled_input(self, node: RenderNode) -> None:
        if self.has("label"):
            self.text(node, "label", "Your name")
        if self.has("input"):
            self.node(node, "input", type="text", placeholder="Jane Doe")

    def _figure(self, node: RenderNode) -> None:
        if self.has("image"):
            self.node(node, "image")
        if self.has("figcaption"):
            self.text(node, "figcaption", "A caption for the picture")

    # --- the page ---------------------------------------------------------

    def variants(self, component: Component) -> list[tuple[str, dict[str, Any]]]:
        """``(label, values)`` per variant of the component (at least one)."""
        tag_field = (
            component.html_tag.field
            if isinstance(component.html_tag, HTMLTagMap)
            else None
        )
        found: list[tuple[str, dict[str, Any]]] = []
        for name, field in component.fields.items():
            if not isinstance(field, ChoiceField):
                continue
            if name not in VARIANT_FIELDS and name != tag_field:
                continue
            for choice in field.choices:
                shown = choice.value if choice.value != "" else "default"
                found.append((f"{name}: {shown}", {name: choice.value}))
        if "disabled" in component.fields:
            found.append(("disabled", {"disabled": True}))
        return found or [("", {})]

    def sample(self, parent: RenderNode, component: Component) -> None:
        """Add the component's name, then one sample per variant."""
        identifier = component.metadata.identifier
        if self.has("heading"):
            self.node(parent, "heading", level=3, content=component.metadata.label)
        for label, values in self.variants(component):
            if label and self.has("small"):
                self.text(parent, "small", label)
            node = self.node(parent, identifier, **values)
            self.children(node)

    def build(self) -> RenderTree:
        """Return the whole sample page."""
        root = self.tree.root
        if self.has("heading", "paragraph"):
            self.node(root, "heading", level=1, content="Theme sample page")
            self.text(
                root,
                "paragraph",
                "Every component, in each of its variants, styled by this theme.",
            )
        by_category: dict[str, list[Component]] = {}
        for identifier, component in self.components.items():
            if identifier not in PARTS:
                category = str(component.metadata.category or "other")
                by_category.setdefault(category, []).append(component)
        for category in sorted(by_category, key=_category_key):
            section = self.node(root, "section") if self.has("section") else root
            if self.has("heading"):
                self.node(section, "heading", level=2, content=category.title())
            for component in sorted(
                by_category[category], key=lambda item: str(item.metadata.label).lower()
            ):
                self._safely(section, component)
        self._motion_section(
            "Animations",
            "Each of the theme's animations, played when the page loads.",
            self.animations,
            lambda name: {"motion": name, "motion_trigger": "load"},
            None,
        )
        self._motion_section(
            "Effects",
            "Each of the theme's effects, switched on. Point at a card to see "
            "effects that react to it.",
            self.effects,
            lambda name: {},
            lambda name: Style(effects=(name,)),
        )
        return self.tree

    def _motion_section(
        self,
        title: str,
        intro: str,
        names: list[str],
        values: Callable[[str], dict[str, Any]],
        style: Callable[[str], Style] | None,
    ) -> None:
        """Add a section with one card per animation or effect."""
        if not names or not self.has("section", "heading", "paragraph"):
            return
        section = self.node(self.tree.root, "section")
        self.node(section, "heading", level=2, content=title)
        self.text(section, "paragraph", intro)
        grid = self.node(section, "grid") if self.has("grid") else section
        card_component = "article" if self.has("article") else "container"
        for name in names:
            extra: dict[str, Any] = {}
            if card_component == "article" and "card" in (
                self.components["article"].metadata.variants
            ):
                extra["variant"] = "card"
            card = self.node(grid, card_component, **extra, **values(name))
            if style is not None:
                card.style = style(name)
            self.node(card, "heading", level=3, content=name)
            self.text(card, "paragraph", f"A card with '{name}'.")

    def _safely(self, parent: RenderNode, component: Component) -> None:
        """
        Add a component's samples, grouped; leave the component out if its
        samples do not validate (often a plugin's the sample cannot fill in),
        rather than lose the whole preview.
        """
        wrapper = "stack" if self.has("stack") else "container"
        part = _Builder(self.components, root=RenderNode(wrapper))
        try:
            part.sample(part.tree.root, component)
            part.tree.validate_values(_Lookup(self.components))
        except Exception:  # noqa: BLE001 - any failure only drops this sample
            return
        self.tree.insert_tree(parent.id, part.tree)


class _Lookup:
    """Component lookup over a mapping (what ``validate_values`` needs)."""

    def __init__(self, components: Mapping[str, Component]) -> None:
        self.components = components

    def get(self, identifier: str) -> Component:
        return self.components[identifier]


def _category_key(category: str) -> tuple[int, str]:
    try:
        return (CATEGORY_ORDER.index(category), category)
    except ValueError:
        return (len(CATEGORY_ORDER), category)


def theme_sample_tree(
    components: Iterable[tuple[str, Component]],
    *,
    animations: Iterable[str] = (),
    effects: Iterable[str] = (),
) -> RenderTree:
    """
    Return the sample page for the components ``(identifier, component)``.

    Pass ``component_registry.items()``, and the theme's animation and effect
    names to show them too.
    """
    return _Builder(dict(components), animations=animations, effects=effects).build()
