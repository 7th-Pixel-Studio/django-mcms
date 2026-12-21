"""
Build the six baseline seed bundles in ``src/mcms/seeds/bundles``.

Each bundle is a theme derived from the default theme
(``src/mcms/design/themes/default-theme.json``) plus a layout and a home page
that show the theme off: sections, cards, buttons, animations and effects.
Run it from the repository root after changing the default theme or this
file, then check the result (``mcms_theme check`` and the tests in
``tests/seeds/test_baseline_bundles.py``)::

    python scripts/build_baseline_bundles.py

Node ids are fixed (UUID 5 of the bundle and a counter), so building again
gives the same files.
"""

from __future__ import annotations

import copy
import json
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "mcms" / "seeds" / "bundles"
DEFAULT_THEME = ROOT / "src" / "mcms" / "design" / "themes" / "default-theme.json"

SANS = "Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif"
SERIF = "Iowan Old Style, Charter, Georgia, Cambria, serif"
MONO = "ui-monospace, JetBrains Mono, SFMono-Regular, Consolas, monospace"
GROTESK = "Space Grotesk, Inter, ui-sans-serif, system-ui, sans-serif"
ROUNDED = "Nunito, ui-rounded, Inter, system-ui, sans-serif"
SYSTEM = "system-ui, -apple-system, Segoe UI, Roboto, sans-serif"

#: Each theme: its tokens, style changes, motion, and the words on its page.
#: ``animations`` names the animation used for each part of the page.
THEMES: dict[str, dict[str, Any]] = {
    "business": {
        "name": "Business",
        "description": "Clear and trustworthy: navy text, blue accent, crisp cards.",
        "color": {
            "text": "#0F172A",
            "text-muted": "#475569",
            "text-inverse": "#FFFFFF",
            "link": "#1D4ED8",
            "link-hover": "#1E3A8A",
            "page": "#FFFFFF",
            "surface": "#FFFFFF",
            "surface-alt": "#F1F5F9",
            "overlay": "#0F172A99",
            "border": "#E2E8F0",
            "border-strong": "#94A3B8",
            "focus": "#2563EB",
            "accent": "#1D4ED8",
            "accent-hover": "#1E40AF",
            "on-accent": "#FFFFFF",
            "success": "#15803D",
            "warning": "#B45309",
            "danger": "#B91C1C",
            "info": "#0369A1",
        },
        "font": {
            "family-body": SANS,
            "family-heading": SANS,
            "size-3xl": "clamp(2.25rem, 3vw + 1.5rem, 3.5rem)",
            "size-2xl": "clamp(1.75rem, 2vw + 1rem, 2.25rem)",
        },
        "radius": {"sm": "0.25rem", "md": "0.375rem", "lg": "0.75rem"},
        "motion": {
            "duration-entrance": "650ms",
            "easing-entrance": "cubic-bezier(0.2, 0.7, 0.2, 1)",
            "distance": "1.25rem",
        },
        "animations": {
            "hero": "rise-in",
            "card": "rise-in",
            "left": "slide-in-left",
            "right": "slide-in-right",
            "quote": "fade-in",
            "cta": "zoom-in",
        },
        "card_effects": ["lift"],
        "tagline": "Consulting and delivery",
        "hero": "Grow with a partner you can rely on",
        "lead": "We help growing companies plan, build and run the systems "
        "their customers depend on.",
        "features": [
            ("Plan", "We start by listening, then write down what success looks like."),
            ("Make", "Small steps, shown early, so nothing surprises anyone."),
            ("Care", "After launch we keep things fast, safe and up to date."),
        ],
        "about": (
            "Twenty years of steady work",
            "We are a team of twelve: engineers, designers and project leads "
            "who have shipped together for years. Most of our clients found us "
            "through someone we had already helped.",
        ),
        "stats": [
            ("20+", "years in business"),
            ("350", "projects delivered"),
            ("98%", "of clients come back"),
        ],
        "quote": (
            "They told us what would go wrong before it did, and then made "
            "sure it didn't."
        ),
        "quote_by": "Amina Odhiambo, operations director",
        "cta": (
            "Ready when you are",
            "Tell us where you want to be next year. "
            "We will reply within one working day.",
        ),
    },
    "editorial": {
        "name": "Editorial",
        "description": "For reading: serif type, warm paper, generous measure.",
        "color": {
            "text": "#1C1917",
            "text-muted": "#57534E",
            "text-inverse": "#FAFAF9",
            "link": "#9F1239",
            "link-hover": "#881337",
            "page": "#FBF8F3",
            "surface": "#FFFDF9",
            "surface-alt": "#F3EDE4",
            "overlay": "#1C191799",
            "border": "#E7DFD3",
            "border-strong": "#A8A29E",
            "focus": "#BE123C",
            "accent": "#9F1239",
            "accent-hover": "#881337",
            "on-accent": "#FFFFFF",
            "success": "#3F6212",
            "warning": "#A16207",
            "danger": "#B91C1C",
            "info": "#1E40AF",
        },
        "font": {
            "family-body": SERIF,
            "family-heading": SERIF,
            "size-base": "1.125rem",
            "size-lg": "1.25rem",
            "line-body": 1.75,
            "size-3xl": "clamp(2.5rem, 4vw + 1.25rem, 4rem)",
            "size-2xl": "clamp(1.75rem, 2vw + 1rem, 2.5rem)",
            "weight-bold": 600,
        },
        "radius": {"sm": "0.125rem", "md": "0.25rem", "lg": "0.375rem"},
        "layout": {"reading-width": "40rem", "content-width": "72rem"},
        "motion": {
            "duration-entrance": "900ms",
            "easing-entrance": "cubic-bezier(0.25, 0.1, 0.25, 1)",
            "distance": "0.75rem",
        },
        "animations": {
            "hero": "fade-in",
            "card": "rise-in",
            "left": "fade-in",
            "right": "fade-in",
            "quote": "fade-in",
            "cta": "fade-in",
        },
        "card_effects": ["raised"],
        "tagline": "Issue 42, winter",
        "hero": "Stories worth the time it takes to read them",
        "lead": "Long reads on cities, craft and the people who keep both going, "
        "published every other Sunday.",
        "features": [
            ("Essays", "Arguments made slowly, with footnotes you will want to read."),
            ("Profiles", "Time spent with people who are very good at one thing."),
            ("Letters", "Readers write back. The best letters run in the next issue."),
        ],
        "about": (
            "A small magazine, on purpose",
            "Four editors, a few dozen writers and no algorithm. We publish less "
            "than most, and we take our time with every piece.",
        ),
        "stats": [
            ("42", "issues so far"),
            ("18 min", "average read"),
            ("0", "adverts"),
        ],
        "quote": "The only magazine I finish. Every single issue.",
        "quote_by": "A reader in Lisbon",
        "cta": (
            "Get the next issue",
            "Free, every other Sunday. Leave whenever you like.",
        ),
    },
    "portfolio": {
        "name": "Portfolio",
        "description": "Dark and bold: large headings, square corners, bright accent.",
        "color": {
            "text": "#F5F5F4",
            "text-muted": "#A8A29E",
            "text-inverse": "#0C0A09",
            "link": "#FACC15",
            "link-hover": "#FDE047",
            "page": "#0C0A09",
            "surface": "#1C1917",
            "surface-alt": "#292524",
            "overlay": "#000000B3",
            "border": "#292524",
            "border-strong": "#57534E",
            "focus": "#FACC15",
            "accent": "#FACC15",
            "accent-hover": "#FDE047",
            "on-accent": "#0C0A09",
            "success": "#4ADE80",
            "warning": "#FBBF24",
            "danger": "#F87171",
            "info": "#60A5FA",
        },
        "font": {
            "family-body": SANS,
            "family-heading": GROTESK,
            "size-3xl": "clamp(3rem, 7vw + 1rem, 6rem)",
            "size-2xl": "clamp(2rem, 3vw + 1rem, 3rem)",
            "weight-bold": 700,
            "line-heading": 1.05,
        },
        "radius": {"sm": "0", "md": "0", "lg": "0"},
        "shadow": {
            "sm": "0 0 0 1px #292524",
            "md": "0 0 0 1px #57534E",
            "lg": "0 24px 48px -12px #000000CC",
        },
        "motion": {
            "duration-entrance": "800ms",
            "easing-entrance": "cubic-bezier(0.16, 1, 0.3, 1)",
            "distance": "2.5rem",
        },
        "animations": {
            "hero": "blur-in",
            "card": "rise-in",
            "left": "slide-in-left",
            "right": "slide-in-right",
            "quote": "blur-in",
            "cta": "zoom-in",
        },
        "card_effects": ["lift"],
        "header_effects": ["glass"],
        "tagline": "Independent studio",
        "hero": "Selected work, 2019 to now",
        "lead": "Identity, interfaces and motion for people who make things.",
        "features": [
            ("Brand", "Names, marks and the rules that keep them consistent."),
            ("Product", "Interfaces that explain themselves the first time."),
            ("Motion", "Movement that guides the eye, and never wastes it."),
        ],
        "about": (
            "Two people, one table",
            "We take on four projects a year and work on each from the first "
            "sketch to the last file, so nothing gets lost along the way.",
        ),
        "stats": [("4", "projects a year"), ("11", "awards"), ("2", "people")],
        "quote": "They made our idea look like it had always existed.",
        "quote_by": "Founder, a design tools company",
        "cta": (
            "Have something in mind?",
            "Booking projects for the spring. Tell us about yours.",
        ),
    },
    "product": {
        "name": "Product",
        "description": "Friendly software: violet accent, rounded corners, soft depth.",
        "color": {
            "text": "#18181B",
            "text-muted": "#52525B",
            "text-inverse": "#FFFFFF",
            "link": "#6D28D9",
            "link-hover": "#5B21B6",
            "page": "#FAFAFF",
            "surface": "#FFFFFF",
            "surface-alt": "#F4F2FF",
            "overlay": "#18181B99",
            "border": "#E4E2F2",
            "border-strong": "#A1A1AA",
            "focus": "#7C3AED",
            "accent": "#6D28D9",
            "accent-hover": "#5B21B6",
            "on-accent": "#FFFFFF",
            "success": "#047857",
            "warning": "#B45309",
            "danger": "#BE123C",
            "info": "#1D4ED8",
        },
        "font": {
            "family-body": SANS,
            "family-heading": SANS,
            "size-3xl": "clamp(2.5rem, 4vw + 1rem, 4rem)",
            "weight-bold": 800,
            "line-heading": 1.1,
        },
        "radius": {"sm": "0.5rem", "md": "0.75rem", "lg": "1.25rem"},
        "shadow": {
            "sm": "0 1px 3px #18181B14",
            "md": "0 10px 30px -12px #6D28D933",
            "lg": "0 20px 40px -16px #6D28D940",
        },
        "space": {"lg": "1.75rem", "xl": "2.5rem", "2xl": "4rem"},
        "motion": {
            "duration-entrance": "600ms",
            "easing-entrance": "cubic-bezier(0.22, 1, 0.36, 1)",
            "distance": "1.5rem",
        },
        "animations": {
            "hero": "zoom-in",
            "card": "rise-in",
            "left": "slide-in-left",
            "right": "slide-in-right",
            "quote": "rise-in",
            "cta": "zoom-in",
        },
        "card_effects": ["lift"],
        "header_effects": ["glass"],
        "tagline": "Version 3 is here",
        "hero": "Ship your next release with confidence",
        "lead": "Plan releases, review changes and roll back in one click. "
        "Your team will wonder how they managed before.",
        "features": [
            ("Plan", "Every change on one board, sorted by what ships next."),
            ("Review", "Side-by-side previews that the whole team can comment on."),
            ("Release", "Roll out to a few users first, then to everyone."),
        ],
        "about": (
            "Built by people who ship",
            "We released our own app forty times last year with this tool. "
            "Every feature started as a problem we had ourselves.",
        ),
        "stats": [
            ("40", "releases last year"),
            ("1 click", "to roll back"),
            ("12k", "teams"),
        ],
        "quote": "Releases used to be a day of worry. Now they are a Tuesday.",
        "quote_by": "Lead engineer, a payments company",
        "cta": (
            "Try it free for 30 days",
            "No card needed. Bring your team, keep your work if you stay.",
        ),
    },
    "community": {
        "name": "Community",
        "description": "Warm and welcoming: green accent, round buttons, larger text.",
        "color": {
            "text": "#1F2937",
            "text-muted": "#4B5563",
            "text-inverse": "#FFFFFF",
            "link": "#166534",
            "link-hover": "#14532D",
            "page": "#FFFBF5",
            "surface": "#FFFFFF",
            "surface-alt": "#FEF3E2",
            "overlay": "#1F293799",
            "border": "#F3E3CC",
            "border-strong": "#9CA3AF",
            "focus": "#16A34A",
            "accent": "#166534",
            "accent-hover": "#14532D",
            "on-accent": "#FFFFFF",
            "success": "#15803D",
            "warning": "#B45309",
            "danger": "#B91C1C",
            "info": "#1D4ED8",
        },
        "font": {
            "family-body": ROUNDED,
            "family-heading": ROUNDED,
            "size-base": "1.0625rem",
            "size-3xl": "clamp(2.25rem, 3vw + 1.25rem, 3.25rem)",
            "weight-bold": 800,
        },
        "radius": {"sm": "0.5rem", "md": "1rem", "lg": "1.5rem"},
        "size": {"control-height": "2.75rem"},
        "motion": {
            "duration-entrance": "700ms",
            "easing-entrance": "cubic-bezier(0.34, 1.56, 0.64, 1)",
            "distance": "1.5rem",
        },
        "animations": {
            "hero": "rise-in",
            "card": "zoom-in",
            "left": "rise-in",
            "right": "rise-in",
            "quote": "zoom-in",
            "cta": "rise-in",
        },
        "card_effects": ["grow"],
        "overrides": {
            "button": {"border-radius": "var(--radius-full)"},
            "link--button": {"border-radius": "var(--radius-full)"},
        },
        "tagline": "Open to everyone",
        "hero": "Neighbours helping neighbours since 2009",
        "lead": "A food bank, a tool library and a Saturday repair café, all run "
        "by volunteers from the neighbourhood.",
        "features": [
            (
                "Food bank",
                "Fresh and dry food every Tuesday and Friday, no questions asked.",
            ),
            (
                "Tool library",
                "Borrow a drill, a ladder or a sewing machine for a week.",
            ),
            ("Repair café", "Bring something broken. We fix it together, over tea."),
        ],
        "about": (
            "Run by the people it serves",
            "Everyone who helps out lives within a few streets. Most of them "
            "came for help once and stayed to give it.",
        ),
        "stats": [
            ("120", "volunteers"),
            ("3,400", "meals a month"),
            ("900", "repairs a year"),
        ],
        "quote": "I came to fix a toaster and ended up running the Saturday café.",
        "quote_by": "Joseph, volunteer since 2016",
        "cta": (
            "Come and say hello",
            "Drop in any Saturday morning, or write to "
            "us and we will find you something to do.",
        ),
    },
    "minimal": {
        "name": "Minimal",
        "description": "Black on white, system fonts, no shadows, nothing extra.",
        "color": {
            "text": "#111111",
            "text-muted": "#555555",
            "text-inverse": "#FFFFFF",
            "link": "#111111",
            "link-hover": "#555555",
            "page": "#FFFFFF",
            "surface": "#FFFFFF",
            "surface-alt": "#F5F5F5",
            "overlay": "#111111B3",
            "border": "#E5E5E5",
            "border-strong": "#111111",
            "focus": "#111111",
            "accent": "#111111",
            "accent-hover": "#333333",
            "on-accent": "#FFFFFF",
            "success": "#166534",
            "warning": "#92400E",
            "danger": "#991B1B",
            "info": "#1E3A8A",
        },
        "font": {
            "family-body": SYSTEM,
            "family-heading": SYSTEM,
            "size-3xl": "clamp(2rem, 3vw + 1rem, 3rem)",
            "weight-bold": 600,
        },
        "radius": {"sm": "0", "md": "0", "lg": "0"},
        "shadow": {
            "sm": "0 0 0 1px #E5E5E5",
            "md": "0 0 0 1px #E5E5E5",
            "lg": "0 0 0 1px #111111",
        },
        "motion": {
            "duration-entrance": "450ms",
            "easing-entrance": "ease-out",
            "distance": "0.5rem",
        },
        "animations": {
            "hero": "fade-in",
            "card": "fade-in",
            "left": "fade-in",
            "right": "fade-in",
            "quote": "fade-in",
            "cta": "fade-in",
        },
        "card_effects": ["lift"],
        "effects": {
            # Nothing moves: hovering a card only darkens its border.
            "lift": {
                "properties": {
                    "transition-property": "border-color",
                    "transition-duration": "var(--motion-duration)",
                    "transition-timing-function": "var(--motion-easing)",
                },
                "states": {
                    "hover": {
                        "properties": {"border-color": "var(--color-border-strong)"}
                    }
                },
            },
        },
        "overrides": {
            "link": {"text-decoration": "underline", "text-underline-offset": "0.2em"},
            "section--hero": {"background-image": None, "text-align": "start"},
        },
        "tagline": "Notes",
        "hero": "Less, said clearly",
        "lead": "A studio for plain websites: fast to load, easy to read, "
        "simple to change.",
        "features": [
            ("Write", "Say the thing. Then remove what is not the thing."),
            ("Build", "Plain pages that load fast on any connection."),
            ("Keep", "Sites that are still easy to change in five years."),
        ],
        "about": (
            "One person, few rules",
            "No trackers, no pop-ups, no build steps. Pages that do one job "
            "and do it well.",
        ),
        "stats": [("0.4 s", "to load"), ("0", "trackers"), ("1", "person")],
        "quote": "Exactly what we asked for, and nothing we did not.",
        "quote_by": "A small bookshop",
        "cta": ("Write to me", "I read every message and answer within a week."),
    },
}

#: Namespace of the node ids.
NAMESPACE = uuid.UUID("6f1f9d2e-0c6b-4b1a-9d3e-7d1c2b3a4f50")


def build_theme(
    key: str, spec: dict[str, Any], default: dict[str, Any]
) -> dict[str, Any]:
    """Return the theme of ``key``: the default theme with ``spec``'s changes."""
    data = copy.deepcopy(default)
    tokens = data["tokens"]
    for group in (
        "color",
        "font",
        "radius",
        "shadow",
        "space",
        "size",
        "layout",
        "motion",
    ):
        for name, value in (spec.get(group) or {}).items():
            tokens[group][name]["value"] = value
    tokens["font"]["family-mono"]["value"] = MONO
    for style, changes in (spec.get("overrides") or {}).items():
        properties = data["styles"][style].setdefault("properties", {})
        for name, value in changes.items():
            if value is None:
                properties.pop(name, None)
            else:
                properties[name] = value
    if spec.get("header_effects"):
        # The header lets the page show through, blurred, as it scrolls by.
        data["styles"]["header"]["effects"] = spec["header_effects"]
        data["styles"]["header"]["properties"].pop("background-color", None)
    data["effects"].update(copy.deepcopy(spec.get("effects") or {}))
    metadata = data["metadata"]
    metadata.update(
        identifier=f"baseline-{key}",
        name=spec["name"],
        description=spec["description"],
        version="1.1.0",
        author="7th Pixel Studio",
        license="BSD-3-Clause",
    )
    return data


class Tree:
    """Builds nodes with fixed ids."""

    def __init__(self, key: str) -> None:
        self.key = key
        self.count = 0

    def node(
        self,
        component: str,
        values: dict[str, Any] | None = None,
        children: list[dict[str, Any]] | tuple[dict[str, Any], ...] = (),
        style: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Return a node of ``component``."""
        self.count += 1
        node_id = str(uuid.uuid5(NAMESPACE, f"{self.key}-{self.count}"))
        return {
            "id": node_id,
            "component_id": component,
            "values": {**(values or {}), "id": node_id},
            "style": style or {},
            "children": list(children),
        }


def motion(name: str, trigger: str = "in-view", delay: int = 0) -> dict[str, str]:
    """Return the animation values of an element."""
    values = {"motion": name, "motion_trigger": trigger}
    if delay:
        values["motion_delay"] = f"{delay}ms"
    return values


#: Fixed ids of the sections the navigation links to (``#features``…).
def section_id(key: str, name: str) -> str:
    """Return the id of the home page section ``name`` of theme ``key``."""
    return str(uuid.uuid5(NAMESPACE, f"{key}-section-{name}"))


def build_layout(key: str, spec: dict[str, Any]) -> dict[str, Any]:
    """Return the layout: a header with the navigation, the page, a footer."""
    t = Tree(f"{key}-layout")
    navigation = t.node(
        "navigation",
        children=[
            t.node(
                "link",
                {"href": f"#{section_id(key, 'features')}", "content": "Services"},
            ),
            t.node(
                "link", {"href": f"#{section_id(key, 'about')}", "content": "About"}
            ),
            t.node(
                "link",
                {
                    "href": f"#{section_id(key, 'contact')}",
                    "content": "Contact",
                    "variant": "button",
                },
                style={"effects": ["glow"]},
            ),
        ],
    )
    header = t.node(
        "header",
        children=[
            t.node(
                "container",
                children=[
                    t.node(
                        "cluster",
                        {"variant": "spread"},
                        children=[
                            t.node(
                                "strong",
                                {"content": spec["name"], "no_translate": True},
                            ),
                            navigation,
                        ],
                    ),
                ],
            )
        ],
    )
    main = t.node("main", children=[t.node("empty", {"layout-content": True})])
    footer = t.node(
        "footer",
        children=[
            t.node(
                "container",
                children=[
                    t.node(
                        "cluster",
                        {"variant": "spread"},
                        children=[
                            t.node(
                                "paragraph",
                                {"content": f"© 2026 {spec['name']}. Built with MCMS."},
                            ),
                            t.node(
                                "navigation",
                                children=[
                                    t.node(
                                        "link",
                                        {
                                            "href": "/sitemap.xml",
                                            "content": "Sitemap",
                                            "variant": "subtle",
                                        },
                                    ),
                                    t.node(
                                        "link",
                                        {
                                            "href": "#top",
                                            "content": "Back to top",
                                            "variant": "subtle",
                                        },
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            )
        ],
    )
    return {"version": 1, "tree": t.node("empty", children=[header, main, footer])}


def build_page(key: str, spec: dict[str, Any]) -> dict[str, Any]:
    """Return the home page."""
    t = Tree(f"{key}-home")
    a = spec["animations"]
    card_style = {"effects": spec["card_effects"]}

    def section(
        name: str, values: dict[str, Any], children: list[Any]
    ) -> dict[str, Any]:
        node = t.node("section", values, children)
        node["id"] = node["values"]["id"] = section_id(key, name)
        return node

    hero = section(
        "hero",
        {"variant": "hero"},
        [
            t.node(
                "container",
                {"variant": "narrow"},
                [
                    t.node(
                        "cluster",
                        {"variant": "center", **motion(a["hero"], "load")},
                        [
                            t.node(
                                "badge",
                                {"content": spec["tagline"], "variant": "accent"},
                            ),
                        ],
                    ),
                    t.node(
                        "heading",
                        {
                            "level": 1,
                            "content": spec["hero"],
                            **motion(a["hero"], "load", 100),
                        },
                    ),
                    t.node(
                        "paragraph",
                        {
                            "content": spec["lead"],
                            "variant": "lead",
                            **motion(a["hero"], "load", 200),
                        },
                    ),
                    t.node(
                        "cluster",
                        {"variant": "center", **motion(a["hero"], "load", 300)},
                        [
                            t.node(
                                "link",
                                {
                                    "href": f"#{section_id(key, 'contact')}",
                                    "content": "Get in touch",
                                    "variant": "button",
                                },
                                style={"effects": ["glow"]},
                            ),
                            t.node(
                                "button",
                                {
                                    "content": "Learn more",
                                    "type": "button",
                                    "variant": "secondary",
                                },
                            ),
                        ],
                    ),
                ],
            )
        ],
    )
    if key == "minimal":
        # Minimal sets its hero flush left: so are its clusters.
        for index in (0, 3):
            hero["children"][0]["children"][index]["values"].pop("variant")

    features = section(
        "features",
        {},
        [
            t.node(
                "container",
                {},
                [
                    t.node(
                        "heading",
                        {"level": 2, "content": "What we do", **motion(a["card"])},
                    ),
                    t.node(
                        "paragraph",
                        {
                            "content": "Three things, done properly.",
                            "variant": "muted",
                            **motion(a["card"], delay=100),
                        },
                    ),
                    t.node(
                        "grid",
                        {},
                        [
                            t.node(
                                "article",
                                {
                                    "variant": "card",
                                    **motion(a["card"], delay=120 * index),
                                },
                                [
                                    t.node(
                                        "badge",
                                        {"content": f"0{index + 1}", "variant": badge},
                                    ),
                                    t.node("heading", {"level": 3, "content": title}),
                                    t.node("paragraph", {"content": text}),
                                ],
                                style=card_style,
                            )
                            for index, ((title, text), badge) in enumerate(
                                zip(
                                    spec["features"],
                                    ("accent", "success", "warning"),
                                    strict=True,
                                )
                            )
                        ],
                    ),
                ],
            )
        ],
    )

    about_title, about_text = spec["about"]
    about = section(
        "about",
        {"variant": "alt"},
        [
            t.node(
                "container",
                {},
                [
                    t.node(
                        "row",
                        {},
                        [
                            t.node(
                                "column",
                                motion(a["left"]),
                                [
                                    t.node(
                                        "heading", {"level": 2, "content": about_title}
                                    ),
                                    t.node(
                                        "paragraph",
                                        {"content": about_text, "variant": "lead"},
                                    ),
                                ],
                            ),
                            t.node(
                                "column",
                                motion(a["right"], delay=150),
                                [
                                    t.node(
                                        "grid",
                                        {},
                                        [
                                            t.node(
                                                "article",
                                                {"variant": "card"},
                                                [
                                                    t.node(
                                                        "heading",
                                                        {"level": 3, "content": figure},
                                                    ),
                                                    t.node(
                                                        "paragraph",
                                                        {
                                                            "content": label,
                                                            "variant": "muted",
                                                        },
                                                    ),
                                                ],
                                            )
                                            for figure, label in spec["stats"]
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            )
        ],
    )

    quote = section(
        "quote",
        {},
        [
            t.node(
                "container",
                {"variant": "narrow"},
                [
                    t.node(
                        "blockquote", {"content": spec["quote"], **motion(a["quote"])}
                    ),
                    t.node(
                        "paragraph",
                        {
                            "content": f"— {spec['quote_by']}",
                            "variant": "muted",
                            **motion(a["quote"], delay=150),
                        },
                    ),
                ],
            )
        ],
    )

    cta_title, cta_text = spec["cta"]
    contact = section(
        "contact",
        {"variant": "inverse"},
        [
            t.node(
                "container",
                {"variant": "narrow", **motion(a["cta"])},
                [
                    t.node("heading", {"level": 2, "content": cta_title}),
                    t.node("paragraph", {"content": cta_text}),
                    t.node(
                        "cluster",
                        {},
                        [
                            t.node(
                                "link",
                                {
                                    "href": "mailto:hello@example.com",
                                    "content": "Email us",
                                    "variant": "button",
                                },
                                style={"effects": ["glow"]},
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )
    return {
        "version": 1,
        "tree": t.node("empty", children=[hero, features, about, quote, contact]),
    }


def build() -> None:
    """Write every bundle."""
    default = json.loads(DEFAULT_THEME.read_text(encoding="utf-8"))
    for key, spec in THEMES.items():
        folder = OUT / f"baseline-{key}"
        (folder / "layouts").mkdir(parents=True, exist_ok=True)
        (folder / "pages").mkdir(parents=True, exist_ok=True)
        manifest = {
            "identifier": f"baseline-{key}",
            "name": f"{spec['name']} (baseline theme)",
            "description": spec["description"],
            "theme": "theme.json",
            "layouts": [
                {"identifier": "main", "name": "Main", "file": "layouts/main.json"}
            ],
            "pages": [
                {
                    "identifier": "home",
                    "title": "Home",
                    "slug": "home",
                    "path": "/",
                    "layout": "main",
                    "file": "pages/home.json",
                    "publish": True,
                }
            ],
        }
        files = {
            "manifest.json": manifest,
            "theme.json": build_theme(key, spec, default),
            "layouts/main.json": build_layout(key, spec),
            "pages/home.json": build_page(key, spec),
        }
        for name, data in files.items():
            (folder / name).write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        print("built", folder.name)


if __name__ == "__main__":
    build()
