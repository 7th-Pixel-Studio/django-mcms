import json

from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms.design.serialization.serializers.angle import (
    AngleValueSerializer,
)
from mcms.design.serialization.serializers.color import (
    ColorValueSerializer,
)
from mcms.design.serialization.serializers.duration import (
    DurationValueSerializer,
)
from mcms.design.serialization.serializers.length import (
    LengthValueSerializer,
)
from mcms.design.styles.breakpoint import Breakpoint
from mcms.design.styles.breakpoints.registry import BreakpointRegistry
from mcms.design.styles.registry import StyleRegistry
from mcms.design.styles.style import Style
from mcms.design.styles.values.primitives.color import (
    ColorValue,
)
from mcms.design.styles.values.primitives.length import (
    LengthValue,
)
from mcms.design.theme import Theme
from mcms.design.tokens.registry import TokenRegistry
from mcms.design.tokens.token import Token


def create_registry() -> ValueSerializationRegistry:
    registry = ValueSerializationRegistry()

    registry.register(
        LengthValueSerializer(),
    )

    registry.register(
        ColorValueSerializer(),
    )

    registry.register(
        AngleValueSerializer(),
    )

    registry.register(
        DurationValueSerializer(),
    )

    return registry


def create_exporter() -> JSONExporter:
    return JSONExporter(
        create_registry(),
    )


def create_theme() -> Theme:
    tokens = TokenRegistry()

    tokens.register_token(
        Token(
            identifier="color.text.color",
            value=ColorValue("#000000"),
        ),
    )

    tokens.register_token(
        Token(
            identifier="typography.spacing.md",
            value=LengthValue("1", "rem"),
        ),
    )

    styles = StyleRegistry()

    styles.register(
        "root",
        Style(
            properties={
                "color": "var(--color-text-color)",
                "padding": "var(--typography-spacing-md)",
            },
        ),
    )

    breakpoint_registry = BreakpointRegistry()
    breakpoint_registry.register_breakpoint(
        Breakpoint(identifier="tiny", query="(min-width: 40px)")
    )

    return Theme(
        identifier="default",
        name="Default Theme",
        description="Testing",
        version="1.0.0",
        author="MCMS",
        tokens=tokens,
        styles=styles,
        breakpoints=breakpoint_registry,
    )


def test_export_metadata():
    exporter = create_exporter()

    data = exporter.export_dict(
        create_theme(),
    )

    metadata = data["metadata"]

    assert metadata == {
        "identifier": "default",
        "name": "Default Theme",
        "description": "Testing",
        "version": "1.0.0",
        "author": "MCMS",
        "responsive": {"breakpoints": {"tiny": "(min-width: 40px)"}},
    }


def test_export_tokens():
    exporter = create_exporter()

    data = exporter.export_dict(
        create_theme(),
    )

    assert data["tokens"] == {
        "color": {
            "text.color": {
                "type": "color",
                "value": "#000000",
            },
        },
        "typography": {
            "spacing.md": {
                "type": "length",
                "value": "1rem",
            },
        },
    }


def test_export_styles():
    exporter = create_exporter()

    data = exporter.export_dict(
        create_theme(),
    )

    assert data["styles"] == {
        "root": {
            "properties": {
                "color": "var(--color-text-color)",
                "padding": "var(--typography-spacing-md)",
            },
        },
    }


def test_a_style_without_properties_is_kept() -> None:
    """C75: a style just added in the theme editor ("Add Style") was dropped."""
    theme = create_theme()
    theme.styles.register("promo", Style())

    data = create_exporter().export_dict(theme)

    assert data["styles"]["promo"] == {}


def test_export_nested_states():
    theme = create_theme()

    theme.styles.register(
        "button",
        Style(
            states={
                "hover": Style(
                    properties={
                        "opacity": "0.5",
                    },
                ),
            },
        ),
    )

    exporter = create_exporter()

    data = exporter.export_dict(
        theme,
    )

    assert data["styles"]["button"]["states"] == {
        "hover": {
            "properties": {
                "opacity": "0.5",
            },
        },
    }


def test_export_nested_responsive():
    theme = create_theme()

    theme.styles.register(
        "button",
        Style(
            responsive={
                "mobile": Style(
                    properties={
                        "padding": "0.5rem",
                    },
                ),
            },
        ),
    )

    exporter = create_exporter()

    data = exporter.export_dict(
        theme,
    )

    assert data["styles"]["button"]["responsive"] == {
        "mobile": {
            "properties": {
                "padding": "0.5rem",
            },
        },
    }


def test_export_extends():
    theme = create_theme()

    theme.styles.register(
        "header",
        Style(
            extends="root",
        ),
    )

    exporter = create_exporter()

    data = exporter.export_dict(
        theme,
    )

    assert data["styles"]["header"]["extends"] == "root"


def test_export_file(
    tmp_path,
):
    exporter = create_exporter()

    path = tmp_path / "theme.json"

    exporter.export_file(
        create_theme(),
        path,
    )

    with path.open(
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    assert data["metadata"]["identifier"] == "default"

    assert data["metadata"]["name"] == "Default Theme"


def test_export_import_round_trip():
    exporter = create_exporter()

    importer = JSONImporter(
        create_registry(),
    )

    theme = create_theme()

    exported = exporter.export_dict(
        theme,
    )

    imported = importer.import_dict(
        exported,
        check=False,
    )

    assert imported == theme
