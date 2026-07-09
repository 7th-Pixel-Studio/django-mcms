import pytest
from django.core.exceptions import ImproperlyConfigured

from mcms_core.validators import validate_bool, validate_int, validate_str


def test_validate_bool_accepts_true() -> None:
    assert validate_bool("TEST", True) is True


def test_validate_bool_accepts_false() -> None:
    assert validate_bool("TEST", False) is False


def test_validate_bool_rejects_invalid_type() -> None:
    with pytest.raises(ImproperlyConfigured):
        validate_bool("TEST", "yes")


def test_validate_int_returns_integer() -> None:
    assert validate_int("TEST", 5) == 5


def test_validate_int_checks_minimum() -> None:
    with pytest.raises(ImproperlyConfigured):
        validate_int("TEST", -1, minimum=0)


def test_validate_int_checks_maximum() -> None:
    with pytest.raises(ImproperlyConfigured):
        validate_int("TEST", 11, maximum=10)

