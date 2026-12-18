"""
Every seed bundle can be loaded, not only checked (review item C49).

The checker accepted a bare ``0`` length but the importer refused it, so
``mcms_seed load blog`` failed although ``mcms_theme check`` passed. Each
theme of the built-in bundles and of the demo's bundles is now imported here
as ``mcms_seed`` imports it.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.core.exceptions import SerializationError
from mcms.design.checker import check_theme
from mcms.design.serialization.serializers.angle import AngleValueSerializer
from mcms.design.serialization.serializers.duration import DurationValueSerializer
from mcms.design.serialization.serializers.length import LengthValueSerializer
from mcms.render.serialization import RenderTreeSerializer
from mcms.seeds.bundle import BUILTIN_BUNDLES_DIR
from tests.design.conftest_helpers import design_manager

#: The demo's bundles (mcms-demo/seeds/).
DEMO_BUNDLES_DIR = Path(__file__).resolve().parents[2] / "mcms-demo" / "seeds"

THEMES = sorted(
    [*BUILTIN_BUNDLES_DIR.glob("*/theme.json"), *DEMO_BUNDLES_DIR.glob("*/theme.json")]
)


def test_there_are_seed_themes() -> None:
    assert len(THEMES) >= 10


@pytest.mark.parametrize("path", THEMES, ids=lambda path: path.parent.name)
def test_the_theme_checks_and_imports(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert check_theme(data) == []
    theme = design_manager().importer.import_file(path)
    assert str(theme.identifier)


@pytest.mark.parametrize("value", ["0", "0.0", "-0", " 0 "])
def test_a_bare_zero_is_a_length(value: str) -> None:
    length = LengthValueSerializer().deserialize({"type": "length", "value": value})

    assert str(length) == "0px"


def test_a_bare_zero_is_a_duration_and_an_angle() -> None:
    assert str(DurationValueSerializer().deserialize({"value": "0"})) == "0ms"
    assert str(AngleValueSerializer().deserialize({"value": "0"})) == "0deg"


def test_other_numbers_still_need_a_unit() -> None:
    with pytest.raises(SerializationError, match="valid unit"):
        LengthValueSerializer().deserialize({"type": "length", "value": "5"})


#: Every layout and page file of the demo's bundles.
DEMO_TREES = sorted(
    [
        *DEMO_BUNDLES_DIR.glob("*/layouts/*.json"),
        *DEMO_BUNDLES_DIR.glob("*/pages/*.json"),
    ]
)


@pytest.mark.parametrize(
    "path", DEMO_TREES, ids=lambda path: f"{path.parents[1].name}/{path.name}"
)
def test_every_node_of_the_demo_bundles_is_valid(path: Path) -> None:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    tree = RenderTreeSerializer().from_json(path.read_text(encoding="utf-8"))

    tree.validate()
    for node_id in tree.subtree_ids(tree.root_id):
        node = tree.get_node(node_id)
        registry.get(node.component_id).validate_values(node.values)
