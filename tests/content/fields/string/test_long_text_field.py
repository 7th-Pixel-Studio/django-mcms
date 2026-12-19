from mcms.content.fields.string.long_text import LongTextField


def test_metadata():
    field = LongTextField(name="content")

    assert field.identifier == "long_text"
    assert field.python_type is str

    assert field.metadata.type_name == "Long Text"
    assert field.metadata.widget == "textarea"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is False
    assert field.metadata.filterable is True


def test_inherits_string_behaviour():
    field = LongTextField(name="content")

    assert field.to_python(123) == "123"
    assert field.to_python("  Hello  ") == "Hello"
