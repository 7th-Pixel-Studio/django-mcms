"""
Folders of the file library.

A folder is a path such as ``blog/2026``, stored on each file. There is no
folder table: a folder exists while a file is in it (or in a folder inside
it). ``""`` is the top level.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from django.db.models import Q

from mcms.files.exceptions import InvalidFileError

#: Longest folder path (the database column's size).
MAX_FOLDER_LENGTH = 255

#: Longest name of one folder in a path.
MAX_FOLDER_NAME_LENGTH = 60

#: Characters a folder name may not contain.
_FORBIDDEN = re.compile(r"[\x00-\x1f\x7f\\<>:\"|?*]")


def normalize_folder(text: str) -> str:
    """
    Return the folder path ``text`` names, tidied: ``" Blog / 2026/"`` → ``"blog/2026"``.

    Folder names keep their case except that surrounding spaces and empty
    parts are dropped.

    Raises
    ------
    InvalidFileError
        If a name is ``.`` or ``..``, too long, or has a character that file
        systems or URLs do not accept; the message is safe to show.
    """
    parts = [part.strip() for part in text.replace("\\", "/").split("/")]
    parts = [part for part in parts if part]
    for part in parts:
        if part in {".", ".."}:
            raise InvalidFileError(f"'{part}' cannot be a folder name.")
        if len(part) > MAX_FOLDER_NAME_LENGTH:
            raise InvalidFileError(
                f"A folder name has at most {MAX_FOLDER_NAME_LENGTH} characters."
            )
        if _FORBIDDEN.search(part):
            raise InvalidFileError(
                f"The folder name '{part}' has a character that is not allowed "
                '(\\ < > : " | ? * or a control character).'
            )
    folder = "/".join(parts)
    if len(folder) > MAX_FOLDER_LENGTH:
        raise InvalidFileError(
            f"A folder path has at most {MAX_FOLDER_LENGTH} characters."
        )
    return folder


def all_folders(used: Iterable[str]) -> list[str]:
    """Return every folder in ``used`` and the folders around them, sorted."""
    folders: set[str] = set()
    for folder in used:
        parts = [part for part in folder.split("/") if part]
        for end in range(1, len(parts) + 1):
            folders.add("/".join(parts[:end]))
    return sorted(folders, key=lambda folder: folder.casefold().split("/"))


def subfolders(folders: Iterable[str], parent: str) -> list[str]:
    """Return the folders directly inside ``parent`` (``""``: the top level)."""
    prefix = f"{parent}/" if parent else ""
    found = {
        prefix + folder[len(prefix) :].split("/", 1)[0]
        for folder in folders
        if folder.startswith(prefix) and folder != parent and folder[len(prefix) :]
    }
    return sorted(found, key=str.casefold)


def in_folder(folder: str, *, include_subfolders: bool = False) -> Q:
    """Return the query of the files in ``folder`` (and its folders, if asked)."""
    if not include_subfolders:
        return Q(folder=folder)
    if not folder:
        return Q()
    return Q(folder=folder) | Q(folder__startswith=f"{folder}/")
