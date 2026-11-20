import pytest

from mcms_design.exceptions import DesignValidationError
from mcms_design.styles.values.primitives.string import StringValue


def test_construct():
    value = StringValue("hello")

    assert value.value == "hello"


def test_construct_accepts_empty_string():
    value = StringValue("")

    assert value.value == ""


def test_construct_rejects_non_string():
    with pytest.raises(DesignValidationError):
        StringValue(123)
