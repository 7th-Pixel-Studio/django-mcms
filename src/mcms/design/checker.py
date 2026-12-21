"""
The theme checker: finds problems in a theme's JSON before it is used.

Checks (ADR-008, amended):

* metadata: an identifier (letters, digits, ``-``) and a name;
* tokens: every role token (:mod:`mcms.design.roles`) present with its type;
  values in the restricted value language: colours as ``#RGB``, ``#RGBA``,
  ``#RRGGBB`` or ``#RRGGBBAA`` (no ``rgb()``/``rgba()``/``hsl()``), lengths as a
  number and unit or ``clamp(min, preferred, max)``, and so on;
* styles: every ``var(--…)`` names a token of the theme; ``extends`` names a
  style; breakpoints are declared; no ``url()``, ``expression()`` or CSS
  syntax characters (``;``, ``{``, ``}``, ``<``) that could escape the rule;
* animations: keyframes are objects of properties; ``animation-name`` and
  ``animation`` refer to declared animations;
* effects: named styles (properties, states, responsive rules) without
  ``extends`` or effects of their own; a style's ``effects`` names declared
  effects;
* breakpoints: media queries in parentheses.

Errors make the theme unusable (import refuses it); warnings do not.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Literal

from mcms.design.roles import DEFAULT_BREAKPOINTS, ROLE_TOKENS, known_token_type

Level = Literal["error", "warning"]

LENGTH_UNITS = "px|rem|em|%|vw|vh|vmin|vmax|dvw|dvh|svh|lvh|ch|ex|cqw|cqh|cqi|cqb|fr"
_NUMBER = r"-?(?:\d+\.?\d*|\.\d+)"
_LENGTH = rf"(?:{_NUMBER}(?:{LENGTH_UNITS})|0)"
_CLAMP_PART = (
    rf"(?:{_LENGTH}|{_NUMBER}(?:{LENGTH_UNITS})\s*[+-]\s*{_NUMBER}(?:{LENGTH_UNITS}))"
)

HEX_COLOR = re.compile(
    r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})"
)
LENGTH = re.compile(_LENGTH)
CLAMP = re.compile(rf"clamp\(\s*{_LENGTH}\s*,\s*{_CLAMP_PART}\s*,\s*{_LENGTH}\s*\)")
DURATION = re.compile(rf"{_NUMBER}(?:ms|s)")
VARIABLE = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)\s*(?:,[^)]*)?\)")
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9-]*")
_FRAME = r"(?:from|to|\d{1,3}(?:\.\d+)?%)"
KEYFRAME = re.compile(rf"{_FRAME}(?:\s*,\s*{_FRAME})*")
#: Functions never allowed in style values.
FORBIDDEN_FUNCTIONS = re.compile(
    r"\b(url|expression|rgba?|hsla?|image-set|element)\s*\(", re.I
)
#: Characters that could end a declaration or rule.
FORBIDDEN_CHARACTERS = re.compile(r"[;{}<>\\]")
#: The states (CSS pseudo-classes) a style may have, in the order the editor
#: offers them. A state's name becomes part of a CSS selector, so only these
#: are allowed.
STATES: tuple[str, ...] = (
    "hover",
    "focus",
    "focus-visible",
    "focus-within",
    "active",
    "visited",
    "disabled",
    "checked",
    "invalid",
    "placeholder-shown",
    "first-child",
    "last-child",
    "empty",
    "target",
)


@dataclass(frozen=True, slots=True)
class Problem:
    """One finding: where (a JSON path), how bad, and what."""

    level: Level
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.level}: {self.path}: {self.message}"


class ThemeCheck:
    """Collects the problems of one theme. Use :func:`check_theme`."""

    def __init__(self, data: object) -> None:
        # ``object``: the JSON may be anything; run() reports a non-object.
        self.data = data
        self.problems: list[Problem] = []
        self.variables: set[str] = set()
        self.styles: set[str] = set()
        self.breakpoints: set[str] = set()
        self.animations: set[str] = set()
        self.effects: set[str] = set()
        #: Checking one element's own style, without its theme: tokens,
        #: breakpoints and ``extends`` are not known, so they are not checked
        #: (an unknown one simply has no effect).
        self.element = False

    def error(self, path: str, message: str) -> None:
        """Record an error."""
        self.problems.append(Problem("error", path, message))

    def warn(self, path: str, message: str) -> None:
        """Record a warning."""
        self.problems.append(Problem("warning", path, message))

    def run(self) -> list[Problem]:
        """Run every check and return the problems found."""
        if not isinstance(self.data, Mapping):
            self.error("$", "A theme must be a JSON object.")
            return self.problems
        self._metadata(self.data.get("metadata"))
        self._tokens(self.data.get("tokens"))
        animations = self.data.get("animations") or {}
        self.animations = set(animations) if isinstance(animations, Mapping) else set()
        effects = self.data.get("effects") or {}
        self.effects = set(effects) if isinstance(effects, Mapping) else set()
        styles = self.data.get("styles") or {}
        if not isinstance(styles, Mapping):
            self.error("styles", "Styles must be an object.")
            styles = {}
        self.styles = set(styles)
        for name, style in styles.items():
            self._style(f"styles.{name}", style)
        self._animations(animations)
        self._effects(effects)
        return self.problems

    # --- Parts ---------------------------------------------------------------

    def _metadata(self, metadata: object) -> None:
        if not isinstance(metadata, Mapping):
            self.error("metadata", "The theme needs a metadata object.")
            return
        identifier = metadata.get("identifier")
        if not isinstance(identifier, str) or not IDENTIFIER.fullmatch(identifier):
            self.error(
                "metadata.identifier",
                "Needs lowercase letters, digits and '-' (e.g. 'studio-light').",
            )
        if not isinstance(metadata.get("name"), str) or not metadata.get("name"):
            self.error("metadata.name", "The theme needs a name.")
        breakpoints = (metadata.get("responsive") or {}).get("breakpoints") or {}
        if not breakpoints:
            # Themes without breakpoints get the standard set on import.
            self.breakpoints.update(DEFAULT_BREAKPOINTS)
        if not isinstance(breakpoints, Mapping):
            self.error(
                "metadata.responsive.breakpoints", "Breakpoints must be an object."
            )
            return
        for name, query in breakpoints.items():
            self.breakpoints.add(str(name))
            if not (
                isinstance(query, str)
                and query.startswith("(")
                and query.endswith(")")
                and not FORBIDDEN_CHARACTERS.search(query)
            ):
                self.error(
                    f"metadata.responsive.breakpoints.{name}",
                    "A breakpoint is a media query in parentheses, e.g. '(min-width: 48rem)'.",
                )

    def _tokens(self, tokens: object) -> None:
        if not isinstance(tokens, Mapping):
            self.error("tokens", "The theme needs a tokens object.")
            return
        for group, names in tokens.items():
            if not isinstance(names, Mapping):
                self.error(f"tokens.{group}", "A token group must be an object.")
                continue
            for name, token in names.items():
                path = f"tokens.{group}.{name}"
                self.variables.add(f"--{group}-{name}".replace(".", "-"))
                expected = known_token_type(str(group), str(name))
                if expected is None:
                    self.warn(path, "Not a role token; components do not use it.")
                self._token(path, token, expected)
        for group, names in ROLE_TOKENS.items():
            for name in names:
                present = (
                    isinstance(tokens.get(group), Mapping) and name in tokens[group]
                )
                if not present:
                    self.error(f"tokens.{group}.{name}", "This role token is missing.")

    def _token(self, path: str, token: object, expected: str | None) -> None:
        if (
            not isinstance(token, Mapping)
            or "type" not in token
            or "value" not in token
        ):
            self.error(path, "A token is an object with 'type' and 'value'.")
            return
        kind, value = token["type"], token["value"]
        if expected is not None and kind != expected:
            self.error(path, f"Must be of type '{expected}', not '{kind}'.")
        problem = check_value(str(kind), value)
        if problem:
            self.error(path, problem)

    def _style(self, path: str, style: object, *, effect: bool = False) -> None:
        if not isinstance(style, Mapping):
            self.error(path, "A style must be an object.")
            return
        if effect:
            for key in ("extends", "effects"):
                if key in style:
                    self.error(f"{path}.{key}", f"An effect cannot have '{key}'.")
        else:
            self._style_effects(path, style.get("effects"))
        extends = style.get("extends")
        if (
            extends is not None
            and not self.element
            and not effect
            and extends not in self.styles
        ):
            self.error(f"{path}.extends", f"Style '{extends}' does not exist.")
        properties = style.get("properties") or {}
        if not isinstance(properties, Mapping):
            self.error(f"{path}.properties", "Properties must be an object.")
        else:
            for name, value in properties.items():
                self._property(f"{path}.properties.{name}", str(name), value)
        for kind in ("states", "responsive"):
            nested = style.get(kind) or {}
            if not isinstance(nested, Mapping):
                self.error(f"{path}.{kind}", f"'{kind}' must be an object.")
                continue
            for key, child in nested.items():
                if kind == "states" and key not in STATES:
                    self.error(
                        f"{path}.states.{key}",
                        f"'{key}' is not a state. States: {', '.join(STATES)}.",
                    )
                    continue
                if kind == "responsive" and self.element:
                    if not IDENTIFIER.fullmatch(str(key)):
                        self.error(
                            f"{path}.responsive.{key}",
                            f"'{key}' is not a breakpoint name.",
                        )
                        continue
                elif kind == "responsive" and key not in self.breakpoints:
                    self.error(
                        f"{path}.responsive.{key}",
                        f"Breakpoint '{key}' is not declared.",
                    )
                self._style(f"{path}.{kind}.{key}", child, effect=effect)

    def _style_effects(self, path: str, effects: object) -> None:
        """Check a style's ``effects``: a list of effect names."""
        if effects is None:
            return
        if not isinstance(effects, (list, tuple)):
            self.error(f"{path}.effects", "Effects are a list of effect names.")
            return
        for name in effects:
            if not isinstance(name, str) or not IDENTIFIER.fullmatch(name):
                self.error(
                    f"{path}.effects",
                    f"'{name}' is not an effect name (lowercase letters, digits, '-').",
                )
            elif not self.element and name not in self.effects:
                self.error(f"{path}.effects", f"Effect '{name}' is not declared.")

    def _effects(self, effects: object) -> None:
        if not isinstance(effects, Mapping):
            self.error("effects", "Effects must be an object.")
            return
        for name, style in effects.items():
            path = f"effects.{name}"
            if not IDENTIFIER.fullmatch(str(name)):
                self.error(path, "Effect names use lowercase letters, digits and '-'.")
            self._style(path, style, effect=True)

    def _property(self, path: str, name: str, value: object) -> None:
        if not re.fullmatch(r"-{0,2}[a-z][a-z0-9-]*", name):
            self.error(path, f"'{name}' is not a CSS property name.")
        if not isinstance(value, (str, int, float)) or isinstance(value, bool):
            self.error(path, "A value must be text or a number.")
            return
        text = str(value)
        if FORBIDDEN_CHARACTERS.search(text):
            self.error(path, "Values may not contain ; { } < > or \\.")
        function = FORBIDDEN_FUNCTIONS.search(text)
        if function:
            hint = (
                " Use #RRGGBBAA for transparency."
                if function.group(1).lower().startswith(("rgb", "hsl"))
                else ""
            )
            self.error(path, f"{function.group(1)}() is not allowed.{hint}")
        for match in VARIABLE.finditer(text):
            if not self.element and match.group(1) not in self.variables:
                self.error(path, f"{match.group(1)} is not a token of this theme.")
        for color in re.findall(r"#[0-9a-zA-Z]+", text):
            if not HEX_COLOR.fullmatch(color):
                self.error(
                    path, f"'{color}' is not a hex colour of 3, 4, 6 or 8 digits."
                )
        if name in ("animation", "animation-name"):
            words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_-]*", text))
            if name == "animation-name" and not words & (self.animations | {"none"}):
                self.error(path, "Names an animation the theme does not declare.")
            if name == "animation" and self.animations and not words & self.animations:
                self.warn(path, "Names no animation the theme declares.")

    def _animations(self, animations: object) -> None:
        if not isinstance(animations, Mapping):
            self.error("animations", "Animations must be an object.")
            return
        for name, frames in animations.items():
            path = f"animations.{name}"
            if not IDENTIFIER.fullmatch(str(name)):
                self.error(
                    path, "Animation names use lowercase letters, digits and '-'."
                )
            if not isinstance(frames, Mapping) or not frames:
                self.error(
                    path, "An animation maps keyframes (from, to, 50%) to properties."
                )
                continue
            for frame, properties in frames.items():
                if not KEYFRAME.fullmatch(str(frame)):
                    self.error(
                        f"{path}.{frame}",
                        "Keyframes are 'from', 'to' or percentages ('0%, 100%').",
                    )
                if not isinstance(properties, Mapping):
                    self.error(
                        f"{path}.{frame}", "A keyframe is an object of properties."
                    )
                    continue
                for prop, value in properties.items():
                    self._property(f"{path}.{frame}.{prop}", str(prop), value)


def check_value(kind: str, value: object) -> str | None:
    """Return why ``value`` is not a valid token of ``kind``, or ``None``."""
    text = str(value).strip()
    if kind == "color":
        if not isinstance(value, str) or not HEX_COLOR.fullmatch(text):
            return "Colours are #RGB, #RGBA, #RRGGBB or #RRGGBBAA."
    elif kind == "length":
        if not isinstance(value, str) or not (
            LENGTH.fullmatch(text) or CLAMP.fullmatch(text)
        ):
            return "Lengths are a number with a unit (1.5rem) or clamp(min, preferred, max)."
    elif kind == "duration":
        if not isinstance(value, str) or not DURATION.fullmatch(text):
            return "Durations are a number with ms or s."
    elif kind == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            return "Must be a whole number."
    elif kind == "number":
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return "Must be a number."
    elif kind in ("string", "shadow"):
        if not isinstance(value, str) or not text:
            return "Must be text."
        if FORBIDDEN_CHARACTERS.search(text) or FORBIDDEN_FUNCTIONS.search(text):
            return "May not contain ; { } < > \\ or url()/rgba()-style functions."
        if kind == "shadow":
            for color in re.findall(r"#[0-9a-zA-Z]+", text):
                if not HEX_COLOR.fullmatch(color):
                    return f"'{color}' is not a hex colour of 3, 4, 6 or 8 digits."
    elif kind == "angle":
        if not isinstance(value, str) or not re.fullmatch(
            rf"{_NUMBER}(?:deg|rad|turn|grad)", text
        ):
            return "Angles are a number with deg, rad, turn or grad."
    else:
        return f"Unknown token type '{kind}'."
    return None


def check_theme(data: object) -> list[Problem]:
    """Return the problems of a theme's JSON data (errors and warnings)."""
    return ThemeCheck(data).run()


def check_element_style(style: object) -> list[Problem]:
    """
    Return the problems of one element's own style (``RenderNode.style``).

    The same rules as a theme's styles: property names, values without
    ``; { } < > \\`` or ``url()``, known states. Tokens, breakpoints and
    ``extends`` are not checked, because the theme is not known here.
    """
    check = ThemeCheck(None)
    check.element = True
    check._style("style", style)
    return check.problems


def errors(problems: Iterable[Problem]) -> list[Problem]:
    """Return only the errors."""
    return [problem for problem in problems if problem.level == "error"]
