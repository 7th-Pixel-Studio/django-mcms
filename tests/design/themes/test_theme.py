from mcms.design.theme import Theme


def test_construct_theme():
    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author="",
    )

    assert theme.identifier == "default"
    assert theme.name == "Default Theme"

    assert theme.tokens is not None
    assert theme.styles is not None


def test_theme_metadata_defaults_to_empty():
    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author="",
    )

    assert theme.metadata == {}


def test_theme_has_empty_registries():
    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author="",
    )

    assert len(theme.tokens) == 0
    assert len(theme.styles) == 0
