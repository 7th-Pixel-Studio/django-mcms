from mcms_content.fields.text import TextField

def test_text_field_initialization():
    field = TextField(name="text")

    assert field.identifier == "text"
    assert field.python_type == str
    assert field.metadata.type_name == "Text"
    assert field.metadata.widget == "text"
    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True

def test_text_field_to_python():
    field = TextField(name="text")

    assert field.to_python(3) == "3"
    assert field.to_python("sample") == "sample"