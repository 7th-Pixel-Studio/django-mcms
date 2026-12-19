import pytest
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings

from mcms.core.settings import mcms_settings


def test_default_value_is_returned() -> None:
    assert mcms_settings.PAGE_TITLE == "{title} | {site}"


@override_settings(MCMS_PAGE_TITLE="{title} — {site}")
def test_override_setting() -> None:
    assert mcms_settings.PAGE_TITLE == "{title} — {site}"


def test_unknown_setting_returns_none() -> None:
    with pytest.raises(AttributeError):
        _ = mcms_settings.UNKNOWN_SETTING


@override_settings(MCMS_PAGE_TITLE=5)
def test_invalid_setting_raises_exception() -> None:
    with pytest.raises(ImproperlyConfigured):
        _ = mcms_settings.PAGE_TITLE
