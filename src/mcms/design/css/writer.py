from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager


class CSSWriter:
    """
    Utility for generating well-formatted CSS.

    The writer is intentionally unaware of Themes, Styles, Tokens or any
    MCMS-specific concepts. It only knows how to write valid CSS.

    Features
    --------
    - Automatic indentation
    - Rule nesting
    - CSS property formatting
    - Comments
    - Blank lines
    - Raw CSS output
    - Context manager support for rules
    """

    INDENT = "    "

    def __init__(self) -> None:
        self._lines: list[str] = []
        self._indent = 0

    @property
    def indentation(self) -> int:
        """
        Current indentation level.
        """
        return self._indent

    def begin_rule(
        self,
        selector: str,
    ) -> None:
        """
        Begin a CSS rule.

        Example
        -------
        .button {
        """
        self._write_line(f"{selector} {{")
        self._indent += 1

    def end_rule(self) -> None:
        """
        End the current CSS rule.
        """
        if self._indent == 0:
            raise ValueError("Cannot end a CSS rule that was never started.")

        self._indent -= 1
        self._write_line("}")

    @contextmanager
    def rule(
        self,
        selector: str,
    ) -> Generator[None]:
        """
        Context manager for writing a CSS rule.

        Example
        -------
        with writer.rule(".button"):
            writer.property("display", "flex")
        """
        self.begin_rule(selector)

        try:
            yield
        finally:
            self.end_rule()

    def property(
        self,
        name: str,
        value: str,
    ) -> None:
        """
        Write a CSS property.

        Example
        -------
        color: red;
        """
        self._write_line(f"{name}: {value};")

    def comment(
        self,
        text: str,
    ) -> None:
        """
        Write a CSS comment.

        Example
        -------
        /* Typography */
        """
        self._write_line(f"/* {text} */")

    def raw(
        self,
        css: str,
    ) -> None:
        """
        Write raw CSS without modification.

        Multi-line CSS is indented correctly.
        """
        for line in css.splitlines():
            self._write_line(line)

    def blank_line(self) -> None:
        """
        Insert a blank line.
        """
        if not self._lines:
            return

        if self._lines[-1] == "":
            return

        self._lines.append("")

    def render(self) -> str:
        """
        Render the generated CSS.
        """
        return "\n".join(self._lines)

    def clear(self) -> None:
        """
        Clear the writer contents.
        """
        self._lines.clear()
        self._indent = 0

    def properties(
        self,
        properties: dict[str, str],
    ) -> None:
        """
        Write multiple CSS properties.
        """
        for name, value in properties.items():
            self.property(
                name,
                value,
            )

    def _write_line(
        self,
        line: str,
    ) -> None:
        """
        Write a single indented line.
        """
        self._lines.append(f"{self.INDENT * self._indent}{line}")

    def __str__(self) -> str:
        return self.render()

    def __len__(self) -> int:
        return len(self._lines)
