"""
The contact form and search templates work as they are added (C77): the
contact form posts its fields to the ``store`` handler; the search box asks
for ``/search/?q=…``; the results list one entry per page found.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.event_collector import MCMSEventCollector
from mcms.data.contexts.base import DataContextType
from mcms.data.contexts.executor import DataContextExecutor
from mcms.data.resolvers.resolver import DataResolver
from mcms.pages import search
from mcms.render.renderer import Renderer, RenderMode
from mcms.templates.builtin import register_builtin_templates
from mcms.templates.registry import TemplateRegistry


def _registries() -> tuple[ComponentRegistry, TemplateRegistry]:
    components = ComponentRegistry()
    register_builtin_components(components)
    templates = TemplateRegistry()
    register_builtin_templates(templates)
    return components, templates


def _nodes(tree: Any, component_id: str) -> list[Any]:
    return [node for node in tree.nodes.values() if node.component_id == component_id]


def test_the_contact_form_posts_its_fields_to_the_store_handler() -> None:
    components, templates = _registries()
    tree = templates.get("contact-form").tree
    tree.validate_values(components)

    (form,) = _nodes(tree, "form")
    assert form.values["action"] == "/forms/store/"
    assert form.values["method"] == "post"
    names = {
        node.values.get("name")
        for node in tree.nodes.values()
        if node.component_id in ("input", "text_area")
    }
    assert names == {"form", "name", "email", "message"}
    # Each field is inside its label (no ids to keep in step).
    for field in [*_nodes(tree, "text_area"), *_nodes(tree, "input")]:
        if field.values.get("type") != "hidden":
            assert tree.get_node(tree.parent_mapping[field.id]).component_id == "label"


def test_the_search_box_asks_for_the_search_page() -> None:
    components, templates = _registries()
    tree = templates.get("search-box").tree
    tree.validate_values(components)

    (form,) = _nodes(tree, "form")
    assert (form.values["action"], form.values["method"]) == ("/search/", "get")
    assert [node.values["name"] for node in _nodes(tree, "input")] == ["q"]


def test_the_search_results_list_each_page_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    components, templates = _registries()
    tree = templates.get("search-results").tree
    tree.validate_values(components)
    found = [
        {"title": "About us", "path": "/about/", "description": "", "excerpt": "We…"},
        {"title": "Team", "path": "/team/", "description": "", "excerpt": "Our…"},
    ]
    seen: list[str] = []

    def fake_search(text: str, site_id: int) -> list[dict[str, str]]:
        seen.append(text)
        return found

    monkeypatch.setattr(search, "search_pages", fake_search)
    monkeypatch.setattr("mcms.sites.services.default_site_id", lambda: 1, raising=False)
    resolver = DataResolver(resolvers={})
    resolver.register(DataContextType.SEARCH, search.SearchDataSourceResolver())
    request = Mock()
    request.GET = {"q": "about"}
    monkeypatch.setattr(
        "mcms.sites.services.current_site", lambda request: Mock(id=1), raising=False
    )
    events = MCMSEventCollector()

    html = Renderer(components, DataContextExecutor(resolver)).render(
        tree, None, request, event_collector=events, mode=RenderMode.PUBLIC
    )

    assert seen == ["about"]
    assert 'href="/about/"' in html and ">About us<" in html
    assert 'href="/team/"' in html and "Our…" in html
    assert not [event for event in events.events if event.severity.value == "error"]
