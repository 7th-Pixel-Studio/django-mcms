"""
The role tokens every theme defines (ADR-008, amended in M4).

Tokens are shared *roles*, not per-component values: a button and a card both
use ``--radius-md``; headings use the ``font.size-*`` scale. A theme must
define every token below with the given type. A theme may add its own tokens
(the checker warns, so typos are noticed), but components and baseline themes
use only these.

In theme JSON, tokens are grouped::

    "tokens": {"color": {"accent": {"type": "color", "value": "#2563EB"}}}

and become CSS custom properties named ``--<group>-<name>``: ``--color-accent``.
"""

from __future__ import annotations

from types import MappingProxyType

#: group → name → token type.
ROLE_TOKENS: MappingProxyType[str, MappingProxyType[str, str]] = MappingProxyType(
    {
        group: MappingProxyType(names)
        for group, names in {
            "color": {
                "text": "color",
                "text-muted": "color",
                "text-inverse": "color",
                "link": "color",
                "link-hover": "color",
                "page": "color",
                "surface": "color",
                "surface-alt": "color",
                "overlay": "color",
                "border": "color",
                "border-strong": "color",
                "focus": "color",
                "accent": "color",
                "accent-hover": "color",
                "on-accent": "color",
                "success": "color",
                "warning": "color",
                "danger": "color",
                "info": "color",
            },
            "font": {
                "family-body": "string",
                "family-heading": "string",
                "family-mono": "string",
                "size-sm": "length",
                "size-base": "length",
                "size-lg": "length",
                "size-xl": "length",
                "size-2xl": "length",
                "size-3xl": "length",
                "weight-body": "integer",
                "weight-bold": "integer",
                "line-body": "number",
                "line-heading": "number",
            },
            "space": {
                "xs": "length",
                "sm": "length",
                "md": "length",
                "lg": "length",
                "xl": "length",
                "2xl": "length",
            },
            "size": {
                "control-height": "length",
                "icon": "length",
            },
            "radius": {
                "sm": "length",
                "md": "length",
                "lg": "length",
                "full": "length",
            },
            "border": {
                "width": "length",
            },
            "shadow": {
                "sm": "shadow",
                "lg": "shadow",
            },
            "motion": {
                "duration": "duration",
                "easing": "string",
            },
            "layout": {
                "content-width": "length",
                "reading-width": "length",
            },
        }.items()
    }
)


#: Tokens a theme may define and MCMS knows (no "not a role token" warning),
#: but does not require: older themes stay valid. group → name → type.
#: ``motion.*-entrance`` time an element's entrance animation (M8);
#: ``motion.distance`` is how far the starter animations move;
#: ``shadow.md`` sits between ``shadow.sm`` and ``shadow.lg``.
OPTIONAL_TOKENS: MappingProxyType[str, MappingProxyType[str, str]] = MappingProxyType(
    {
        "motion": MappingProxyType(
            {
                "duration-entrance": "duration",
                "easing-entrance": "string",
                "distance": "length",
            }
        ),
        "shadow": MappingProxyType({"md": "shadow"}),
    }
)


def known_token_type(group: str, name: str) -> str | None:
    """Return the type of a role or optional token, or ``None`` if MCMS does not know it."""
    for tokens in (ROLE_TOKENS, OPTIONAL_TOKENS):
        if group in tokens and name in tokens[group]:
            return tokens[group][name]
    return None


def role_token_names() -> list[str]:
    """Return every role token as ``group.name`` (the theme's token identifier)."""
    return [f"{group}.{name}" for group, names in ROLE_TOKENS.items() for name in names]


def css_variable(identifier: str) -> str:
    """Return the CSS custom property for ``group.name``: ``--group-name``."""
    return "--" + identifier.replace(".", "-")


#: Breakpoints of the baseline themes: mobile first, none overlapping.
DEFAULT_BREAKPOINTS: MappingProxyType[str, str] = MappingProxyType(
    {
        "sm": "(min-width: 40rem)",
        "md": "(min-width: 48rem)",
        "lg": "(min-width: 64rem)",
        "xl": "(min-width: 80rem)",
        "2xl": "(min-width: 96rem)",
    }
)
