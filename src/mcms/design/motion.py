"""
Motion: element animations, effect classes and reduced motion (M8).

A theme declares keyframe **animations**; an element chooses one in its
Animation settings (the ``motion`` fields, :mod:`mcms.components.global_fields`)
with a trigger, a duration and a delay. The renderer writes::

    <div class="card mcms-motion" data-mcms-motion="in-view"
         style="--mcms-motion-name: fade-up; --mcms-motion-delay: 150ms">

and the theme's CSS (:data:`MOTION_CSS`, compiled into every theme) plays
the animation. Triggers:

* ``load``: plays as soon as the page shows;
* ``in-view``: plays when the element is scrolled into view. The bundled
  ``mcms_motion`` plugin watches the elements; without it (or without
  JavaScript) the animation plays on load, so nothing stays hidden;
* ``loop``: repeats for as long as the page is open.

Visitors who ask their system for reduced motion get no movement: every
animation and transition finishes at once (also the theme's own).

A theme's **effects** are named styles compiled to ``.effect-<name>``;
elements list them in their style's ``effects``, and theme styles that list
them get them merged in.
"""

from __future__ import annotations

import re
from typing import Final

#: The element's animation trigger values, in the order the editor offers them.
MOTION_TRIGGERS: Final[tuple[str, ...]] = ("in-view", "load", "loop")

#: The trigger used when none is chosen.
DEFAULT_TRIGGER: Final[str] = "in-view"

#: A duration or delay an element may set: a number with ``ms`` or ``s``.
MOTION_DURATION: Final[re.Pattern[str]] = re.compile(r"\d{1,5}(?:\.\d{1,3})?(?:ms|s)")

#: Animation and effect names (the checker's identifier rule).
MOTION_NAME: Final[re.Pattern[str]] = re.compile(r"[a-z0-9][a-z0-9-]*")

#: Class of an element with an animation.
MOTION_CLASS: Final[str] = "mcms-motion"
#: Attribute holding the element's trigger.
MOTION_ATTRIBUTE: Final[str] = "data-mcms-motion"


def effect_class(name: str) -> str:
    """Return the class of effect ``name``: ``effect-<name>``."""
    return f"effect-{name}"


#: Written before the theme's styles (which win over it): sizes include
#: padding and borders, the page has no margin, headings follow the theme's
#: type scale by level, pictures fit their space, and links to a part of the
#: page scroll smoothly unless reduced motion is asked for. One rule wins
#: over the theme: an element with the ``hidden`` attribute stays hidden even
#: when the theme gives its component a ``display`` (scripts hide elements
#: that way); ``hidden="until-found"`` keeps the browser's own behaviour.
BASE_CSS: Final[str] = """*, *::before, *::after {
    box-sizing: border-box;
}
[hidden]:not([hidden="until-found"]) {
    display: none !important;
}
body {
    margin: 0;
}
h1 {
    font-size: var(--font-size-3xl);
}
h2 {
    font-size: var(--font-size-2xl);
}
h3 {
    font-size: var(--font-size-xl);
}
h4 {
    font-size: var(--font-size-lg);
}
h5, h6 {
    font-size: var(--font-size-base);
}
img, video {
    max-width: 100%;
    height: auto;
}
img {
    object-position: var(--mcms-focal, 50% 50%);
}
@media (prefers-reduced-motion: no-preference) {
    html {
        scroll-behavior: smooth;
    }
}"""

#: Written after the theme's animations. ``mcms-motion-ready`` is set on
#: ``<html>`` by the ``mcms_motion`` plugin once it watches the elements.
MOTION_CSS: Final[str] = """.mcms-motion {
    animation-name: var(--mcms-motion-name, none);
    animation-duration: var(--mcms-motion-duration, var(--motion-duration-entrance, 600ms));
    animation-delay: var(--mcms-motion-delay, 0s);
    animation-timing-function: var(--motion-easing-entrance, cubic-bezier(0.2, 0.7, 0.2, 1));
    animation-fill-mode: both;
}
.mcms-motion[data-mcms-motion="loop"] {
    animation-iteration-count: infinite;
    animation-fill-mode: none;
}
.mcms-motion-ready .mcms-motion[data-mcms-motion="in-view"]:not(.mcms-in-view) {
    animation-name: none;
    opacity: 0;
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 1ms !important;
        animation-delay: 0s !important;
        animation-iteration-count: 1 !important;
        transition-duration: 1ms !important;
        transition-delay: 0s !important;
        scroll-behavior: auto !important;
    }
    .mcms-motion-ready .mcms-motion[data-mcms-motion="in-view"]:not(.mcms-in-view) {
        opacity: 1;
    }
}"""
