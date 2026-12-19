"""
Security behaviour of data binding (review items S3, S5 and S6).

* Expressions cannot reach names starting with ``_`` (S5).
* ``resolve_text`` escapes the author's text and every data value (S3).
* JSON data sources are limited to ``.json`` static files (S6).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path

import pytest

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataExpressionError, RuntimeContextError
from mcms.data.expressions.base import DataExpression
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.retrieval import json as json_retrieval
from mcms.data.retrieval.json import resolve_json_source


@dataclass
class _Author:
    name: str = "Ann <Admin>"
    _secret: str = "hidden"


@dataclass
class _Post:
    title: str = "Hello"
    author: _Author = field(default_factory=_Author)


def _context() -> RuntimeDataContext:
    return RuntimeDataContext({"post": _Post()})


# --- S5: private names -----------------------------------------------------


@pytest.mark.parametrize(
    "path",
    ["post.__class__", "post.__class__.__name__", "post.author._secret", "_post.title"],
)
def test_expressions_cannot_use_names_starting_with_underscore(path: str) -> None:
    with pytest.raises(DataExpressionError, match="not allowed"):
        DataExpression(path=path).resolve(_context())


def test_ordinary_nested_names_still_resolve() -> None:
    assert DataExpression(path="post.author.name").resolve(_context()) == "Ann <Admin>"


# --- S3: escaped text resolution ----------------------------------------------


def test_resolve_text_escapes_data_values() -> None:
    result = DataValueResolver().resolve_text(
        "--post.author.name--", _context(), escape
    )

    assert result == "Ann &lt;Admin&gt;"


def test_resolve_text_escapes_literal_text_and_values() -> None:
    result = DataValueResolver().resolve_text(
        "<i>--post.title--</i> by --post.author.name--", _context(), escape
    )

    assert result == "&lt;i&gt;Hello&lt;/i&gt; by Ann &lt;Admin&gt;"


def test_resolve_text_escapes_text_without_expressions() -> None:
    result = DataValueResolver().resolve_text("a < b", _context(), escape)

    assert result == "a &lt; b"


# --- S6: JSON data sources -----------------------------------------------------


@pytest.mark.parametrize(
    "source",
    ["/etc/passwd.json", "../settings.json", "data/../../secret.json", "C:/x.json"],
)
def test_json_source_rejects_paths_outside_static_files(source: str) -> None:
    with pytest.raises(RuntimeContextError):
        resolve_json_source(source)


@pytest.mark.parametrize("source", ["data/settings.py", ".env", "data/list"])
def test_json_source_must_be_a_json_file(source: str) -> None:
    with pytest.raises(RuntimeContextError, match=r"\.json"):
        resolve_json_source(source)


def test_json_source_must_exist_in_static_files(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(json_retrieval.finders, "find", lambda path: None)

    with pytest.raises(RuntimeContextError, match="not found"):
        resolve_json_source("data/missing.json")


def test_json_source_returns_the_static_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    target = tmp_path / "destinations.json"
    target.write_text("[]", encoding="utf-8")
    looked_up: list[str] = []

    def find(path: str) -> str:
        looked_up.append(path)
        return str(target)

    monkeypatch.setattr(json_retrieval.finders, "find", find)

    assert resolve_json_source("data/destinations.json") == target
    assert looked_up == ["data/destinations.json"]
