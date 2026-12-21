"""
Every event code MCMS reports, with what it means.

Codes are ``area.problem``. They are stable: editors' tooling and log searches
may rely on them, so a code is never renamed or reused for something else.
Each event also carries a unique ``id`` (the *error id*), which appears in the
server log, so a problem shown in the editor can be found in the logs.
"""

from __future__ import annotations

from enum import StrEnum


class EventCode(StrEnum):
    """Codes for :class:`mcms.core.events.MCMSEvent`."""

    # --- Rendering -------------------------------------------------------
    #: The tree's structure is broken (cycle, missing root, orphan nodes).
    #: The whole page cannot be rendered.
    RENDER_TREE_INVALID = "render.tree_invalid"
    #: A node uses a component that is not registered.
    RENDER_COMPONENT_UNKNOWN = "render.component_unknown"
    #: A node's values do not match its component's fields.
    RENDER_NODE_INVALID = "render.node_invalid"
    #: A node failed to render for another reason; it was left out.
    RENDER_NODE_FAILED = "render.node_failed"
    #: A node's style could not be compiled; it was rendered without it.
    RENDER_STYLE_FAILED = "render.style_failed"
    #: An element's animation or effect is unknown or not valid; it was left out.
    RENDER_MOTION_IGNORED = "render.motion_ignored"
    #: An element's access rule is not valid; the element was hidden.
    RENDER_ACCESS_INVALID = "render.access_invalid"
    #: A shared section element names no section, or one the site has not
    #: published; nothing was shown in its place.
    RENDER_SECTION_MISSING = "render.section_missing"
    #: A shared section holds another shared section element; it was left out.
    RENDER_SECTION_NESTED = "render.section_nested"
    #: A menu element names no menu, or one the site does not have; nothing
    #: was shown in its place.
    RENDER_MENU_MISSING = "render.menu_missing"
    #: A data expression in an attribute could not be resolved.
    RENDER_ATTRIBUTE_UNRESOLVED = "render.attribute_unresolved"
    #: A URL attribute would run code (``javascript:`` and the like); it was
    #: left out.
    RENDER_ATTRIBUTE_UNSAFE = "render.attribute_unsafe"
    #: A data expression in content could not be resolved.
    RENDER_CONTENT_UNRESOLVED = "render.content_unresolved"
    #: A node's data context (query) failed; the node used its parent's data.
    RENDER_DATA_CONTEXT_FAILED = "render.data_context_failed"

    # --- Editor requests ---------------------------------------------------
    #: The request body was not a JSON object.
    EDITOR_REQUEST_INVALID = "editor.request_invalid"
    #: The page, layout or theme does not exist.
    EDITOR_NOT_FOUND = "editor.not_found"
    #: The user may not edit this content.
    EDITOR_FORBIDDEN = "editor.forbidden"
    #: The operation would make the content invalid; nothing was saved.
    EDITOR_OPERATION_INVALID = "editor.operation_invalid"
    #: The operation succeeded and was saved.
    EDITOR_OPERATION_SUCCEEDED = "editor.operation_succeeded"
    #: An unexpected error; nothing was saved. See the server log.
    EDITOR_INTERNAL_ERROR = "editor.internal_error"
    #: The page's layout could not be shown around it on the editor canvas
    #: (it no longer exists, or has no content node); the page is shown alone.
    EDITOR_LAYOUT_UNUSABLE = "editor.layout_unusable"
    #: The site's 404 page (Site settings) is not published at its path, or
    #: failed to render; MCMS's default "Page not found" page was shown.
    NOT_FOUND_PAGE_UNUSABLE = "render.not_found_page_unusable"
    #: A page's layout could not be put around it (it has no content node, or
    #: joining failed); the page was rendered without the layout.
    RENDER_LAYOUT_UNUSABLE = "render.layout_unusable"
    #: A data context's query has keys MCMS's queries do not use (kept for a
    #: project's own resolver); they were ignored. Shown in the editor only.
    RENDER_QUERY_KEYS_IGNORED = "render.query_keys_ignored"

    # --- Forms ---------------------------------------------------------------
    #: A form handler raised an error; the visitor saw a generic failure.
    FORM_HANDLER_FAILED = "form.handler_failed"
    #: A submission was accepted but the notification e-mail failed.
    FORM_NOTIFICATION_FAILED = "form.notification_failed"
    #: A visitor sent more submissions than ``MCMS_FORMS_RATE_LIMIT`` allows.
    FORM_RATE_LIMITED = "form.rate_limited"
