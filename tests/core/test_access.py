"""
Viewer context and access rules (M10, ADR-018): who the viewer is, and what
each rule lets them see.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from mcms.core.access import (
    EVERYTHING,
    GUEST,
    OPEN,
    OPEN_PAGE,
    STAFF_ONLY,
    AccessRule,
    AccessRuleError,
    Audience,
    LockedAction,
    Operator,
    PageAccess,
    Viewer,
    ViewerData,
    build_viewer,
    tracking_viewer_use,
)

MEMBER = Viewer(signed_in=True, groups=frozenset({"Members"}), name="Ann")
GOLD = Viewer(signed_in=True, extra={"tier": "gold", "level": 3})
STAFF = Viewer(signed_in=True, staff=True)


@pytest.mark.parametrize(
    ("rule", "allowed"),
    [
        (OPEN, {"guest", "member", "gold", "staff"}),
        (AccessRule(Audience.GUESTS), {"guest"}),
        (AccessRule(Audience.SIGNED_IN), {"member", "gold", "staff"}),
        (AccessRule(Audience.STAFF), {"staff"}),
        (AccessRule(Audience.GROUPS, groups=("Members", "Board")), {"member"}),
        (AccessRule(Audience.CONDITION, field="tier", value="gold"), {"gold"}),
        (
            AccessRule(
                Audience.CONDITION,
                field="tier",
                operator=Operator.IN,
                value="silver, gold",
            ),
            {"gold"},
        ),
        (
            AccessRule(
                Audience.CONDITION,
                field="level",
                operator=Operator.AT_LEAST,
                value="2",
            ),
            {"gold"},
        ),
        (
            AccessRule(
                Audience.CONDITION,
                field="level",
                operator=Operator.AT_MOST,
                value=2,
            ),
            set(),
        ),
        (
            AccessRule(
                Audience.CONDITION,
                field="tier",
                operator=Operator.NOT_EQUALS,
                value="gold",
            ),
            set(),  # a missing field never passes
        ),
    ],
)
def test_who_each_rule_lets_in(rule: AccessRule, allowed: set[str]) -> None:
    viewers = {"guest": GUEST, "member": MEMBER, "gold": GOLD, "staff": STAFF}

    assert {name for name, viewer in viewers.items() if rule.allows(viewer)} == allowed
    assert rule.allows(EVERYTHING)


def test_rules_round_trip_and_open_is_empty() -> None:
    rule = AccessRule(Audience.GROUPS, groups=("Members",))

    assert AccessRule.from_dict(rule.to_dict()) == rule
    assert AccessRule.from_dict({}) is OPEN
    assert AccessRule.from_dict({"audience": "everyone", "groups": ["x"]}) is OPEN
    assert AccessRule.from_dict({"audience": "groups", "groups": "A, B,"}).groups == (
        "A",
        "B",
    )


@pytest.mark.parametrize(
    "data",
    [
        {"audience": "groups"},
        {"audience": "condition"},
        {"audience": "condition", "field": "Tier!"},
        {
            "audience": "condition",
            "field": "level",
            "operator": "at_least",
            "value": "x",
        },
        {"audience": "nobody"},
        {"audience": "condition", "field": "tier", "operator": "like"},
        ["groups"],
    ],
)
def test_bad_rules_are_refused(data: Any) -> None:
    with pytest.raises(AccessRuleError):
        AccessRule.from_dict(data)


def test_an_elements_flat_values_make_a_rule() -> None:
    rule = AccessRule.from_values(
        {
            "access": "condition",
            "access_field": "tier",
            "access_operator": "in",
            "access_value": "gold, platinum",
        }
    )

    assert rule.allows(GOLD)
    assert AccessRule.from_values({}) is OPEN


def _request(user: Any = None) -> Any:
    return SimpleNamespace(user=user)


def _user(**kwargs: Any) -> Any:
    groups = kwargs.pop("groups", [])
    user = SimpleNamespace(
        is_authenticated=True,
        is_staff=False,
        first_name="",
        groups=SimpleNamespace(values_list=lambda *a, **k: groups),
        get_username=lambda: "ann",
    )
    for key, value in kwargs.items():
        setattr(user, key, value)
    return user


def test_the_viewer_comes_from_the_user() -> None:
    assert build_viewer(_request()) == GUEST
    assert build_viewer(_request(SimpleNamespace(is_authenticated=False))) == GUEST

    viewer = build_viewer(_request(_user(is_staff=True, groups=["Members"])))

    assert viewer.signed_in and viewer.staff
    assert viewer.groups == frozenset({"Members"})
    assert viewer.name == "ann"


def test_a_project_adds_fields() -> None:
    viewer = build_viewer(
        _request(_user(first_name="Ann")),
        lambda request: {
            "tier": "gold",
            "level": 3,
            "badges": ["b", "a"],
            "staff": True,  # built in: ignored
            "Bad Name": 1,  # not a field name: ignored
            "thing": object(),  # not text or a number: ignored
        },
    )

    assert viewer.extra == {"tier": "gold", "level": 3, "badges": ("a", "b")}
    assert viewer.name == "Ann"
    assert not viewer.staff
    assert viewer.as_data()["tier"] == "gold"


def test_a_failing_project_function_adds_nothing() -> None:
    def broken(request: Any) -> dict[str, object]:
        raise RuntimeError("database down")

    viewer = build_viewer(_request(_user()), broken)

    assert viewer.signed_in and viewer.extra == {}


def test_reading_the_viewer_is_noted() -> None:
    data = ViewerData(GUEST.as_data())

    with tracking_viewer_use() as used:
        assert data["signed_in"] is False
    assert used == [True]

    with tracking_viewer_use() as used:
        pass
    assert used == []


def test_page_access() -> None:
    access = PageAccess(
        AccessRule(Audience.SIGNED_IN), LockedAction.PAGE, locked_page="/join/"
    )

    assert PageAccess.from_dict(access.to_dict()) == access
    assert OPEN_PAGE.to_dict() == {}
    assert PageAccess.from_dict({}) is OPEN_PAGE


@pytest.mark.parametrize("path", ["join", "//evil.example/", "/a b/", ""])
def test_the_page_to_send_to_is_a_path_on_the_site(path: str) -> None:
    with pytest.raises(AccessRuleError):
        PageAccess(AccessRule(Audience.SIGNED_IN), LockedAction.PAGE, locked_page=path)


def test_a_page_rule_that_cannot_be_read_lets_only_staff_in() -> None:
    access = PageAccess.read({"audience": "groups"})

    assert access.rule == STAFF_ONLY
    assert access.locked is LockedAction.NOT_FOUND
