import copy

from mcms.design.css.compiler import CSSCompiler
from mcms.design.styles.breakpoint import Breakpoint
from mcms.design.styles.breakpoints.registry import BreakpointRegistry
from mcms.design.styles.registry import StyleRegistry
from mcms.design.styles.resolver import StyleResolver
from mcms.design.styles.style import Style
from mcms.design.styles.values.primitives.color import ColorValue
from mcms.design.styles.values.primitives.length import LengthValue
from mcms.design.theme import Theme
from mcms.design.tokens.registry import TokenRegistry
from mcms.design.tokens.token import Token


def create_theme() -> Theme:
    tokens = TokenRegistry()

    tokens.register_token(
        Token(
            identifier="color.text.primary",
            value=ColorValue("#111111"),
        )
    )

    tokens.register_token(
        Token(
            identifier="color.background.primary",
            value=ColorValue("#ffffff"),
        )
    )

    tokens.register_token(
        Token(
            identifier="typography.spacing.md",
            value=LengthValue("1", "rem"),
        )
    )

    tokens.register_token(
        Token(
            identifier="typography.spacing.sm",
            value=LengthValue("0.5", "rem"),
        )
    )

    breakpoints = BreakpointRegistry()

    breakpoints.register_breakpoint(
        Breakpoint(
            identifier="md",
            query="(max-width: 48rem)",
        )
    )

    breakpoints.register_breakpoint(
        Breakpoint(
            identifier="lg",
            query="(max-width: 64rem)",
        )
    )

    styles = StyleRegistry()

    styles.register(
        "button",
        Style(
            properties={
                "color": "var(--color-text-primary)",
                "background-color": "var(--color-background-primary)",
                "padding": "var(--typography-spacing-md)",
            }
        ),
    )

    return Theme(
        identifier="default",
        name="Default Theme",
        description="description",
        version="1.0.0",
        author="author",
        tokens=tokens,
        styles=styles,
        breakpoints=breakpoints,
    )


def test_compile_returns_string():
    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(
        create_theme(),
    )

    assert isinstance(
        css,
        str,
    )


def test_compile_contains_root_rule():
    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(
        create_theme(),
    )

    assert ":root {" in css


def test_compile_contains_token_variables():
    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(
        create_theme(),
    )

    assert "--color-text-primary: #111111;" in css
    assert "--color-background-primary: #ffffff;" in css
    assert "--typography-spacing-md: 1rem;" in css
    assert "--typography-spacing-sm: 0.5rem;" in css


def test_compile_contains_component_rule():
    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(
        create_theme(),
    )

    assert ".button {" in css


def test_compile_contains_properties():
    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(
        create_theme(),
    )

    assert "color: var(--color-text-primary);" in css
    assert "background-color: var(--color-background-primary);" in css
    assert "padding: var(--typography-spacing-md);" in css


def test_compile_multiple_components():
    theme = create_theme()

    theme.styles.register(
        "header",
        Style(
            properties={
                "display": "flex",
            }
        ),
    )

    theme.styles.register(
        "footer",
        Style(
            properties={
                "display": "grid",
            }
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button {" in css
    assert ".header {" in css
    assert ".footer {" in css


def test_compile_hover_state():
    theme = create_theme()

    style = theme.styles.get("button")

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            properties=style.properties,
            states={
                "hover": Style(
                    properties={
                        "opacity": "0.8",
                    }
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button:hover {" in css
    assert "opacity: 0.8;" in css


def test_compile_multiple_states():
    theme = create_theme()

    style = theme.styles.get("button")

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            properties=style.properties,
            states={
                "hover": Style(
                    properties={
                        "opacity": "0.8",
                    }
                ),
                "focus": Style(
                    properties={
                        "outline": "none",
                    }
                ),
                "active": Style(
                    properties={
                        "transform": "scale(0.95)",
                    }
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button:hover {" in css
    assert ".button:focus {" in css
    assert ".button:active {" in css


def test_compile_mobile_breakpoint():
    theme = create_theme()

    style = theme.styles.get("button")

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            properties=style.properties,
            responsive={
                "md": Style(
                    properties={
                        "padding": "var(--spacing-sm)",
                    }
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert "@media (max-width: 48rem)" in css
    assert "padding: var(--spacing-sm);" in css


def test_compile_multiple_breakpoints():
    theme = create_theme()

    style = theme.styles.get("button")

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            properties=style.properties,
            responsive={
                "md": Style(
                    properties={
                        "padding": "var(--spacing-sm)",
                    }
                ),
                "lg": Style(
                    properties={
                        "display": "none",
                    }
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert "@media (max-width: 48rem)" in css
    assert "@media (max-width: 64rem)" in css

    assert "padding: var(--spacing-sm);" in css
    assert "display: none;" in css


def test_compile_is_deterministic():
    theme = create_theme()

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css1 = compiler.compile(theme)
    css2 = compiler.compile(copy.deepcopy(theme))

    assert css1 == css2


def test_compile_inherited_style():
    theme = create_theme()

    theme.styles.register(
        "base",
        Style(
            properties={
                "display": "flex",
                "justify-content": "center",
            },
        ),
    )

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            extends="base",
            properties={
                "color": "var(--color-text-primary)",
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button {" in css
    assert "display: flex;" in css
    assert "justify-content: center;" in css
    assert "color: var(--color-text-primary);" in css


def test_compile_nested_states():
    theme = create_theme()

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            properties={
                "display": "flex",
            },
            states={
                "hover": Style(
                    properties={
                        "opacity": "0.9",
                    },
                    states={
                        "active": Style(
                            properties={
                                "transform": "scale(0.95)",
                            },
                        ),
                    },
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button:hover {" in css
    assert ".button:hover:active {" in css
    assert "transform: scale(0.95);" in css


def test_compile_nested_responsive():
    theme = create_theme()

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            responsive={
                "md": Style(
                    responsive={
                        "lg": Style(
                            properties={
                                "display": "none",
                            },
                        ),
                    },
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert "@media (max-width: 48rem)" in css
    assert "@media (max-width: 64rem)" in css
    assert "display: none;" in css


def test_compile_state_inside_breakpoint():
    theme = create_theme()

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            responsive={
                "md": Style(
                    states={
                        "hover": Style(
                            properties={
                                "opacity": "0.5",
                            },
                        ),
                    },
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert "@media (max-width: 48rem)" in css
    assert ".button:hover {" in css
    assert "opacity: 0.5;" in css


def test_compile_breakpoint_inside_state():
    theme = create_theme()

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            states={
                "hover": Style(
                    responsive={
                        "md": Style(
                            properties={
                                "opacity": "0.75",
                            },
                        ),
                    },
                ),
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button:hover {" in css
    assert "@media (max-width: 48rem)" in css
    assert "opacity: 0.75;" in css


def test_compile_multiple_levels_of_inheritance():
    theme = create_theme()

    theme.styles.register(
        "base",
        Style(
            properties={
                "display": "flex",
            },
        ),
    )

    theme.styles.register(
        "card",
        Style(
            extends="base",
            properties={
                "padding": "var(--spacing-md)",
            },
        ),
    )

    theme.styles.register(
        "modal",
        Style(
            extends="card",
            properties={
                "background-color": "var(--background-primary)",
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".modal {" in css
    assert "display: flex;" in css
    assert "padding: var(--spacing-md);" in css
    assert "background-color: var(--background-primary);" in css


def test_compile_empty_theme():
    theme = Theme(
        identifier="empty",
        name="Empty Theme",
        description="description",
        version="1.0.0",
        author="author",
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert isinstance(css, str)
    assert ":root {" in css


def test_compile_preserves_property_order():
    theme = Theme(
        identifier="Test Theme",
        name="TestTheme",
        description="descrition",
        version="1.0.0",
        author="author",
    )

    theme.styles.register(
        "ordered",
        Style(
            properties={
                "display": "flex",
                "padding": "1rem",
                "margin": "0",
                "color": "red",
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)
    # Only the style's own rule (the document base comes first).
    css = css[css.index(".ordered") :]

    display = css.index("display")
    padding = css.index("padding")
    margin = css.index("margin")
    color = css.index("color")

    assert display < padding
    assert padding < margin
    assert margin < color


# def test_compile_effects():
#     theme = create_theme()

#     theme.effects.register_token(
#         Effect(
#             identifier="shadow",
#             css="""
# .shadow {
#     box-shadow: 0 0.25rem 1rem rgba(0,0,0,0.15);
# }
# """.strip(),
#         ),
#     )

#     compiler = CSSCompiler(
#         StyleResolver(),
#     )

#     css = compiler.compile(theme)

#     assert ".shadow" in css
#     assert "box-shadow" in css


# def test_compile_animations():
#     theme = create_theme()

#     theme.animations.register_token(
#         Animation(
#             identifier="fade-in",
#             css="""
# @keyframes fade-in {
#     from {
#         opacity: 0;
#     }
#     to {
#         opacity: 1;
#     }
# }
# """.strip(),
#         ),
#     )

#     compiler = CSSCompiler(
#         StyleResolver(),
#     )

#     css = compiler.compile(theme)

#     assert "@keyframes fade-in" in css
#     assert "opacity: 1;" in css


def test_compiled_css_is_resolved():
    theme = create_theme()

    theme.styles.register(
        "base",
        Style(
            properties={
                "display": "flex",
                "justify-content": "center",
            },
        ),
    )

    theme.styles.unregister("button")
    theme.styles.register(
        "button",
        Style(
            extends="base",
            properties={
                "padding": "var(--spacing-md)",
            },
        ),
    )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    assert ".button {" in css
    assert "display: flex;" in css
    assert "justify-content: center;" in css
    assert "padding: var(--spacing-md);" in css

    assert "extends" not in css


def test_compile_multiple_times_produces_same_output():
    theme = create_theme()

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css1 = compiler.compile(theme)
    css2 = compiler.compile(theme)
    css3 = compiler.compile(theme)

    assert css1 == css2 == css3


def test_compile_large_theme():
    theme = create_theme()

    for i in range(50):
        theme.styles.register(
            f"component-{i}",
            Style(
                properties={
                    "padding": "1rem",
                    "margin": "0",
                },
            ),
        )

    compiler = CSSCompiler(
        StyleResolver(),
    )

    css = compiler.compile(theme)

    for i in range(50):
        assert f".component-{i}" in css
