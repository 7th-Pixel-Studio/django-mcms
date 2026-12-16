"""Page paths with parameters: syntax and matching (M3b). No database needed."""

from __future__ import annotations

import pytest

from mcms.pages.exceptions import PageValidationError
from mcms.pages.routing import (
    compile_path,
    is_pattern,
    specificity,
    validate_path_pattern,
)


@pytest.mark.parametrize(
    ("pattern", "path", "expected"),
    [
        ("/blog/<slug>/", "/blog/hello-world/", {"slug": "hello-world"}),
        ("/blog/<slug:slug>/", "/blog/hello_world-2/", {"slug": "hello_world-2"}),
        ("/shop/<int:id>/", "/shop/42/", {"id": "42"}),
        ("/<year>/<month>/", "/2026/12/", {"year": "2026", "month": "12"}),
        ("/a.b/<x>/", "/a.b/y/", {"x": "y"}),
    ],
)
def test_patterns_match(pattern: str, path: str, expected: dict[str, str]) -> None:
    match = compile_path(pattern).fullmatch(path)

    assert match is not None
    assert match.groupdict() == expected


@pytest.mark.parametrize(
    ("pattern", "path"),
    [
        ("/blog/<slug>/", "/blog/a/b/"),
        ("/shop/<int:id>/", "/shop/abc/"),
        ("/blog/<slug:slug>/", "/blog/a b/"),
        ("/a.b/<x>/", "/axb/y/"),  # the dot is literal
        ("/blog/<slug>/", "/blog/"),
    ],
)
def test_patterns_do_not_match(pattern: str, path: str) -> None:
    assert compile_path(pattern).fullmatch(path) is None


@pytest.mark.parametrize(
    "path", ["/a/<>/", "/a/<x/", "/a/x>/", "/a/<path:x>/", "/<x>/<x>/", "/a/<1x>/"]
)
def test_malformed_patterns_are_rejected(path: str) -> None:
    with pytest.raises(PageValidationError):
        validate_path_pattern(path)


def test_plain_paths_are_valid_and_not_patterns() -> None:
    validate_path_pattern("/about/")

    assert not is_pattern("/about/")
    assert is_pattern("/blog/<slug>/")


def test_more_specific_patterns_sort_first() -> None:
    paths = ["/<page>/", "/blog/<slug>/", "/blog/featured/<slug>/"]

    assert sorted(paths, key=specificity) == [
        "/blog/featured/<slug>/",
        "/blog/<slug>/",
        "/<page>/",
    ]
