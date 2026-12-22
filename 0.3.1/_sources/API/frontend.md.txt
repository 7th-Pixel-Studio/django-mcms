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
| `class` (more) | `effect-<name>` for each of the element's effects; `mcms-motion` with an animation |
| `data-mcms-motion` | With an animation: when it plays, `in-view`, `load` or `loop` |
| `data-mcms-plugin`, `data-mcms-plugin-options` | The element's `plugin` and `plugin_options` fields, when set: the hooks plugin scripts look for (see [Plugin hooks](#plugin-hooks)) |
| `data-mcms-access`, `data-mcms-access-groups` | **Editor canvas only**: the element's access rule, for **Preview as**. Visitors' pages never carry them, and never contain elements a visitor may not see |
| `style` | Only when the element has its own style in the editor with properties only (compiled from the theme's tokens) |
| others | The component's attribute fields (`href`, `src`, `alt`…), HTML-escaped |

Text and attribute values are always escaped; URL attributes never carry
`javascript:`, `vbscript:` or (except images) `data:` URLs.

An element whose own style has states (`:hover`) or responsive rules gets no
`style` attribute: its whole style is compiled to rules for its id
(`#<id>:hover { … }`, `@media (min-width: 48rem) { #<id> { … } }`), written in
one `<style data-mcms-element-styles>` element after the page's HTML. An id
rule outranks the theme's class rules, as the attribute does.

An element's animation is written as CSS custom properties in its `style`
attribute (`--mcms-motion-name`, `--mcms-motion-duration`,
`--mcms-motion-delay`); the theme's CSS plays it. The bundled `mcms_motion`
plugin adds `mcms-motion-ready` to `<html>` and `mcms-in-view` to each
`in-view` element as it comes into view; until then such elements have
`opacity: 0`. Scripts that add elements later can add `mcms-in-view`
themselves.

### Images

An `<img>` whose `src` is a file of the library (its URL starts with
`MCMS_FILES_BASE_URL`) also gets what the library knows of the file. What
the element sets itself is kept.

| Attribute | Value |
| --- | --- |
| `srcset`, `sizes` | With Pillow: the smaller copies and the original (`… 480w, … 800w, … 1300w`), and `sizes="auto, 100vw"`: a lazy image is sized from its layout, others from the screen's width |
| `width`, `height` | The image's size in pixels, when known. With the base CSS (`height: auto`) they only reserve its shape while it loads |
| `alt` | The file's alt text, when the element's own is empty |
| `style` | `--mcms-focal: 30% 70%;` when the file's focal point is not the centre |

The base CSS sets `object-position: var(--mcms-focal, 50% 50%)` on images,
so an image cropped with `object-fit: cover` keeps its focal point in view.
A theme or element style that sets `object-position` itself wins.

### Menus

A `menu` element is written as a `nav` with the menu's links as nested
lists (see [mcms.menus](../Packages/menus.md)):

```html
<nav id="…" class="menu" aria-label="Main menu">
  <button type="button" class="menu__toggle" aria-expanded="false" aria-controls="…-list">Menu</button>
  <ul class="menu__list" id="…-list">
    <li class="menu__item menu__item--has-children menu__item--current-parent">
      <a class="menu__link" href="/services/">Services</a>
      <button type="button" class="menu__expand" aria-expanded="false" aria-controls="…-1" aria-label="Services: more links"></button>
      <ul class="menu__submenu" id="…-1">
        <li class="menu__item"><a class="menu__link" href="/services/web/" aria-current="page">Web</a></li>
      </ul>
    </li>
  </ul>
</nav>
```

The bundled `mcms_menu` plugin adds `mcms-menu-ready` to `<html>` and opens
and closes lists with their buttons (adding `is-open` and setting
`aria-expanded`); choosing a link closes the menu. On narrow screens the
open list is a fixed panel whose top is the button's bottom, set by the
plugin as `--mcms-menu-top` on the list. Scripts that change a menu can do
the same.

Every theme's CSS starts with a small document base (`box-sizing`, no body
margin, heading sizes from the `font.size-*` tokens, pictures that fit, the
images' focal point, and `[hidden]` elements hidden even when the theme
gives their component a `display`; since 0.3.1), then the menu rules (a column on narrow screens, a row
with drop-downs from the theme's `md` breakpoint), and
ends with the motion rules, including `prefers-reduced-motion`. The theme's
`body` style also applies to `<body>`.

The theme's CSS is an inline `<style>` element, and an element's own style
an inline `style` attribute or rules in that `<style>` element. A
Content-Security-Policy must therefore allow inline styles
(`style-src 'self' 'unsafe-inline'`).

## Plugin scripts

Public scripts are loaded with `defer` at the end of `<body>`, in
dependency order, on every page while the plugin is on. They see only the
page's HTML: find the elements your templates create by their plugin hook.

### Plugin hooks

Every element has two optional fields for plugins: `plugin`, rendered as
`data-mcms-plugin`, and `plugin_options`, rendered as
`data-mcms-plugin-options`. A plugin's template sets `plugin` to the
plugin's identifier (or `<plugin>:<part>` for parts of a larger whole), and
its script finds those elements:

```js
document.querySelectorAll('[data-mcms-plugin="countdown"]').forEach((element) => {
  const options = element.dataset.mcmsPluginOptions || "";
  // ...
});
```

Both values are text, at most 100 and 1000 characters, escaped like every
attribute. Editors can change them in the element's properties, so a
script must accept any value: read only what it understands and ignore the
rest. Style plugin elements through the same attribute
(`[data-mcms-plugin="countdown"]`) or the component's class.

Elements without a value get no attribute. The hooks need MCMS 0.3.0 or
later.

When plugins have settings, the page also has their values for its site,
before the plugins' scripts:

| What | Contents |
| --- | --- |
| `<script type="application/json" id="mcms-plugin-settings">` | `{plugin: {setting: value}}` |
| `window.MCMS.pluginSettings(identifier)` | A copy of one plugin's values (`{}` for none); from `static/mcms/plugin_settings.js` |
| `:root { --plugin-<plugin>-<setting>: … }` | Colour and number settings, in the page's `<style>` |

The values are public: anyone can read them in the page.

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
