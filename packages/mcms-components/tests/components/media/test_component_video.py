"""
Tests for the built-in Video component.
"""

import pytest

from mcms_components.components.media import VIDEO
from mcms_content.exceptions import FieldValidationError


def test_video_has_expected_identifier() -> None:
    """
    The Video component should expose its stable identifier.
    """
    assert VIDEO.metadata.identifier == "video"


def test_video_has_expected_label() -> None:
    """
    The Video component should expose its human-readable label.
    """
    assert VIDEO.metadata.label == "Video"


def test_video_uses_video_html_tag() -> None:
    """
    The Video component should render as a video element.
    """
    assert VIDEO.html_tag == "video"


def test_video_defines_src_field() -> None:
    """
    The Video component should define a required src field.
    """
    assert "src" in VIDEO.fields

    field = VIDEO.fields["src"]

    assert field.name == "src"
    assert field.required is True


def test_video_maps_src_to_src_attribute() -> None:
    """
    The src field should populate the HTML src attribute.
    """
    assert VIDEO.attribute_fields["src"] == "src"


def test_video_defines_controls_field() -> None:
    """
    The Video component should define a controls field.
    """
    field = VIDEO.fields["controls"]

    assert field.name == "controls"
    assert field.default is True


def test_video_defines_autoplay_field() -> None:
    """
    The Video component should define an autoplay field.
    """
    field = VIDEO.fields["autoplay"]

    assert field.name == "autoplay"
    assert field.default is False


def test_video_defines_loop_field() -> None:
    """
    The Video component should define a loop field.
    """
    field = VIDEO.fields["loop"]

    assert field.name == "loop"
    assert field.default is False


def test_video_defines_muted_field() -> None:
    """
    The Video component should define a muted field.
    """
    field = VIDEO.fields["muted"]

    assert field.name == "muted"
    assert field.default is False


def test_video_defines_poster_field() -> None:
    """
    The Video component should define an optional poster field.
    """
    field = VIDEO.fields["poster"]

    assert field.name == "poster"
    assert field.required is False


def test_video_has_no_content_field() -> None:
    """
    The Video component should not define a content field.
    """
    assert VIDEO.content_field is None


def test_video_src_accepts_strings() -> None:
    """
    The src field should accept string values.
    """
    VIDEO.fields["src"].validate("/media/video.mp4")


def test_video_src_rejects_non_strings() -> None:
    """
    The src field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        VIDEO.fields["src"].validate(123)


def test_video_src_rejects_missing_value() -> None:
    """
    The required src field should reject None.
    """
    with pytest.raises(FieldValidationError):
        VIDEO.fields["src"].validate(None)


def test_video_boolean_fields_accept_boolean_values() -> None:
    """
    Video boolean fields should accept boolean values.
    """
    for name in (
        "controls",
        "autoplay",
        "loop",
        "muted",
    ):
        VIDEO.fields[name].validate(True)
        VIDEO.fields[name].validate(False)


def test_video_boolean_fields_reject_non_boolean_values() -> None:
    """
    Video boolean fields should reject non-boolean values.
    """
    for name in (
        "controls",
        "autoplay",
        "loop",
        "muted",
    ):
        with pytest.raises(FieldValidationError):
            VIDEO.fields[name].validate("true")
