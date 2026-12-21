"""A menu's links as stored: checked, tidied, three levels at most (M12c)."""

from __future__ import annotations

from typing import Any

import pytest

from mcms.menus.exceptions import MenuError
from mcms.menus.items import MAX_LINKS, check_url, clean_items, page_ids_in


def _link(label: str = "Shop", url: str = "/shop/", **extra: Any) -> dict[str, Any]:
    return {"label": label, "url": url, **extra}


def test_links_are_tidied() -> None:
    cleaned = clean_items(
        [
            {"label": " Home ", "page": "p1", "url": "/ignored/"},
            _link(new_tab=1, children=[_link("Sale", "/shop/sale/")]),
        ],
        page_ids={"p1"},
    )

    assert cleaned == [
        {"label": "Home", "page": "p1", "url": "", "new_tab": False, "children": []},
        {
            "label": "Shop",
            "page": None,
            "url": "/shop/",
            "new_tab": True,
            "children": [
                {
                    "label": "Sale",
                    "page": None,
                    "url": "/shop/sale/",
                    "new_tab": False,
                    "children": [],
                }
            ],
        },
    ]
    assert page_ids_in(cleaned) == {"p1"}


def test_empty_is_no_links() -> None:
    assert clean_items(None) == [] and clean_items("") == [] and clean_items([]) == []


@pytest.mark.parametrize(
    "url",
    [
        "/about/",
        "#contact",
        "https://example.com/a?b=1",
        "http://example.com",
        "mailto:a@b.c",
        "tel:+15551234",
    ],
)
def test_allowed_addresses(url: str) -> None:
    assert check_url(url) == url


@pytest.mark.parametrize(
    "url",
    [
        "",
        "javascript:alert(1)",
        "//evil.example",
        "data:text/html,x",
        "ftp://x",
        "about:blank",
        "/a b/",
    ],
)
def test_refused_addresses(url: str) -> None:
    with pytest.raises(MenuError):
        check_url(url)


@pytest.mark.parametrize(
    ("items", "message"),
    [
        ({"label": "x"}, "must be a list"),
        (["x"], "not an object"),
        ([{"label": "", "url": "/a/"}], "needs a label"),
        ([{"label": "A", "page": "elsewhere"}], "not on this site"),
        ([_link(children="x")], "must be a list"),
        ([_link("x" * 101)], "at most 100"),
        (
            [_link(children=[_link(children=[_link(children=[_link()])])])],
            "at most 3 levels",
        ),
    ],
)
def test_links_that_are_refused(items: Any, message: str) -> None:
    with pytest.raises(MenuError, match=message):
        clean_items(items, page_ids={"p1"})


def test_three_levels_are_allowed() -> None:
    items = [_link(children=[_link(children=[_link()])])]

    assert clean_items(items)[0]["children"][0]["children"][0]["url"] == "/shop/"


def test_a_menu_has_a_limit() -> None:
    with pytest.raises(MenuError, match="at most"):
        clean_items([_link() for _ in range(MAX_LINKS + 1)])
