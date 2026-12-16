"""JSON data sources: ``.json`` files among the project's static files."""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath, PureWindowsPath

from django.contrib.staticfiles import finders

from mcms.data.exceptions import RuntimeContextError


def resolve_json_source(source: str) -> Path:
    """
    Return the file for a JSON data source, found among the project's static files.

    Only ``.json`` files that Django's staticfiles finders can locate are
    allowed. Static files are public anyway, so this never exposes a file the
    site does not already serve; an absolute path or one containing ``..`` is
    rejected before any lookup.

    Parameters
    ----------
    source:
        Static path of the file, e.g. ``"data/destinations.json"``.

    Returns
    -------
    Path
        The file to read.

    Raises
    ------
    RuntimeContextError
        If the path is not allowed or no such static file exists.
    """
    relative = PurePosixPath(source.replace("\\", "/"))
    windows = PureWindowsPath(source)
    if (
        relative.is_absolute()
        or windows.is_absolute()
        or windows.drive
        or ".." in relative.parts
    ):
        raise RuntimeContextError(
            f"JSON data source '{source}' must be a path inside the static files, "
            "without '..'."
        )
    if relative.suffix.lower() != ".json":
        raise RuntimeContextError(f"JSON data source '{source}' must be a .json file.")

    found = finders.find(str(relative))
    if not found:
        raise RuntimeContextError(
            f"JSON data source '{source}' was not found in the static files."
        )
    # find() returns a list only when called with find_all=True.
    return Path(found if isinstance(found, str) else found[0])


def read_json_source(source: str) -> object:
    """
    Read and parse a JSON data source.

    Raises
    ------
    RuntimeContextError
        If the path is not allowed, the file is missing, or it is not JSON.
    """
    path = resolve_json_source(source)
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeContextError(
            f"JSON data source '{source}' could not be read: {error}"
        ) from error
