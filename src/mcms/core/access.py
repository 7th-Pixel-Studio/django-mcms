"""
Who is looking, and what they may see (M10, ADR-018).

**The viewer** (:class:`Viewer`) describes the person a page is rendered
for. It is built once per request by :func:`build_viewer` from what Django
knows (signed in or not, staff or not, groups) plus, optionally, what a
project adds: the setting ``MCMS_VIEWER_CONTEXT`` names a function
``f(request) -> dict`` whose keys become more viewer fields (a membership
tier, say). Pages read the viewer in expressions (``--viewer.signed_in--``,
``--viewer.tier--``).

**Access rules** (:class:`AccessRule`) say who sees a page, an element or a
data source: everyone, guests only, signed-in visitors, staff, members of
some groups, or a condition on a viewer field (``tier`` is ``gold``,
``level`` is at least ``2``). They are checked on the server; what a viewer
may not see is never rendered.

Nothing here knows about payments or sign-up: a project (or a membership
package) fills in the viewer, MCMS applies the rules.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Final

logger = logging.getLogger("mcms.access")

#: Names of the fields every viewer has.
BUILT_IN_FIELDS: Final[frozenset[str]] = frozenset(
    {"signed_in", "staff", "groups", "name"}
)

#: What a field added by ``MCMS_VIEWER_CONTEXT`` may be called.
FIELD_NAME: Final[re.Pattern[str]] = re.compile(r"[a-z][a-z0-9_]{0,39}")

#: Value types a viewer field may have.
ViewerValue = str | int | float | bool | None | tuple[str, ...]


class Audience(StrEnum):
    """Who an access rule lets in."""

    EVERYONE = "everyone"
    GUESTS = "guests"
    SIGNED_IN = "signed_in"
    STAFF = "staff"
    GROUPS = "groups"
    CONDITION = "condition"


#: Labels of the audiences, in the order the editor and admin offer them.
AUDIENCE_LABELS: Final[dict[str, str]] = {
    Audience.EVERYONE: "Everyone",
    Audience.GUESTS: "Guests only (not signed in)",
    Audience.SIGNED_IN: "Signed-in visitors",
    Audience.STAFF: "Staff",
    Audience.GROUPS: "Members of groups",
    Audience.CONDITION: "Visitors matching a condition",
}


class Operator(StrEnum):
    """How a condition compares a viewer field with its value."""

    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    IN = "in"
    AT_LEAST = "at_least"
    AT_MOST = "at_most"


#: Labels of the operators.
OPERATOR_LABELS: Final[dict[str, str]] = {
    Operator.EQUALS: "is",
    Operator.NOT_EQUALS: "is not",
    Operator.IN: "is one of",
    Operator.AT_LEAST: "is at least",
    Operator.AT_MOST: "is at most",
}


class AccessRuleError(ValueError):
    """An access rule's data is not valid."""


@dataclass(frozen=True, slots=True)
class Viewer:
    """
    The person a page is rendered for.

    Attributes
    ----------
    signed_in:
        Whether they are signed in.
    staff:
        Whether they are staff (``is_staff``).
    groups:
        Names of their Django groups.
    name:
        Their first name, or username; empty for guests.
    extra:
        Fields added by ``MCMS_VIEWER_CONTEXT``.
    sees_everything:
        Rules do not apply (the editor's canvas, which shows every element).
        Never set for visitors.
    """

    signed_in: bool = False
    staff: bool = False
    groups: frozenset[str] = frozenset()
    name: str = ""
    extra: Mapping[str, ViewerValue] = field(default_factory=dict)
    sees_everything: bool = False

    def value(self, name: str) -> ViewerValue:
        """Return field ``name`` (built in or added); ``None`` if it has none."""
        if name == "signed_in":
            return self.signed_in
        if name == "staff":
            return self.staff
        if name == "groups":
            return tuple(sorted(self.groups))
        if name == "name":
            return self.name
        return self.extra.get(name)

    def as_data(self) -> dict[str, object]:
        """The fields expressions may read (``--viewer.<field>--``)."""
        data: dict[str, object] = dict(self.extra)
        data.update(
            signed_in=self.signed_in,
            staff=self.staff,
            groups=sorted(self.groups),
            name=self.name,
        )
        return data


#: A visitor who is not signed in.
GUEST: Final[Viewer] = Viewer()

#: The editor's canvas: every element is shown, whatever its rule.
EVERYTHING: Final[Viewer] = Viewer(signed_in=True, staff=True, sees_everything=True)


def _clean_groups(groups: object) -> tuple[str, ...]:
    if isinstance(groups, str):
        groups = groups.split(",")
    if not isinstance(groups, Iterable):
        raise AccessRuleError("'groups' is a list of group names.")
    names = tuple(
        dict.fromkeys(str(name).strip() for name in groups if str(name).strip())
    )
    return names


@dataclass(frozen=True, slots=True)
class AccessRule:
    """
    Who may see something.

    ``groups`` is used with :attr:`Audience.GROUPS` (any one of them is
    enough); ``field``, ``operator`` and ``value`` with
    :attr:`Audience.CONDITION`. For ``in``, ``value`` is a list (or text
    separated by commas); for ``at_least`` and ``at_most``, a number.
    """

    audience: Audience = Audience.EVERYONE
    groups: tuple[str, ...] = ()
    field: str = ""
    operator: Operator = Operator.EQUALS
    value: object = None

    def __post_init__(self) -> None:
        if self.audience is Audience.GROUPS and not self.groups:
            raise AccessRuleError("Name at least one group.")
        if self.audience is Audience.CONDITION:
            if not FIELD_NAME.fullmatch(self.field):
                raise AccessRuleError(
                    "A condition needs a viewer field: lowercase letters, digits "
                    "and '_' (e.g. tier)."
                )
            if self.operator in (Operator.AT_LEAST, Operator.AT_MOST):
                if _number(self.value) is None:
                    raise AccessRuleError(
                        f"'{OPERATOR_LABELS[self.operator]}' needs a number."
                    )

    @property
    def is_open(self) -> bool:
        """Whether everyone may see it (no rule)."""
        return self.audience is Audience.EVERYONE

    def allows(self, viewer: Viewer) -> bool:
        """Whether ``viewer`` may see it."""
        if viewer.sees_everything or self.audience is Audience.EVERYONE:
            return True
        if self.audience is Audience.GUESTS:
            return not viewer.signed_in
        if self.audience is Audience.SIGNED_IN:
            return viewer.signed_in
        if self.audience is Audience.STAFF:
            return viewer.staff
        if self.audience is Audience.GROUPS:
            return bool(viewer.groups & set(self.groups))
        return self._condition(viewer.value(self.field))

    def _condition(self, actual: ViewerValue) -> bool:
        if actual is None:
            return False
        if self.operator in (Operator.AT_LEAST, Operator.AT_MOST):
            have, want = _number(actual), _number(self.value)
            if have is None or want is None:
                return False
            return have >= want if self.operator is Operator.AT_LEAST else have <= want
        wanted = _texts(self.value)
        if isinstance(actual, tuple):
            matched = bool(set(actual) & set(wanted))
        else:
            matched = _text(actual) in wanted
        if self.operator is Operator.NOT_EQUALS:
            return not matched
        return matched

    def to_dict(self) -> dict[str, object]:
        """The stored form (only what the audience uses)."""
        data: dict[str, object] = {"audience": self.audience.value}
        if self.audience is Audience.GROUPS:
            data["groups"] = list(self.groups)
        if self.audience is Audience.CONDITION:
            data.update(
                field=self.field, operator=self.operator.value, value=self.value
            )
        return data

    @classmethod
    def from_dict(cls, data: object) -> AccessRule:
        """
        Read a rule from its stored form; empty or missing means everyone.

        Raises
        ------
        AccessRuleError
            If the data is not a valid rule.
        """
        if not data:
            return OPEN
        if not isinstance(data, Mapping):
            raise AccessRuleError("An access rule is an object.")
        try:
            audience = Audience(str(data.get("audience") or Audience.EVERYONE))
            operator = Operator(str(data.get("operator") or Operator.EQUALS))
        except ValueError as error:
            raise AccessRuleError(str(error)) from error
        if audience is Audience.EVERYONE:
            return OPEN
        return cls(
            audience=audience,
            groups=_clean_groups(data.get("groups") or ()),
            field=str(data.get("field") or "").strip(),
            operator=operator,
            value=data.get("value"),
        )

    @classmethod
    def from_values(
        cls, values: Mapping[str, Any], prefix: str = "access"
    ) -> AccessRule:
        """
        Read a rule from flat fields: ``access``, ``access_groups``,
        ``access_field``, ``access_operator``, ``access_value`` (an element's
        values, or a form's).
        """
        return cls.from_dict(
            {
                "audience": values.get(prefix) or "",
                "groups": values.get(f"{prefix}_groups") or "",
                "field": values.get(f"{prefix}_field") or "",
                "operator": values.get(f"{prefix}_operator") or "",
                "value": values.get(f"{prefix}_value"),
            }
        )


#: The rule of everything without one.
OPEN: Final[AccessRule] = AccessRule()


def _number(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def _text(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _texts(value: object) -> tuple[str, ...]:
    if isinstance(value, str):
        parts: Iterable[object] = value.split(",")
    elif isinstance(value, Iterable):
        parts = value
    else:
        parts = (value,)
    return tuple(_text(part) for part in parts if _text(part))


# --- Noting that a render depended on the viewer ----------------------------------

#: Set by the renderer for one render: becomes ``[True]`` when what it
#: produced depended on who was looking (a rule, the viewer's fields, a
#: data source that depends on the viewer). The page is then sent with
#: ``Cache-Control: private``.
_viewer_used: ContextVar[list[bool] | None] = ContextVar(
    "mcms_viewer_used", default=None
)


def note_viewer_used() -> None:
    """Record that the render in progress depends on the viewer."""
    holder = _viewer_used.get()
    if holder is not None and not holder:
        holder.append(True)


@contextmanager
def tracking_viewer_use() -> Iterator[list[bool]]:
    """Within the block, note uses of the viewer; the list is ``[True]`` if any."""
    holder: list[bool] = []
    token = _viewer_used.set(holder)
    try:
        yield holder
    finally:
        _viewer_used.reset(token)


class ViewerData(dict[str, object]):
    """The viewer's fields as expressions see them; reading one is noted."""

    def __getitem__(self, key: str) -> object:
        note_viewer_used()
        return super().__getitem__(key)

    def get(self, key: str, default: object = None) -> object:
        """Return field ``key``, or ``default``."""
        note_viewer_used()
        return super().get(key, default)

    def __contains__(self, key: object) -> bool:
        note_viewer_used()
        return super().__contains__(key)


# --- Building the viewer ----------------------------------------------------------


def _clean_extra(data: object) -> dict[str, ViewerValue]:
    """Keep the fields a viewer function may add; drop (and log) the rest."""
    if not isinstance(data, Mapping):
        logger.warning("MCMS_VIEWER_CONTEXT returned %r, not a dict.", type(data))
        return {}
    extra: dict[str, ViewerValue] = {}
    for key, value in data.items():
        if not isinstance(key, str) or not FIELD_NAME.fullmatch(key):
            logger.warning("Viewer field %r ignored: not a field name.", key)
        elif key in BUILT_IN_FIELDS:
            logger.warning("Viewer field %r ignored: it is built in.", key)
        elif value is None or isinstance(value, (str, int, float, bool)):
            extra[key] = value
        elif isinstance(value, (list, tuple, set, frozenset)):
            extra[key] = tuple(sorted(str(item) for item in value))
        else:
            logger.warning(
                "Viewer field %r ignored: %r is not text or a number.", key, type(value)
            )
    return extra


def build_viewer(request: Any, extend: Callable[[Any], object] | None = None) -> Viewer:
    """
    Return the viewer of ``request``.

    ``extend`` is the project's viewer function (``MCMS_VIEWER_CONTEXT``),
    called with the request; its dict adds fields. If it fails, the viewer
    has only the built-in fields and the error is logged: rules that need the
    added fields then refuse, so a failure never shows more.
    """
    user = getattr(request, "user", None)
    if user is None or not getattr(user, "is_authenticated", False):
        viewer = GUEST
    else:
        groups = getattr(user, "groups", None)
        names = (
            frozenset(groups.values_list("name", flat=True))
            if groups is not None and hasattr(groups, "values_list")
            else frozenset()
        )
        viewer = Viewer(
            signed_in=True,
            staff=bool(getattr(user, "is_staff", False)),
            groups=names,
            name=str(getattr(user, "first_name", "") or user.get_username()),
        )
    if extend is None:
        return viewer
    try:
        extra = _clean_extra(extend(request))
    except Exception:  # noqa: BLE001 - the project's code; never break the page
        logger.exception("MCMS_VIEWER_CONTEXT failed; the viewer has no added fields.")
        return viewer
    return Viewer(
        signed_in=viewer.signed_in,
        staff=viewer.staff,
        groups=viewer.groups,
        name=viewer.name,
        extra=extra,
    )


def viewer_extension() -> Callable[[Any], object] | None:
    """Return the function ``MCMS_VIEWER_CONTEXT`` names, or ``None``."""
    from django.utils.module_loading import import_string

    from mcms.core.settings import mcms_settings

    path = str(mcms_settings.VIEWER_CONTEXT or "")
    if not path:
        return None
    function: Callable[[Any], object] = import_string(path)
    return function


def viewer_for(request: Any) -> Viewer:
    """Return the viewer of ``request``, once per request (it is cached on it)."""
    cached = getattr(request, "_mcms_viewer", None)
    if isinstance(cached, Viewer):
        return cached
    viewer = build_viewer(request, viewer_extension())
    try:
        request._mcms_viewer = viewer
    except AttributeError:  # pragma: no cover - requests accept attributes
        pass
    return viewer


# --- Pages ------------------------------------------------------------------------


class LockedAction(StrEnum):
    """What a visitor who may not see a page gets."""

    #: Guests are sent to sign in (``LOGIN_URL``, then back); signed-in
    #: visitors who still may not see it get a "no access" page (403).
    SIGN_IN = "sign_in"
    #: Sent to another page of the site (``locked_page``), such as /join/.
    PAGE = "page"
    #: "Page not found" (404): the page's existence is not given away.
    NOT_FOUND = "not_found"


#: Labels of the locked actions.
LOCKED_LABELS: Final[dict[str, str]] = {
    LockedAction.SIGN_IN: "Ask guests to sign in (others: 'no access')",
    LockedAction.PAGE: "Send them to another page",
    LockedAction.NOT_FOUND: "Answer 'page not found'",
}

#: A rule only staff pass: used for a page whose stored rule cannot be read,
#: so a broken rule never shows a page to more people.
STAFF_ONLY: Final[AccessRule] = AccessRule(audience=Audience.STAFF)


@dataclass(frozen=True, slots=True)
class PageAccess:
    """Who may see a page, and what the others get."""

    rule: AccessRule = OPEN
    locked: LockedAction = LockedAction.SIGN_IN
    #: The path ``LockedAction.PAGE`` sends to (on the same site).
    locked_page: str = ""

    def __post_init__(self) -> None:
        if self.locked is LockedAction.PAGE and not _is_site_path(self.locked_page):
            raise AccessRuleError(
                "Name the page to send them to by its path on this site, e.g. /join/."
            )

    @property
    def is_open(self) -> bool:
        """Whether everyone may see the page."""
        return self.rule.is_open

    def to_dict(self) -> dict[str, object]:
        """The stored form (``{}`` for an open page)."""
        if self.is_open:
            return {}
        data = self.rule.to_dict()
        data["locked"] = self.locked.value
        if self.locked is LockedAction.PAGE:
            data["locked_page"] = self.locked_page
        return data

    @classmethod
    def from_dict(cls, data: object) -> PageAccess:
        """
        Read a page's stored access.

        Raises
        ------
        AccessRuleError
            If it is not valid.
        """
        rule = AccessRule.from_dict(data)
        if rule.is_open or not isinstance(data, Mapping):
            return OPEN_PAGE
        try:
            locked = LockedAction(str(data.get("locked") or LockedAction.SIGN_IN))
        except ValueError as error:
            raise AccessRuleError(str(error)) from error
        return cls(
            rule=rule, locked=locked, locked_page=str(data.get("locked_page") or "")
        )

    @classmethod
    def read(cls, data: object) -> PageAccess:
        """Like :meth:`from_dict`, but a rule that cannot be read lets only staff in."""
        try:
            return cls.from_dict(data)
        except AccessRuleError:
            logger.warning(
                "A page's access rule %r is not valid: only staff see it.", data
            )
            return cls(rule=STAFF_ONLY, locked=LockedAction.NOT_FOUND)


def _is_site_path(path: str) -> bool:
    """Whether ``path`` is a path on this site (not ``//other.site``)."""
    return (
        path.startswith("/")
        and not path.startswith("//")
        and "\\" not in path
        and not any(character.isspace() for character in path)
    )


#: A page everyone may see.
OPEN_PAGE: Final[PageAccess] = PageAccess()
