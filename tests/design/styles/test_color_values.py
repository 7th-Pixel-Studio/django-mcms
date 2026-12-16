from dataclasses import FrozenInstanceError

import pytest

from mcms.design.exceptions import DesignValidationError
from mcms.design.styles.values.primitives.color import ColorValue


def test_valid_construction():
    color = ColorValue("#ffffff")

    assert color.value == "#ffffff"


def test_non_string():
    with pytest.raises(DesignValidationError):
        ColorValue(123)


def test_empty_value():

    with pytest.raises(DesignValidationError):
        ColorValue("")


def test_frozen():
    color = ColorValue("#2563EB")

    with pytest.raises(FrozenInstanceError):
        color.value = "#ffffff"
