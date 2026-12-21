"""
Which MCMS versions a plugin works with: ``"requires_mcms"`` (added in 0.3.0).

A requirement is one or more comparisons with a ``MAJOR.MINOR.PATCH``
version, separated by commas, all of which must hold::

    ">=0.3.0"
    ">=0.3.0, <2.0.0"

Operators: ``>=``, ``>``, ``<=``, ``<``, ``==``. An empty requirement allows
every version.
"""

from __future__ import annotations

import re
from typing import Final

from mcms import __version__
from mcms.plugins.exceptions import PluginManifestError

#: The longest requirement accepted.
MAX_REQUIREMENT_LENGTH: Final[int] = 100

_CLAUSE: Final[re.Pattern[str]] = re.compile(
    r"^\s*(>=|<=|==|>|<)\s*(0|[1-9]\d{0,5})\.(0|[1-9]\d{0,5})\.(0|[1-9]\d{0,5})\s*$"
)
_LEADING_VERSION: Final[re.Pattern[str]] = re.compile(r"^(\d+)\.(\d+)\.(\d+)")

type Version = tuple[int, int, int]
type Requirement = tuple[tuple[str, Version], ...]


def parse_requirement(text: str) -> Requirement:
    """
    Read a requirement.

    Raises
    ------
    ValueError
        If it is not one or more comparisons separated by commas.
    """
    if len(text) > MAX_REQUIREMENT_LENGTH:
        raise ValueError(f"at most {MAX_REQUIREMENT_LENGTH} characters")
    if not text.strip():
        return ()
    clauses: list[tuple[str, Version]] = []
    for part in text.split(","):
        match = _CLAUSE.fullmatch(part)
        if match is None:
            raise ValueError(
                f"{part.strip()!r} is not a comparison such as '>=0.3.0' "
                "(operators >=, >, <=, <, ==; versions MAJOR.MINOR.PATCH)"
            )
        operator, major, minor, patch = match.groups()
        clauses.append((operator, (int(major), int(minor), int(patch))))
    return tuple(clauses)


def is_valid_requirement(text: str) -> bool:
    """Whether ``text`` is a valid requirement."""
    try:
        parse_requirement(text)
    except ValueError:
        return False
    return True


def mcms_version() -> Version:
    """The running MCMS version (``0.3.0``; a suffix such as ``rc1`` is ignored)."""
    match = _LEADING_VERSION.match(__version__)
    if match is None:  # pragma: no cover - the version is always X.Y.Z
        return (0, 0, 0)
    major, minor, patch = match.groups()
    return (int(major), int(minor), int(patch))


def _holds(operator: str, current: Version, wanted: Version) -> bool:
    if operator == ">=":
        return current >= wanted
    if operator == ">":
        return current > wanted
    if operator == "<=":
        return current <= wanted
    if operator == "<":
        return current < wanted
    return current == wanted


def satisfies(requirement: str, version: Version | None = None) -> bool:
    """
    Whether ``version`` (default: the running MCMS) meets ``requirement``.

    An invalid requirement is never met.
    """
    try:
        clauses = parse_requirement(requirement)
    except ValueError:
        return False
    current = mcms_version() if version is None else version
    return all(_holds(operator, current, wanted) for operator, wanted in clauses)


def running_version() -> str:
    """The running MCMS version as text."""
    return ".".join(str(number) for number in mcms_version())


def check_requirement(requirement: str, name: str) -> None:
    """
    Refuse a plugin whose requirement the running MCMS does not meet.

    Raises
    ------
    PluginManifestError
        Naming the plugin, what it needs and the running version.
    """
    if not satisfies(requirement):
        raise PluginManifestError(
            f"{name} needs MCMS {normalise(requirement)}; this site runs MCMS "
            f"{running_version()}. Update MCMS, or install a version of the "
            "plugin made for this one."
        )


def normalise(requirement: str) -> str:
    """The requirement written plainly: ``>=0.3.0, <2.0.0``."""
    try:
        clauses = parse_requirement(requirement)
    except ValueError:
        return requirement.strip()
    return ", ".join(
        f"{operator}{'.'.join(str(number) for number in version)}"
        for operator, version in clauses
    )
