# Pages and scripts

## The page template

Every public page is rendered with the Django template `mcms/page.html`.
To change the document around the page (add a favicon, analytics, a font
link), put your own `mcms/page.html` in a template folder that comes before
the app templates (`TEMPLATES[0]["DIRS"]`), or extend the original and
fill its `head` block:

```django
{% extends "mcms/page.html" %}
{% block head %}<link rel="icon" href="/static/favicon.svg">{% endblock %}
```

Context:

| Variable | Contents |
| --- | --- |
| `language` | The page's language, or `LANGUAGE_CODE` |
| `title` | The full title (`MCMS_PAGE_TITLE`) |
| `description` | The page's description (may be empty) |
| `noindex` | Whether the page asks not to be indexed |
| `canonical_url` | The absolute URL of the page |
| `css` | The theme's CSS (already safe for a `<style>` element) |
| `styles` | `<link>` tags of the plugins' styles |
| `body` | The rendered page (escaped by the renderer) |
| `scripts` | `<script defer>` tags of the plugins' scripts |
| `page` | The `Page` |
| `site` | The `Site` |

If you replace the template, keep `styles`, `css`, `body` and `scripts`:
without them the theme or the plugins stop working.

## The HTML MCMS renders

Each element of a page is one HTML element:

| Attribute | Value |
| --- | --- |
| `id` | The element's id (stable, so links like `#pricing` keep working) |
| `class` | The component's identifier, plus `<identifier>--<variant>` for a variant: `button button--secondary` |
| `translate="no"` | When the element's `no_translate` property is ticked |
| `style` | Only when the element has its own style in the editor with properties only (compiled from the theme's tokens) |
| others | The component's attribute fields (`href`, `src`, `alt`…), HTML-escaped |

Text and attribute values are always escaped; URL attributes never carry
`javascript:`, `vbscript:` or (except images) `data:` URLs.

An element whose own style has states (`:hover`) or responsive rules gets no
`style` attribute: its whole style is compiled to rules for its id
(`#<id>:hover { … }`, `@media (min-width: 48rem) { #<id> { … } }`), written in
one `<style data-mcms-element-styles>` element after the page's HTML. An id
rule outranks the theme's class rules, as the attribute does.

The theme's CSS is an inline `<style>` element, and an element's own style
an inline `style` attribute or rules in that `<style>` element. A
Content-Security-Policy must therefore allow inline styles
(`style-src 'self' 'unsafe-inline'`).

## Plugin scripts

Public scripts are loaded with `defer` at the end of `<body>`, in
dependency order, on every page while the plugin is on. They see only the
page's HTML: use classes and `data-` attributes of the elements your
templates create.

Editor scripts are loaded with `defer` after the editor's own modules. They
can use:

| Global | Contents |
| --- | --- |
| `window.MCMS_EDITOR` | The page or layout editor's data: `nodes`, `childrenMapping`, `parentMapping`, `rootNode`, `componentRegister`, `templates`, `selectedLayout` |
| `window.MCMS_THEME_EDITOR` | The theme editor's data, in the theme editor |
| `window.ObjectEditor` | The editor's JSON object editor widget |
| `window.MCMSEventConsole` | Shows events in the editor's event console |

These globals are for reading and for small additions; changing the
editor's data directly bypasses the save queue and undo.
