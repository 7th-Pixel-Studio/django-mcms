"""
Site search: a search box for any page (a header, say) and the results list
for the search page.

The box is a GET form: submitting it loads ``/search/?q=<words>``. The
results page holds an element whose data context has Type *Search*: MCMS
finds the site's published pages matching its Source (``--query.q--``, the
``q`` of the address) and repeats the element once per page found, with
``title``, ``path``, ``description`` and ``excerpt`` (see
:mod:`mcms.pages.search`).
"""

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind

#: The search page's path the box sends to.
SEARCH_PATH = "/search/"
#: The address parameter holding the search words.
SEARCH_PARAMETER = "q"


def create_search_box() -> TemplateDefinition:
    """A search field and button that open the search page with the words."""
    form = RenderNode(
        "form", {"action": SEARCH_PATH, "method": "get", "name": "search"}
    )
    tree = RenderTree(root=form)
    label = RenderNode("label", {"content": "Search"})
    tree.add_child(form.id, label)
    tree.add_child(
        label.id,
        RenderNode(
            "input",
            {
                "type": "search",
                "name": SEARCH_PARAMETER,
                "placeholder": "Search this site",
                "required": True,
            },
        ),
    )
    tree.add_child(
        form.id, RenderNode("button", {"type": "submit", "content": "Search"})
    )
    return TemplateDefinition(
        identifier="search-box",
        name="Search Box",
        kind=TemplateKind.COMPONENT,
        description=(
            f"A search field that opens {SEARCH_PATH}?{SEARCH_PARAMETER}=… ; put "
            "the Search Results template on that page."
        ),
        tree=tree,
    )


def create_search_results() -> TemplateDefinition:
    """The results of the search in the address (``?q=``), one card per page."""
    section = RenderNode("section")
    tree = RenderTree(root=section)
    tree.add_child(
        section.id,
        RenderNode("heading", {"level": 1, "content": "Search results"}),
    )
    result = RenderNode("article")
    result.data_context = DataContext(
        type=DataContextType.SEARCH,
        source=f"--query.{SEARCH_PARAMETER}--",
        context="result",
        query={"limit": 20},
    )
    tree.add_child(section.id, result)
    heading = RenderNode("heading", {"level": 2, "content": ""})
    tree.add_child(result.id, heading)
    tree.add_child(
        heading.id,
        RenderNode("link", {"href": "--result.path--", "content": "--result.title--"}),
    )
    tree.add_child(
        result.id, RenderNode("paragraph", {"content": "--result.excerpt--"})
    )
    return TemplateDefinition(
        identifier="search-results",
        name="Search Results",
        kind=TemplateKind.SECTION,
        description=(
            f"For the page at {SEARCH_PATH}: lists the published pages matching "
            f"the words in ?{SEARCH_PARAMETER}= (a Search data context)."
        ),
        tree=tree,
    )
