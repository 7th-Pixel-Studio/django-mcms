"""
Tests for the built-in Audio component.
"""

import pytest

from mcms.components.components.media import AUDIO
from mcms.content.exceptions import FieldValidationError


def test_audio_has_expected_identifier() -> None:
    """
    The Audio component should expose its stable identifier.
    """
    assert AUDIO.metadata.identifier == "audio"


def test_audio_has_expected_label() -> None:
    """
    The Audio component should expose its human-readable label.
    """
    assert AUDIO.metadata.label == "Audio"


def test_audio_uses_audio_html_tag() -> None:
    """
    The Audio component should render as an audio element.
    """
    assert AUDIO.html_tag == "audio"


def test_audio_defines_src_field() -> None:
    """
    The Audio component should define a required src field.
    """
    field = AUDIO.fields["src"]

    assert field.name == "src"
    assert field.required is True


def test_audio_maps_src_to_src_attribute() -> None:
    """
    The src field should populate the HTML src attribute.
    """
    assert AUDIO.attribute_fields["src"] == "src"


def test_audio_defines_controls_field() -> None:
    """
    The Audio component should define a controls field.
    """
    field = AUDIO.fields["controls"]

    assert field.name == "controls"
    assert field.default is True


def test_audio_defines_autoplay_field() -> None:
    """
    The Audio component should define an autoplay field.
    """
    field = AUDIO.fields["autoplay"]

    assert field.name == "autoplay"
    assert field.default is False


def test_audio_defines_loop_field() -> None:
    """
    The Audio component should define a loop field.
    """
    field = AUDIO.fields["loop"]

    assert field.name == "loop"
    assert field.default is False


def test_audio_defines_muted_field() -> None:
    """
    The Audio component should define a muted field.
    """
    field = AUDIO.fields["muted"]

    assert field.name == "muted"
    assert field.default is False


def test_audio_has_no_content_field() -> None:
    """
    The Audio component should not define a content field.
    """
    assert AUDIO.content_field is None


def test_audio_src_accepts_strings() -> None:
    """
    The src field should accept string values.
    """
    AUDIO.fields["src"].validate("/media/audio.mp3")


def test_audio_src_rejects_non_strings() -> None:
    """
    The src field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        AUDIO.fields["src"].validate(123)


def test_audio_src_rejects_missing_value() -> None:
    """
    The required src field should reject None.
    """
    with pytest.raises(FieldValidationError):
        AUDIO.fields["src"].validate(None)


def test_audio_boolean_fields_accept_boolean_values() -> None:
    """
    Audio boolean fields should accept boolean values.
    """
    for name in (
        "controls",
        "autoplay",
        "loop",
        "muted",
    ):
        AUDIO.fields[name].validate(True)
        AUDIO.fields[name].validate(False)


def test_audio_boolean_fields_reject_non_boolean_values() -> None:
    """
    Audio boolean fields should reject non-boolean values.
    """
    for name in (
        "controls",
        "autoplay",
        "loop",
        "muted",
    ):
        with pytest.raises(FieldValidationError):
            AUDIO.fields[name].validate("true")
