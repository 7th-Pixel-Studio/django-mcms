import json

import pytest

from mcms_core.exceptions import SerializationError
from mcms_design.serialization.importer import JSONImporter
from mcms_design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms_design.serialization.serializers.angle import (
    AngleValueSerializer,
)
from mcms_design.serialization.serializers.color import (
    ColorValueSerializer,
)
from mcms_design.serialization.serializers.duration import (
    DurationValueSerializer,
)
from mcms_design.serialization.serializers.length import (
    LengthValueSerializer,
)
from mcms_design.styles.values.primitives.color import (
    ColorValue,
)
from mcms_design.styles.values.primitives.length import (
    LengthValue,
)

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


def create_importer() -> JSONImporter:
    return JSONImporter(
        create_registry(),
    )

def create_theme_dict() -> dict:
    return {
        "metadata": {
            "identifier": "default",
            "name": "Default Theme",
            "description": "Testing",
            "version": "1.0.0",
            "author": "MCMS",
        },
        "tokens": {
            "color" : {
                "text.color": {
                    "type": "color",
                    "value": "#000000",
                },
            },
            "typography" : {
                "spacing.md": {
                    "type": "length",
                    "value": "1rem",
                },
            }
        },
        "styles": {
            "root": {
                "properties": {
                    "color": "var(--text-color)",
                    "padding": "var(--spacing-md)",
                }
            }
        },
        "effects": {},
        "animations": {},
    }

def test_import_metadata():
    importer = create_importer()

    theme = importer.import_dict(
        create_theme_dict(),
    )

    assert theme.identifier == "default"
    assert theme.name == "Default Theme"
    assert theme.description == "Testing"
    assert theme.version == "1.0.0"
    assert theme.author == "MCMS"

def test_import_tokens():
    importer = create_importer()

    theme = importer.import_dict(
        create_theme_dict(),
    )

    text_color = theme.tokens.get(
        "color.text.color",
    )

    spacing = theme.tokens.get(
        "typography.spacing.md",
    )

    assert isinstance(
        text_color.value,
        ColorValue,
    )

    assert isinstance(
        spacing.value,
        LengthValue,
    )

def test_import_styles():
    importer = create_importer()

    theme = importer.import_dict(
        create_theme_dict(),
    )

    style = theme.styles.get(
        "root",
    )

    assert style.properties == {
        "color": "var(--text-color)",
        "padding": "var(--spacing-md)",
    }

def test_import_nested_states():
    importer = create_importer()

    data = create_theme_dict()

    data["styles"]["root"]["states"] = {
        "hover": {
            "properties": {
                "opacity": "0.5",
            }
        }
    }

    theme = importer.import_dict(
        data,
    )

    hover = (
        theme.styles.get("root")
        .states["hover"]
    )

    assert hover.properties == {
        "opacity": "0.5",
    }

def test_import_nested_responsive():
    importer = create_importer()

    data = create_theme_dict()

    data["styles"]["root"]["responsive"] = {
        "mobile": {
            "properties": {
                "padding": "0.5rem",
            }
        }
    }

    theme = importer.import_dict(
        data,
    )

    mobile = (
        theme.styles.get("root")
        .responsive["mobile"]
    )

    assert mobile.properties == {
        "padding": "0.5rem",
    }

def test_import_extends():
    importer = create_importer()

    data = create_theme_dict()

    data["styles"]["header"] = {
        "extends": "root",
    }

    theme = importer.import_dict(
        data,
    )

    assert (
        theme.styles.get("header").extends
        == "root"
    )

def test_import_file(
    tmp_path,
):
    path = (
        tmp_path
        / "theme.json"
    )

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            create_theme_dict(),
            file,
        )

    importer = create_importer()

    theme = importer.import_file(
        path,
    )

    assert theme.identifier == "default"

def test_import_invalid_token_type_raises():
    importer = create_importer()

    data = create_theme_dict()

    data["tokens"]["invalid"] = {
        "reject" : {
            "type": "banana",
            "value": "abc",
        }
    }

    with pytest.raises(SerializationError):
        importer.import_dict(
            data,
        )

def test_import_missing_metadata_raises():
    importer = create_importer()

    data = create_theme_dict()

    del data["metadata"]

    with pytest.raises(KeyError):
        importer.import_dict(
            data,
        )