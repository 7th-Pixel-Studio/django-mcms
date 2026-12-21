"""
django-mcms: a component-based website CMS for Django, by 7th Pixel Studio.

The framework is split into sub-packages, each a Django app:

* ``mcms.core``       shared registries, settings, events and exceptions
* ``mcms.content``    field definitions layered on Django models
* ``mcms.design``     themes, design tokens and the CSS compiler
* ``mcms.components`` the component library
* ``mcms.data``       data sources and data-binding expressions
* ``mcms.render``     the render tree and HTML renderer
* ``mcms.templates``  reusable section templates
* ``mcms.layouts``    shared page layouts
* ``mcms.pages``      pages and their versions
* ``mcms.files``      media files and storage
* ``mcms.plugins``    declarative plugins
* ``mcms.editor``     the visual editor

See DEVELOPMENT.md in the repository for how the sub-packages fit together.
"""

from __future__ import annotations

__all__ = ["__version__"]

#: The installed version of django-mcms. Kept in step with pyproject.toml.
__version__: str = "0.3.0"
