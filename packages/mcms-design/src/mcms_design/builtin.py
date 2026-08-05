from __future__ import annotations

from mcms_design.serialization.registry import (
    ValueSerializationRegistry,
)

from mcms_design.serialization.serializers.color import (
    ColorValueSerializer,
)
from mcms_design.serialization.serializers.duration import (
    DurationValueSerializer,
)
from mcms_design.serialization.serializers.angle import (
    AngleValueSerializer,
)
# from mcms_design.serialization.serializers.font_family import (
#     FontFamilySerializer,
# )
# from mcms_design.serialization.serializers.font_weight import (
#     FontWeightSerializer,
# )
from mcms_design.serialization.serializers.length import (
    LengthValueSerializer,
)
# from mcms_design.serialization.serializers.number import (
#     NumberSerializer,
# )
# from mcms_design.serialization.serializers.percentage import (
#     PercentageSerializer,
# )
# from mcms_design.serialization.serializers.shadow import (
#     ShadowSerializer,
# )
# from mcms_design.serialization.serializers.string import (
#     StringSerializer,
# )
# from mcms_design.serialization.serializers.url import (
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
        # FontFamilySerializer(),
        # FontWeightSerializer(),
        LengthValueSerializer(),
        # NumberSerializer(),
        # PercentageSerializer(),
        # ShadowSerializer(),
        # StringSerializer(),
        # URLSerializer(),
    )

    for serializer in serializers:
        registry.register(serializer)