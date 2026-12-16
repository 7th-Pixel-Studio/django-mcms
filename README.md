# django-mcms

A component-based website CMS for Django, by 7th Pixel Studio.

Pages are built from a tree of components in a visual editor, styled by themes made
of shared design tokens, and filled with data from your Django models through simple
`--post.title--` expressions. Developers keep full control of models, migrations
and custom code; MCMS takes care of page design, theming and data binding.

> **Status: alpha.** The project is being overhauled before its first release.
> Progress is tracked in [DEVELOPMENT.md](DEVELOPMENT.md).

## Requirements

- Python 3.13 or newer
- Django 6.0 or newer
- Any database Django supports; Postgres is recommended for production

## Installation

```bash
pip install django-mcms            # or: pip install "django-mcms[postgres]"
```

Then add the MCMS apps to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... Django's own apps ...
    "mcms.core.apps.MCMSCoreConfig",
    "mcms.content.apps.MCMSContentConfig",
    "mcms.design.apps.MCMSDesignConfig",
    "mcms.components.apps.MCMSComponentsConfig",
    "mcms.render.apps.MCMSRenderConfig",
    "mcms.templates.apps.MCMSTemplatesConfig",
    "mcms.pages.apps.MCMSPagesConfig",
    "mcms.files.apps.MCMSFilesConfig",
    "mcms.data.apps.MCMSDataConfig",
    "mcms.editor.apps.MCMSEditorConfig",
    "mcms.plugins.apps.MCMSPluginsConfig",
    "mcms.layouts.apps.MCMSLayoutsConfig",
]
```

Milestone M1 replaces this list with a single `MCMS_APPS` setting and adds a project
scaffold command.

## Trying it out

The repository includes a demo site that runs on SQLite with no setup. See
[DEVELOPMENT.md](DEVELOPMENT.md#quick-start).

## Documentation

- [DEVELOPMENT.md](DEVELOPMENT.md): setting up, conventions, progress
- [docs/](docs/README.md): architecture, design decisions (ADRs) and sub-package pages

## Licence

BSD 3-Clause. See [LICENSE](LICENSE).
