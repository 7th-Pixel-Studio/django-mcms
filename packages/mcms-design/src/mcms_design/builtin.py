from mcms_design.apps import MCMSDesignConfig

from mcms_design.styles.builtin import register_style_properties


def register_builtin(
    design: MCMSDesignConfig,
) -> None:
    register_style_properties(
        design.style_properties,
    )