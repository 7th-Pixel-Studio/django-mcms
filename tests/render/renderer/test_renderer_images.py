"""
Library images (M12a): an ``<img>`` whose ``src`` is a file of the library
gets its smaller copies (``srcset``, ``sizes``), its size, the file's alt
text when it has none of its own, and its focal point.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import Mock

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.files.images import ImageDetails
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

DETAILS = ImageDetails(
    srcset="/media/r/480w.webp 480w, /media/a.jpg 1300w",
    sizes="auto, 100vw",
    width=1300,
    height=650,
    alt_text='A "red" square',
    focal_x=30,
    focal_y=70,
)


class _Library:
    """Knows one image, /media/a.jpg; counts the lookups."""

    def __init__(self, details: ImageDetails | None = DETAILS) -> None:
        self.details = details
        self.lookups: list[str] = []

    def image_for_url(self, url: str, /) -> ImageDetails | None:
        self.lookups.append(url)
        return self.details if url == "/media/a.jpg" else None


def _render(*images: dict[str, Any], library: Any = None) -> str:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    tree = RenderTree(root=RenderNode("container"))
    for values in images:
        tree.add_child(tree.root_id, RenderNode("image", values))
    renderer = Renderer(registry, Mock(), image_lookup=library)
    return renderer.render(tree, None, mode=RenderMode.STRICT)


def test_a_library_image_gets_its_copies_size_alt_text_and_focal_point() -> None:
    html = _render({"src": "/media/a.jpg", "alt": ""}, library=_Library())

    assert 'srcset="/media/r/480w.webp 480w, /media/a.jpg 1300w"' in html
    assert 'sizes="auto, 100vw"' in html
    assert 'width="1300"' in html
    assert 'height="650"' in html
    assert 'alt="A &quot;red&quot; square"' in html
    assert 'style="--mcms-focal: 30% 70%;"' in html


def test_the_element_s_own_alt_text_is_kept() -> None:
    html = _render({"src": "/media/a.jpg", "alt": "Our shop"}, library=_Library())

    assert 'alt="Our shop"' in html
    assert "red" not in html.split("srcset")[0]


def test_other_images_are_written_as_they_are() -> None:
    html = _render({"src": "/static/logo.png", "alt": "Logo"}, library=_Library())

    assert "srcset" not in html
    assert "width=" not in html
    assert "--mcms-focal" not in html


def test_without_a_library_images_are_written_as_they_are() -> None:
    html = _render({"src": "/media/a.jpg", "alt": ""})

    assert "srcset" not in html
    assert 'alt=""' in html


def test_an_image_without_copies_still_gets_its_size() -> None:
    details = ImageDetails("", "", 640, 480, "", 50, 50)

    html = _render({"src": "/media/a.jpg", "alt": "x"}, library=_Library(details))

    assert "srcset" not in html
    assert 'width="640" height="480"' in html
    assert "--mcms-focal" not in html


def test_each_image_is_looked_up_once_per_render() -> None:
    library = _Library()

    _render(
        {"src": "/media/a.jpg", "alt": ""},
        {"src": "/media/a.jpg", "alt": ""},
        library=library,
    )

    assert library.lookups == ["/media/a.jpg"]


def test_a_failing_lookup_leaves_the_image_as_it_is() -> None:
    library = Mock()
    library.image_for_url.side_effect = RuntimeError("database down")

    html = _render({"src": "/media/a.jpg", "alt": "x"}, library=library)

    assert 'src="/media/a.jpg"' in html
    assert "srcset" not in html
