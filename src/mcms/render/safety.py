"""
Refusing URLs that would run code.

An attribute that holds a URL (``href``, ``src``, a form's ``action``…) can
run script when its value uses the ``javascript:`` or ``vbscript:`` scheme,
and a ``data:`` URL can carry a whole HTML document. Such values can come
from an editor or from data (``--post.website--``), so the renderer checks
every URL attribute after data is resolved and leaves unsafe ones out.
"""

from __future__ import annotations

from typing import Final

#: Attributes whose value is a URL.
URL_ATTRIBUTES: Final = frozenset(
    {"href", "src", "action", "formaction", "poster", "cite", "data", "srcset"}
)

#: Schemes that run code (or, for ``data:``, can contain a document).
UNSAFE_SCHEMES: Final = ("javascript:", "vbscript:", "data:")

#: ``data:`` URLs allowed where an image is loaded (``src``, ``poster``).
SAFE_DATA_PREFIX: Final = "data:image/"

#: Attributes where ``data:image/…`` is allowed.
IMAGE_ATTRIBUTES: Final = frozenset({"src", "poster", "srcset"})


def _normalise(value: str) -> str:
    """
    Return ``value`` as a browser reads its scheme.

    Browsers ignore ASCII whitespace and control characters inside a scheme
    (``java\\tscript:`` still runs) and treat schemes case-insensitively.
    """
    return "".join(character for character in value if ord(character) > 0x20).lower()


def is_unsafe_url(attribute: str, value: object) -> bool:
    """Return whether ``value`` must not be written into ``attribute``."""
    if attribute.lower() not in URL_ATTRIBUTES or not isinstance(value, str):
        return False
    normalised = _normalise(value)
    if not normalised.startswith(UNSAFE_SCHEMES):
        return False
    return not (
        attribute.lower() in IMAGE_ATTRIBUTES
        and normalised.startswith(SAFE_DATA_PREFIX)
        and not normalised.startswith("data:image/svg")
    )
