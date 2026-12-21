"""
Tests for the built-in Datalist component.
"""

from mcms.components.components.form import DATA_LIST


def test_datalist_has_expected_identifier() -> None:
    """
    The Datalist component should expose its stable identifier.
    """
    assert DATA_LIST.metadata.identifier == "data_list"


def test_datalist_has_expected_label() -> None:
    """
    The Datalist component should expose its human-readable label.
    """
    assert DATA_LIST.metadata.label == "Data List"


def test_datalist_uses_datalist_html_tag() -> None:
    """
    The Datalist component should render as a datalist element.
    """
    assert DATA_LIST.html_tag == "datalist"


def test_datalist_has_no_content_field() -> None:
    """
    Datalist content is represented by child RenderNodes.
    """
    assert DATA_LIST.content_field is None


def test_datalist_defines_expected_fields() -> None:
    """
    The Datalist component should define its global fields.
    """
    expected_fields = {
        "id",
        "no_translate",
        "motion",
        "motion_trigger",
        "motion_duration",
        "motion_delay",
        "access",
        "access_groups",
        "access_field",
        "access_operator",
        "access_value",
        "plugin",
        "plugin_options",
    }

    assert set(DATA_LIST.fields) == expected_fields


def test_datalist_maps_expected_attributes() -> None:
    """
    The Datalist component should expose its global id attribute.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
    }

    assert DATA_LIST.attribute_fields == expected_attributes
