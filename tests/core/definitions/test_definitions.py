from types import MappingProxyType

from mcms.core.definitions import SETTING_DEFINITIONS


def test_setting_definitions_are_mapping_proxy() -> None:
    """
    Setting definitions should be immutable.
    """
    assert isinstance(
        SETTING_DEFINITIONS,
        MappingProxyType,
    )


def test_every_setting_has_validator() -> None:
    """
    Every setting definition should define a validator.
    """
    for definition in SETTING_DEFINITIONS.values():
        assert callable(definition.validator)


def test_every_setting_has_description() -> None:
    for definition in SETTING_DEFINITIONS.values():
        assert definition.description
