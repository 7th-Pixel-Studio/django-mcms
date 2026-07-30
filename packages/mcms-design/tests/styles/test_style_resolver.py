import pytest

from mcms_design.exceptions import DesignValidationError

from mcms_design.styles.resolver import StyleResolver
from mcms_design.styles.style import Style
from mcms_design.theme import Theme
from mcms_design.tokens.token import Token
from mcms_design.styles.values.token_reference import TokenReference

from mcms_design.styles.values.primitives.color import ColorValue
from mcms_core.exceptions import RegistryItemNotFoundError

def test_construct():
    resolver = StyleResolver()

    assert resolver is not None

def test_resolve_empty_style():
    resolver = StyleResolver()

    style = Style()

    theme = Theme(
        identifier="default",
        name="Default",
        description="",
        version="",
        author=""
    )

    resolved = resolver.resolve(
        style,
        theme,
    )

    assert resolved == style

def test_resolve_style_without_inheritance():
    resolver = StyleResolver()

    style = Style(
        properties={
            "background-color": TokenReference("background.color"),
        },
    )

    theme = Theme(
        identifier="default",
        name="Default",
        description="",
        version="",
        author=""
    )

    theme.tokens.register(token=Token("background.color", ColorValue("#ffffff")))

    resolved = resolver.resolve(
        style,
        theme,
    )

    assert resolved == style

def test_resolve_inherited_properties():
    resolver = StyleResolver()

    parent = Style(
        properties={
            "background-color": TokenReference("background.color"),
        },
    )

    child = Style(
        extends="parent",
    )

    theme = Theme(
        identifier="default",
        name="Default",
        description="",
        version="",
        author=""
    )

    theme.tokens.register(token=Token("background.color", ColorValue("#ffffff")))

    theme.styles.register(
        "parent",
        parent,
    )

    resolved = resolver.resolve(
        child,
        theme,
    )

    assert resolved.properties == parent.properties

def test_child_overrides_parent():
    resolver = StyleResolver()

    parent = Style(
        properties={
            "background-color": TokenReference("background.color"),
        },
    )

    child = Style(
        extends="parent",
        properties={
            "background-color": ColorValue("#000000"),
        },
    )

    theme = Theme(
        identifier="default",
        name="Default",
        description="",
        version="",
        author=""
    )

    theme.tokens.register(token=Token("background.color", ColorValue("#ffffff")))

    theme.styles.register(
        "parent",
        parent,
    )

    resolved = resolver.resolve(
        child,
        theme,
    )

    assert (
        resolved.properties["background-color"]
        == ColorValue("#000000")
    )

def test_merge_responsive_styles():
    resolver = StyleResolver()

    parent = Style(
        responsive={
            "md": Style(
                properties={
                    "background-color": TokenReference("background.color"),
                },
            ),
        },
    )

    child = Style(
        extends="parent",
        responsive={
            "md": Style(
                properties={
                    "border-color": ColorValue("#000000"),
                },
            ),
        },
    )

    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author=""
    )

    theme.tokens.register(token=Token("background.color", ColorValue("#ffffff")))

    theme.styles.register(
        "parent",
        parent,
    )

    resolved = resolver.resolve(
        child,
        theme,
    )

    md = resolved.responsive["md"]

    assert md.properties == {
        "background-color": TokenReference("background.color"),
        "border-color": ColorValue("#000000"),
    }

def test_merge_effects():
    resolver = StyleResolver()

    parent = Style(
        effects=(
            "shadow",
        ),
    )

    child = Style(
        extends="parent",
        effects=(
            "rounded",
        ),
    )

    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author=""
    )

    theme.styles.register(
        "parent",
        parent,
    )

    resolved = resolver.resolve(
        child,
        theme,
    )

    assert resolved.effects == (
        "shadow",
        "rounded",
    )


def test_missing_parent_raises():
    resolver = StyleResolver()

    style = Style(
        extends="missing",
    )

    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author=""
    )

    with pytest.raises(DesignValidationError):
        resolver.resolve(
            style,
            theme,
        )



def test_missing_parent_raises():
    resolver = StyleResolver()

    style = Style(
        extends="missing",
    )

    theme = Theme(
        identifier="default",
        name="Default Theme",
        description="",
        version="",
        author=""
    )

    with pytest.raises(DesignValidationError):
        resolver.resolve(
            style,
            theme,
        )