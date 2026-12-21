"""The admin's editor of a menu's links."""

from __future__ import annotations

import json
from typing import Any

from django import forms


class MenuItemsWidget(forms.Textarea):
    """
    A menu's links as JSON, edited with ``mcms_menus/menu_editor.js``.

    Without JavaScript the JSON itself can be edited. ``pages`` are the pages
    a link may lead to: ``{"id", "title", "path"}``.
    """

    template_name = "mcms_menus/menu_items_widget.html"

    def __init__(self, pages: list[dict[str, str]] | None = None) -> None:
        """Offer ``pages`` to page links."""
        super().__init__(
            attrs={"rows": 12, "class": "mcms-menu-json", "spellcheck": "false"}
        )
        self.pages = pages or []

    def format_value(self, value: Any) -> str:
        """The links as indented JSON (``[]`` when empty)."""
        if value in (None, ""):
            return "[]"
        if isinstance(value, str):
            return value
        return json.dumps(value, indent=2, ensure_ascii=False)

    def get_context(
        self, name: str, value: Any, attrs: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Add the pages to the template's context."""
        context = super().get_context(name, value, attrs)
        context["widget"]["pages"] = self.pages
        return context

    class Media:
        """The editor's script and styles."""

        css = {"all": ("mcms_menus/menu_editor.css",)}
        js = ("mcms_menus/menu_editor.js",)
