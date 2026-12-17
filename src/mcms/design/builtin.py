"""Builtin (mcms.design)."""

from __future__ import annotations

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
from mcms.design.serialization.serializers.integer import (
    IntegerValueSerializer,
)

# from mcms.design.serialization.serializers.font_family import (
#     FontFamilySerializer,
# )
# from mcms.design.serialization.serializers.font_weight import (
#     FontWeightSerializer,
# )
from mcms.design.serialization.serializers.length import (
    LengthValueSerializer,
)
from mcms.design.serialization.serializers.number import (
    NumberValueSerializer,
)

# from mcms.design.serialization.serializers.percentage import (
#     PercentageSerializer,
# )
from mcms.design.serialization.serializers.shadow import (
    ShadowValueSerializer,
)
from mcms.design.serialization.serializers.string import (
    StringValueSerializer,
)

# from mcms.design.serialization.serializers.string import (
#     StringSerializer,
# )
# from mcms.design.serialization.serializers.url import (
#     URLSerializer,
# )


def register_builtin_serializers(
    registry: ValueSerializationRegistry,
) -> None:
    """
    Register all built-in value serializers.

    This function is intended to be called once during application
    startup from ``MCMSDesignConfig.ready()``.
    """

    serializers = (
        ColorValueSerializer(),
        DurationValueSerializer(),
        AngleValueSerializer(),
        StringValueSerializer(),
        LengthValueSerializer(),
        NumberValueSerializer(),
        IntegerValueSerializer(),
        ShadowValueSerializer(),
        # FontFamilySerializer(),
        # FontWeightSerializer(),
        # PercentageSerializer(),
        # StringSerializer(),
        # URLSerializer(),
    )

    for serializer in serializers:
        registry.register(serializer)
