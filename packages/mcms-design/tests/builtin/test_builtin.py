from mcms_design.builtin import register_builtin_serializers
from mcms_design.serialization.registry import ValueSerializationRegistry

from mcms_design.serialization.serializers.color import ColorValueSerializer
from mcms_design.serialization.serializers.duration import DurationValueSerializer
from mcms_design.serialization.serializers.angle import AngleValueSerializer

# from mcms_design.serialization.serializers.font_family import FontFamilySerializer
# from mcms_design.serialization.serializers.font_weight import FontWeightSerializer
from mcms_design.serialization.serializers.length import LengthValueSerializer
# from mcms_design.serialization.serializers.number import NumberSerializer
# from mcms_design.serialization.serializers.percentage import PercentageSerializer
# from mcms_design.serialization.serializers.shadow import ShadowSerializer
# from mcms_design.serialization.serializers.string import StringSerializer
# from mcms_design.serialization.serializers.url import URLSerializer


def test_register_builtin_serializers():
    registry = ValueSerializationRegistry()

    register_builtin_serializers(registry)

    assert registry.get("color").__class__ is ColorValueSerializer
    assert registry.get("length").__class__ is LengthValueSerializer
    assert registry.get("angle").__class__ is AngleValueSerializer
    # assert registry.get("percentage").__class__ is PercentageSerializer
    assert registry.get("duration").__class__ is DurationValueSerializer
    # assert registry.get("font-family").__class__ is FontFamilySerializer
    # assert registry.get("font-weight").__class__ is FontWeightSerializer
    # assert registry.get("number").__class__ is NumberSerializer
    # assert registry.get("shadow").__class__ is ShadowSerializer
    # assert registry.get("string").__class__ is StringSerializer
    # assert registry.get("url").__class__ is URLSerializer
