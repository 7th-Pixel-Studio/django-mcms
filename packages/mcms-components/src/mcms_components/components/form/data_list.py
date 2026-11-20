"""
Datalist component.

This module defines the built-in MCMS Datalist component.

The Datalist component represents an HTML ``<datalist>`` element
containing a collection of suggested Option components.

A Datalist does not have a content field because its contents are
represented by child RenderNodes.
"""

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata

# TODO Identify how to use data_list id's properly
DATA_LIST = Component(
    metadata=ComponentMetadata(
        identifier="data_list",
        label="Data List",
        description="A list of suggested options for an input.",
        category="form",
    ),
    html_tag="datalist",
)
