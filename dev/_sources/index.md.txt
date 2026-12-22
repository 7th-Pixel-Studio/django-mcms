# django-mcms

django-mcms is a component-based website CMS for Django, by 7th Pixel
Studio: pages, layouts and themes are designed in a visual editor, while
your data stays in ordinary Django models.

## Using django-mcms

Build sites with MCMS: start with
[Getting started](Guides/01-Getting-started.md), then the other
[guides](Guides/README.md). Look up settings, URLs, commands and extension
points in the [API reference](API/README.md). What changed in each version
is in the [changelog](changelog.md).

## Building django-mcms

How MCMS is made: the [overview](README.md), the
[architecture](Architecture/README.md) and its
[decisions](Architecture/Architecture-Decision-Records/README.md),
[how it works](Architecture/05-How-MCMS-works.md) in diagrams, and one page
per [package](Packages/README.md). Working on MCMS itself (setting up,
conventions, checks, the milestones and releasing) starts with
[Developing django-mcms](development.md).

```{toctree}
:hidden:
:caption: Using django-mcms
:maxdepth: 2

Guides/README
Guides/01-Getting-started
Guides/02-Editing-pages
Guides/03-Themes
Guides/04-Showing-your-data
Guides/05-Adding-components
Guides/06-Plugins
Guides/07-Several-sites
Guides/08-Deploying
Guides/09-Access-and-members
API/README
API/settings
API/urls
API/python
API/commands
API/frontend
API/codes
changelog
```

```{toctree}
:hidden:
:caption: Building django-mcms
:maxdepth: 2

README
Architecture/README
Architecture/01-Vision
Architecture/02-Principles
Architecture/03-Repository-Structure
Architecture/04-Package-Architecture
Architecture/05-How-MCMS-works
Architecture/Architecture-Decision-Records/README
Packages/README
Glossary
development
```

```{toctree}
:hidden:
:caption: Decisions
:glob:

Architecture/Architecture-Decision-Records/ADR-*
```

```{toctree}
:hidden:
:caption: Packages

Packages/core
Packages/content
Packages/data
Packages/design
Packages/sites
Packages/files
Packages/components
Packages/render
Packages/templates
Packages/layouts
Packages/pages
Packages/plugins
Packages/sections
Packages/menus
Packages/runtime
Packages/editor
Packages/seeds
Packages/themestore
```
