"""
Theme files (M9): exporting a theme gives a file that imports back to the
same theme, for the default theme and every baseline theme; reading a file
refuses what is not a theme file.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcms.design.checker import check_theme
from mcms.design.repository import ThemeRepository
from mcms.design.transfer import (
    FORMAT_KEY,
    MAX_THEME_FILE_BYTES,
    THEME_FORMAT,
    ThemeImportError,
    read_theme_file,
    theme_file_data,
    theme_file_name,
    theme_file_text,
)
from mcms.seeds.bundle import BUILTIN_BUNDLES_DIR
from tests.design.conftest_helpers import design_manager

SRC = Path(__file__).resolve().parents[2] / "src" / "mcms"
THEME_FILES = [SRC / "design" / "themes" / "default-theme.json"] + sorted(
    BUILTIN_BUNDLES_DIR.glob("baseline-*/theme.json")
)


def _repository() -> ThemeRepository:
    manager = design_manager()
    return ThemeRepository(manager.importer, manager.exporter)


@pytest.mark.parametrize("path", THEME_FILES, ids=lambda path: path.parent.name)
def test_export_then_import_gives_the_same_theme(path: Path) -> None:
    repository = _repository()
    theme = repository.importer.import_file(path)

    text = theme_file_text(theme, repository)
    again = repository.importer.import_dict(read_theme_file(text.encode("utf-8")))

    assert again == theme
    assert check_theme(json.loads(text)) == []


def test_the_file_carries_its_format_and_no_editor_copy_of_breakpoints() -> None:
    repository = _repository()
    theme = repository.importer.import_file(THEME_FILES[0])

    data = theme_file_data(theme, repository)

    assert data[FORMAT_KEY] == THEME_FORMAT
    assert "breakpoints" not in data
    assert data["metadata"]["responsive"]["breakpoints"]["md"] == "(min-width: 48rem)"
    assert set(data) >= {"metadata", "tokens", "styles", "animations", "effects"}
    assert theme_file_name(theme) == "default.json"


def test_seed_theme_files_without_the_format_key_are_read() -> None:
    data = read_theme_file(THEME_FILES[1].read_bytes())

    assert data["metadata"]["identifier"].startswith("baseline-")


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b"\xff\xfe", "not UTF-8"),
        (b"{nope", "not JSON"),
        (b"[1, 2]", "JSON object"),
        (json.dumps({FORMAT_KEY: 99}).encode(), "format 99"),
        (b" " * (MAX_THEME_FILE_BYTES + 1), "larger than"),
    ],
)
def test_what_is_not_a_theme_file_is_refused(raw: bytes, message: str) -> None:
    with pytest.raises(ThemeImportError, match=message):
        read_theme_file(raw)
