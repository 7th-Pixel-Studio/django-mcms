"""
Plugin settings declared in plugin.json (M13a): MCMS content fields, checked
like the rest of the manifest; values checked by their field; secrets refused.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields import ColorField
from mcms.plugins.exceptions import PluginManifestError
from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.setting_fields import (
    SETTING_TYPES,
    css_name,
    parse_settings,
    resolve_values,
)
from mcms.runtime import settings_css, settings_script_tags

SETTINGS: dict[str, Any] = {
    "message": {
        "type": "long_text",
        "label": "Message",
        "default": "We use cookies.",
        "max_length": 500,
    },
    "position": {
        "type": "choice",
        "default": "bottom",
        "choices": [
            {"value": "bottom", "label": "Bottom"},
            {"value": "top", "label": "Top"},
        ],
    },
    "background": {"type": "color", "default": "#111827"},
    "days": {"type": "integer", "default": 180, "minimum": 1, "maximum": 3650},
    "opacity": {"type": "float", "default": 1},
    "ends": {"type": "datetime", "default": "2027-01-01T00:00:00"},
    "link": {"type": "url", "default": "/privacy/"},
    "show_close": {"type": "boolean", "default": True},
    "note": {"type": "text"},
}


def test_settings_are_content_fields() -> None:
    settings = {setting.name: setting for setting in parse_settings(SETTINGS)}

    assert [setting.name for setting in settings.values()] == list(SETTINGS)
    assert isinstance(settings["background"].field, ColorField)
    assert settings["message"].label == "Message"
    assert settings["note"].label == "Note" and settings["note"].default is None
    assert settings["opacity"].default == 1.0
    assert settings["ends"].default == "2027-01-01T00:00:00"
    assert settings["position"].choices == (("bottom", "Bottom"), ("top", "Top"))
    assert {setting.name for setting in settings.values() if setting.css} == {
        "background",
        "days",
        "opacity",
    }
    assert set(SETTING_TYPES) >= {
        "text",
        "long_text",
        "boolean",
        "choice",
        "color",
        "url",
        "datetime",
    }


@pytest.mark.parametrize(
    ("settings", "message"),
    [
        ([], "must be an object"),
        ({"Bad Name": {"type": "text"}}, "lowercase"),
        ({"api_key": {"type": "text"}}, "looks like a secret"),
        ({"admin_password": {"type": "text"}}, "looks like a secret"),
        ({"x": {"type": "rich_text"}}, "'type' must be one of"),
        ({"x": {"type": "text", "minimum": 1}}, "does not take: minimum"),
        ({"x": {"type": "color", "default": "red"}}, "default is not valid"),
        (
            {"x": {"type": "integer", "default": 5, "maximum": 3}},
            "default is not valid",
        ),
        ({"x": {"type": "integer", "minimum": 5, "maximum": 3}}, "above 'maximum'"),
        ({"x": {"type": "choice", "choices": []}}, "list of choices"),
        (
            {"x": {"type": "choice", "choices": [{"value": "a"}, {"value": "a"}]}},
            "twice",
        ),
        (
            {"x": {"type": "choice", "choices": [{"value": "a"}], "default": "b"}},
            "default is not valid",
        ),
        ({"x": {"type": "text", "required": True}}, "needs a default"),
        (
            {"x": {"type": "url", "default": "javascript:alert(1)"}},
            "default is not valid",
        ),
        ({"x": {"type": "text", "label": 5}}, "must be text"),
    ],
)
def test_settings_that_are_refused(settings: Any, message: str) -> None:
    with pytest.raises(PluginManifestError, match=message):
        parse_settings(settings)


def test_values_are_checked_by_their_field() -> None:
    settings = {setting.name: setting for setting in parse_settings(SETTINGS)}

    assert settings["days"].clean("20") == 20
    assert settings["background"].clean("#ABCDEF") == "#ABCDEF"
    assert settings["ends"].clean("2027-05-01T10:30") == "2027-05-01T10:30:00"
    assert settings["note"].clean("") is None
    for name, bad in (
        ("days", "9999"),
        ("background", "blue"),
        ("link", "javascript:x"),
        ("opacity", "nan"),
    ):
        with pytest.raises(ValueError):
            settings[name].clean(bad)


def test_stored_values_fall_back_to_the_defaults() -> None:
    settings = parse_settings(SETTINGS)

    values = resolve_values(
        settings, {"days": 30, "background": "not a colour", "gone": "x", "message": ""}
    )

    assert values["days"] == 30
    assert values["background"] == "#111827"  # invalid: the default
    assert values["message"] == "We use cookies."  # empty: the default
    assert "gone" not in values
    assert values["note"] is None


def test_a_manifest_declares_settings(tmp_path: Path) -> None:
    from tests.plugins.conftest import write_plugin

    root = write_plugin(tmp_path / "plugin")
    manifest = json.loads((root / "plugin.json").read_text())
    manifest["settings"] = {"message": {"type": "text", "default": "Hi"}}
    (root / "plugin.json").write_text(json.dumps(manifest))

    plugin = PluginManifestLoader().load(root)

    assert [setting.name for setting in plugin.settings] == ["message"]

    manifest["settings"] = {"secret_word": {"type": "text"}}
    (root / "plugin.json").write_text(json.dumps(manifest))
    with pytest.raises(PluginManifestError, match="secret"):
        PluginManifestLoader().load(root)


@pytest.mark.parametrize("value", ["#fff", "#FFFA", "#2563eb", "#2563EB80"])
def test_colours(value: str) -> None:
    ColorField(name="c").validate(value)


@pytest.mark.parametrize("value", ["fff", "#ff", "#gggggg", "red", "#2563eb8"])
def test_not_colours(value: str) -> None:
    with pytest.raises(FieldValidationError):
        ColorField(name="c").validate(value)


def test_settings_on_the_page_cannot_break_out_of_their_element() -> None:
    tags = settings_script_tags(
        {"cookie_consent": {"message": "</script><script>alert(1)"}}
    )

    assert tags.count("</script>") == 2  # the JSON element and the helper script
    assert "\\u003C/script\\u003E" in tags
    assert 'id="mcms-plugin-settings"' in tags and "mcms/plugin_settings.js" in tags
    assert settings_script_tags({}) == ""


def test_colours_and_numbers_become_css_variables() -> None:
    from mcms.plugins.plugin import MCMSPlugin

    plugin = MCMSPlugin(
        identifier="cookie_consent",
        name="Cookie consent",
        version="1.0.0",
        author="A",
        description="D",
        settings=parse_settings(SETTINGS),
    )
    values = {"cookie_consent": resolve_values(plugin.settings, {"days": 7})}

    css = settings_css(values, [plugin])

    assert ":root {" in css
    assert "--plugin-cookie-consent-background: #111827;" in css
    assert "--plugin-cookie-consent-days: 7;" in css
    assert "--plugin-cookie-consent-opacity: 1.0;" in css
    assert "message" not in css and "show-close" not in css
    assert css_name("a_b", "c_d") == "--plugin-a-b-c-d"
