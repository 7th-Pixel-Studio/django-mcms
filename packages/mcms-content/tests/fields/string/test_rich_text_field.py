from mcms_content.fields.string.richtext import RichTextField


# ============================================================================
# Metadata
# ============================================================================


def test_text_metadata():
    field = RichTextField(name="title")

    assert field.identifier == "rich_text"
    assert field.python_type is str

    assert field.metadata.identifier == "rich_text"
    assert field.metadata.type_name == "Rich Text"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is False
    assert field.metadata.filterable is True

    assert field.metadata.widget == "richtext"
