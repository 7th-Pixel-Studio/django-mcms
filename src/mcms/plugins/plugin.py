"""
Plugin implementation for django-mcms

A Plugin represents a set of files (js, css, python, html, json) that add functionality
"""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class MCMSPlugin:
    """
    Represents a plugin.

    This information will be stored in a plugin.json file as is in a zipped folder.
    """

    ## Plugin Metadata
    identifier: str
    name: str
    version: str
    author: str
    description: str

    # Runtime Resources
    templates: list[str] = field(
        default_factory=list
    )  # Files stored in /templates folder => static/mcms/plugins/<plugin_id>/templates
    js: list[str] = field(
        default_factory=list
    )  # Files stored in /js folder => static/mcms/plugins/<plugin_id>/js
    css: list[str] = field(
        default_factory=list
    )  # Files stored in /css folder => static/mcms/plugins/<plugin_id>/css

    # Editor Resources
    editor_js: list[str] = field(
        default_factory=list
    )  # Files stored in /editor/js folder => static/mcms_editor/plugins/<plugin_id>/js
    editor_css: list[str] = field(
        default_factory=list
    )  # Files stored in /css folder => static/mcms_editor/plugins/<plugin_id>/css

    # Plugin dependencies.
    dependencies: list[str] = field(default_factory=list)
