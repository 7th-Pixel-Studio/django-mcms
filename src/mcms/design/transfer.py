"""
Exporting and importing themes as JSON files (M9).

A theme file is the theme in its JSON form (``metadata``, ``tokens``,
``styles``, ``animations``, ``effects``), plus ``"mcms_theme_format": 1``
so it can be told apart from other JSON files. The seed bundles'
``theme.json`` files are theme files too (without the format key, which is
optional on import).

Importing checks the file with the theme checker first and saves nothing if
it has errors. When a theme with the same identifier exists, the caller
chooses:

* ``replace``: the stored theme gets the file's design and description. It
  keeps its id, so the sites that use it, and whether it is active, stay;
* ``copy``: the file is imported as a new theme under another identifier.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Final

from mcms.core.exceptions import MCMSError
from mcms.design.checker import IDENTIFIER, Problem, check_theme, errors
from mcms.design.models.theme import ThemeModel
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme

#: The format number written into exported files.
THEME_FORMAT: Final[int] = 1

#: Key of the format number.
FORMAT_KEY: Final[str] = "mcms_theme_format"

#: The largest theme file accepted (the baseline themes are about 40 KB).
MAX_THEME_FILE_BYTES: Final[int] = 2 * 1024 * 1024


class ThemeImportError(MCMSError):
    """A theme file cannot be imported; ``problems`` lists checker errors, if any."""

    def __init__(self, message: str, problems: list[Problem] | None = None) -> None:
        self.problems = list(problems or [])
        super().__init__(message)


class ThemeExistsError(ThemeImportError):
    """A theme with the file's identifier exists and no choice was made."""

    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        super().__init__(
            f"A theme with the identifier {identifier!r} exists: replace it, or "
            "import the file as a copy under another identifier."
        )


class OnConflict(StrEnum):
    """What to do when a theme with the file's identifier exists."""

    #: Refuse (the default): nothing is saved.
    REFUSE = "refuse"
    #: Give the stored theme the file's design; it keeps its id and sites.
    REPLACE = "replace"
    #: Import as a new theme under another identifier.
    COPY = "copy"


@dataclass(frozen=True, slots=True)
class ImportResult:
    """What an import did."""

    theme: Theme
    #: Whether an existing theme was replaced (else a new one was created).
    replaced: bool


def theme_file_data(theme: Theme, repository: ThemeRepository) -> dict[str, Any]:
    """Return the JSON data of ``theme``'s file."""
    data = repository.exporter.export_dict(theme)
    # Breakpoints are in metadata.responsive; the top-level copy is only for
    # the editor.
    data.pop("breakpoints", None)
    return {FORMAT_KEY: THEME_FORMAT, **data}


def theme_file_text(theme: Theme, repository: ThemeRepository) -> str:
    """Return the text of ``theme``'s file (indented JSON, UTF-8 characters kept)."""
    return (
        json.dumps(theme_file_data(theme, repository), indent=2, ensure_ascii=False)
        + "\n"
    )


def theme_file_name(theme: Theme) -> str:
    """Return the file name a theme is exported as: ``<identifier>.json``."""
    return f"{theme.identifier}.json"


def read_theme_file(raw: bytes | str) -> dict[str, Any]:
    """
    Parse a theme file.

    Raises
    ------
    ThemeImportError
        If it is too large, not UTF-8, not JSON, not a JSON object, or of a
        newer format than this version of MCMS reads.
    """
    if len(raw) > MAX_THEME_FILE_BYTES:
        raise ThemeImportError(
            f"The file is larger than {MAX_THEME_FILE_BYTES // (1024 * 1024)} MB; "
            "a theme file is much smaller."
        )
    try:
        text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        data = json.loads(text)
    except UnicodeDecodeError as error:
        raise ThemeImportError("The file is not UTF-8 text.") from error
    except json.JSONDecodeError as error:
        raise ThemeImportError(
            f"The file is not JSON (line {error.lineno}, column {error.colno}: "
            f"{error.msg})."
        ) from error
    if not isinstance(data, dict):
        raise ThemeImportError("A theme file is a JSON object.")
    version = data.get(FORMAT_KEY, THEME_FORMAT)
    if not isinstance(version, int) or version > THEME_FORMAT:
        raise ThemeImportError(
            f"The file uses theme format {version!r}; this version of MCMS reads "
            f"format {THEME_FORMAT}."
        )
    return data


def file_identifier(data: dict[str, Any]) -> str:
    """Return the identifier a theme file declares (``""`` if none)."""
    metadata = data.get("metadata")
    identifier = metadata.get("identifier") if isinstance(metadata, dict) else None
    return identifier if isinstance(identifier, str) else ""


def import_theme(
    data: dict[str, Any],
    repository: ThemeRepository,
    *,
    on_conflict: OnConflict = OnConflict.REFUSE,
    copy_identifier: str = "",
    copy_name: str = "",
) -> ImportResult:
    """
    Store the theme in ``data`` (a parsed theme file).

    Raises
    ------
    ThemeImportError
        If the theme checker finds errors (``problems`` lists them), or the
        copy's identifier is not valid or taken.
    ThemeExistsError
        If the identifier is taken and ``on_conflict`` is ``REFUSE``.
    """
    data = {key: value for key, value in data.items() if key != FORMAT_KEY}
    found = errors(check_theme(data))
    if found:
        raise ThemeImportError(
            f"The theme has {len(found)} error(s); nothing was imported.", found
        )

    identifier = file_identifier(data)
    existing = ThemeModel.objects.filter(identifier=identifier).first()
    if existing is not None and on_conflict is OnConflict.COPY:
        identifier = copy_identifier.strip()
        if not IDENTIFIER.fullmatch(identifier):
            raise ThemeImportError(
                "The copy needs an identifier of lowercase letters, digits and '-'."
            )
        if ThemeModel.objects.filter(identifier=identifier).exists():
            raise ThemeImportError(
                f"A theme with the identifier {identifier!r} exists."
            )
        metadata = dict(data["metadata"])
        metadata["identifier"] = identifier
        metadata["name"] = copy_name.strip() or f"{metadata.get('name')} (copy)"
        data = {**data, "metadata": metadata}
        existing = None
    elif existing is not None and on_conflict is not OnConflict.REPLACE:
        raise ThemeExistsError(identifier)

    # Checked above: the importer need not check again.
    theme = repository.importer.import_dict(data, check=False)
    if existing is not None:
        repository.update_theme(existing.id, theme)
        return ImportResult(repository.get_by_id(theme_id=existing.id), replaced=True)
    stored, _model = repository.create(theme)
    return ImportResult(stored, replaced=False)
