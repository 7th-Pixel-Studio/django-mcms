import pytest

from mcms_design.css.writer import CSSWriter


def test_begin_and_end_rule():
    writer = CSSWriter()

    writer.begin_rule(".button")
    writer.end_rule()

    assert writer.render() == (
        ".button {\n"
        "}"
    )


def test_property():
    writer = CSSWriter()

    with writer.rule(".button"):
        writer.property(
            "display",
            "flex",
        )

    assert writer.render() == (
        ".button {\n"
        "    display: flex;\n"
        "}"
    )


def test_properties():
    writer = CSSWriter()

    with writer.rule(".button"):
        writer.properties(
            {
                "display": "flex",
                "padding": "1rem",
                "margin": "0",
            }
        )

    assert writer.render() == (
        ".button {\n"
        "    display: flex;\n"
        "    padding: 1rem;\n"
        "    margin: 0;\n"
        "}"
    )


def test_comment():
    writer = CSSWriter()

    writer.comment("Buttons")

    assert writer.render() == (
        "/* Buttons */"
    )


def test_blank_line():
    writer = CSSWriter()

    writer.comment("One")
    writer.blank_line()
    writer.comment("Two")

    assert writer.render() == (
        "/* One */\n"
        "\n"
        "/* Two */"
    )


def test_blank_line_at_start_is_ignored():
    writer = CSSWriter()

    writer.blank_line()

    assert writer.render() == ""


def test_duplicate_blank_lines_are_ignored():
    writer = CSSWriter()

    writer.comment("One")
    writer.blank_line()
    writer.blank_line()
    writer.comment("Two")

    assert writer.render() == (
        "/* One */\n"
        "\n"
        "/* Two */"
    )


def test_raw_single_line():
    writer = CSSWriter()

    writer.raw(
        '@charset "UTF-8";',
    )

    assert writer.render() == (
        '@charset "UTF-8";'
    )


def test_raw_multi_line():
    writer = CSSWriter()

    writer.begin_rule("@media screen")

    writer.raw(
        ".button {\n"
        "display: none;\n"
        "}",
    )

    writer.end_rule()

    assert writer.render() == (
        "@media screen {\n"
        "    .button {\n"
        "    display: none;\n"
        "    }\n"
        "}"
    )


def test_nested_rules():
    writer = CSSWriter()

    with writer.rule("@media (max-width: 48rem)"):
        with writer.rule(".button"):
            writer.property(
                "display",
                "none",
            )

    assert writer.render() == (
        "@media (max-width: 48rem) {\n"
        "    .button {\n"
        "        display: none;\n"
        "    }\n"
        "}"
    )


def test_multiple_properties_and_nested_rules():
    writer = CSSWriter()

    with writer.rule("@media (max-width: 48rem)"):
        with writer.rule(".button"):
            writer.properties(
                {
                    "display": "flex",
                    "padding": "1rem",
                }
            )

    assert writer.render() == (
        "@media (max-width: 48rem) {\n"
        "    .button {\n"
        "        display: flex;\n"
        "        padding: 1rem;\n"
        "    }\n"
        "}"
    )


def test_multiple_top_level_rules():
    writer = CSSWriter()

    with writer.rule(".header"):
        writer.property(
            "display",
            "flex",
        )

    writer.blank_line()

    with writer.rule(".footer"):
        writer.property(
            "display",
            "grid",
        )

    assert writer.render() == (
        ".header {\n"
        "    display: flex;\n"
        "}\n"
        "\n"
        ".footer {\n"
        "    display: grid;\n"
        "}"
    )


def test_clear():
    writer = CSSWriter()

    writer.comment("Comment")

    with writer.rule(".button"):
        writer.property(
            "display",
            "flex",
        )

    writer.clear()

    assert writer.render() == ""
    assert writer.indentation == 0
    assert len(writer) == 0


def test_len():
    writer = CSSWriter()

    assert len(writer) == 0

    writer.comment("Comment")

    assert len(writer) == 1

    writer.blank_line()

    assert len(writer) == 2


def test_str():
    writer = CSSWriter()

    writer.comment("Comment")

    assert str(writer) == "/* Comment */"


def test_end_rule_without_begin_raises():
    writer = CSSWriter()

    with pytest.raises(ValueError):
        writer.end_rule()


def test_context_manager_restores_indentation():
    writer = CSSWriter()

    with writer.rule(".button"):
        writer.property(
            "display",
            "block",
        )

    assert writer.indentation == 0


def test_context_manager_restores_indentation_after_exception():
    writer = CSSWriter()

    with pytest.raises(RuntimeError):
        with writer.rule(".button"):
            raise RuntimeError()

    assert writer.indentation == 0

    assert writer.render() == (
        ".button {\n"
        "}"
    )


def test_write_after_nested_rule():
    writer = CSSWriter()

    with writer.rule("@media screen"):
        with writer.rule(".button"):
            writer.property(
                "display",
                "none",
            )

        writer.comment("Done")

    assert writer.render() == (
        "@media screen {\n"
        "    .button {\n"
        "        display: none;\n"
        "    }\n"
        "    /* Done */\n"
        "}"
    )


def test_multiple_comments():
    writer = CSSWriter()

    writer.comment("Tokens")
    writer.blank_line()
    writer.comment("Components")
    writer.blank_line()
    writer.comment("Animations")

    assert writer.render() == (
        "/* Tokens */\n"
        "\n"
        "/* Components */\n"
        "\n"
        "/* Animations */"
    )


def test_property_order_is_preserved():
    writer = CSSWriter()

    with writer.rule(".button"):
        writer.properties(
            {
                "display": "flex",
                "padding": "1rem",
                "margin": "0",
                "color": "red",
            }
        )

    css = writer.render()

    assert css.index("display") < css.index("padding")
    assert css.index("padding") < css.index("margin")
    assert css.index("margin") < css.index("color")