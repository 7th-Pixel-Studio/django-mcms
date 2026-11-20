import pytest

from mcms_design.exceptions import DesignValidationError
from mcms_design.styles.values.primitives.number import NumberValue


def test_construct_with_integer():
    value = NumberValue(10)

    assert value.value == 10


def test_construct_with_float():
    value = NumberValue(10.5)

    assert value.value == 10.5


def test_construct_rejects_string():
    with pytest.raises(DesignValidationError):
        NumberValue("10")


def test_construct_rejects_boolean():
    with pytest.raises(DesignValidationError):
        NumberValue(True)


def test_construct_rejects_none():
    with pytest.raises(DesignValidationError):
        NumberValue(None)
