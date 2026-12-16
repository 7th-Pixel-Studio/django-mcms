from mcms.components.metadata import ComponentMetadata


def test_component_metadata_defaults():
    metadata = ComponentMetadata(
        identifier="button",
        label="Button",
    )

    assert metadata.identifier == "button"
    assert metadata.label == "Button"
    assert metadata.description == ""
    assert metadata.category == "general"
    assert metadata.icon is None
    assert metadata.tags == ()


def test_component_metadata_is_immutable():
    metadata = ComponentMetadata(
        identifier="button",
        label="Button",
    )

    try:
        metadata.identifier = "image"
    except AttributeError:
        pass
    else:
        raise AssertionError("ComponentMetadata must be immutable")
