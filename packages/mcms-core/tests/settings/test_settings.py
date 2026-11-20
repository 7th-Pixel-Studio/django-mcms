import pytest

from django.test import override_settings
from django.core.exceptions import ImproperlyConfigured

from mcms_core.settings import mcms_settings


def test_default_value_is_returned() -> None:
    assert mcms_settings.JSON_INDENT == 4


@override_settings(MCMS_JSON_INDENT=8)
def test_override_setting() -> None:
    assert mcms_settings.JSON_INDENT == 8


def test_unknown_setting_returns_none() -> None:
    with pytest.raises(AttributeError):
        _ = mcms_settings.UNKNOWN_SETTING


@override_settings(MCMS_ENABLE_CACHE="yes")
def test_invalid_setting_raises_exception() -> None:
    with pytest.raises(ImproperlyConfigured):
        _ = mcms_settings.ENABLE_CACHE
