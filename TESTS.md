# Manual tests

Step-by-step checks in a browser that MCMS works as a person uses it. They
complement the automated tests (`scripts/check.py`): those prove the code
does what it should; these prove that the admin, the editors and the public
site work together, look right, and feel right.

Run them:

- **before every release** (all sections);
- after a change to the editor, the admin or the public pages (the
  sections it touches, plus [Smoke](#0-smoke-test));
- in each supported browser for sections 3 to 6: current **Chrome**,
  **Firefox**, **Safari** and **Edge**.

Each test has steps and the expected result. Tick it when the result is
exactly as described; otherwise write down what happened, with the error id
if one is shown. The last section is a form for recording a run.

Keyboard shortcuts are written for Windows and Linux; on macOS use **Cmd**
instead of **Ctrl**.

---

## Setting up

Use a fresh database, so results do not depend on earlier runs.

```bash
cd mcms-demo
rm -f db.sqlite3
uv run python manage.py migrate
uv run python manage.py createsuperuser          # e.g. "admin"
uv run python manage.py mcms_seed load demo --activate-theme
uv run python manage.py mcms_seed load blog
uv run python manage.py mcms_seed load baseline-business
uv run python manage.py runserver
```

Then, in the admin (<http://localhost:8000/admin/>) as the superuser:

1. **Users › Add user**: create **editor** (password of your choice). On
   the next page tick **Staff status**, add the group **MCMS Editors**,
   save.
2. **Users › Add user**: create **staff** with **Staff status** ticked and
   no groups.
3. **Users › Add user**: create **viewer** with **Staff status** ticked and
   only the permission *mcms_files | file | Can view file*.
4. **MCMS Sites › Site settings**: open (or add) the settings of
   *example.com*, add **editor** to its editors, save.
5. **Destinations › Add destination** three times: *Amboseli*, *Serengeti*,
   *Masai Mara*, each with a summary.

Use a second browser profile (or a private window) for the other users, so
you can stay logged in as the superuser.

---

## 0. Smoke test

A five-minute check that nothing is badly broken.

- [ ] **0.1** Open <http://localhost:8000/demo/>. The Safari demo page shows
  with its theme (colours, fonts) and the three destinations.
- [ ] **0.2** Open <http://localhost:8000/>. The baseline-business home page
  shows.
- [ ] **0.3** Admin › **MCMS Pages › Pages** › **Edit with MCMS** on *Safari
  demo*. The editor opens; the canvas shows the page; the status line is
  empty or says "All changes saved".
- [ ] **0.4** Double-click a heading on the canvas, type a word, press
  Enter. The heading changes; within a few seconds the status says "All
  changes saved".
- [ ] **0.5** Click **Publish**, then reload `/demo/`. The changed heading
  shows.
- [ ] **0.6** The browser's developer console shows no errors in the editor
  or on the public page.

---

## 1. Access and permissions

- [ ] **1.1 Anonymous users.** Log out. Open an editor URL you copied
  earlier (`/admin/editor/pages/<id>/edit/`). You are sent to the admin
  login page; after logging in as the superuser you can open the editor.
- [ ] **1.2 Staff without the group.** Log in as **staff**. The admin shows
  no MCMS sections. Opening the editor URL answers *403 Forbidden*.
- [ ] **1.3 Editors.** Log in as **editor**. The admin shows MCMS Pages,
  MCMS Layouts, MCMS Design and MCMS Files. It does **not** show MCMS
  Plugins or Site settings. The pages list shows the pages of *example.com*,
  and each opens in the editor.
- [ ] **1.4 Editor removed from the site.** As the superuser, remove
  **editor** from the site's editors. As **editor**, reload the pages list:
  it is empty, and the editor URL answers 403. Add **editor** back.
- [ ] **1.5 View-only files.** Log in as **viewer**. **MCMS Files › Files**
  lists files but offers no delete. Select files and try the *Delete
  selected* action (if offered): it is refused with *403* or a message, and
  the files remain.

---

## 2. Pages in the admin

- [ ] **2.1 Add a page.** **MCMS Pages › Pages › Add page**: site
  *example.com*, title *About*, identifier and slug `about`, path `/about/`.
  Save. It appears in the list with an **Edit with MCMS** button.
- [ ] **2.2 Path must start with /.** Edit the page, set the path `about/`,
  save. The form shows "The path must begin with '/'." and nothing is saved.
- [ ] **2.3 Duplicate path.** Add another page with the path `/about/`. The
  form refuses it.
- [ ] **2.4 Path change redirects.** Publish *About* (see 3.20), then
  change its path to `/about-us/`. Open `/about/`: the browser ends at
  `/about-us/`. **MCMS Pages › Redirects** lists `/about/` → `/about-us/`.
- [ ] **2.5 Search engine fields.** Give *About* a description and the
  language `fr`. Publish, open the page and view its source: `<html
  lang="fr">`, a `<meta name="description">` with your text, and a
  canonical link to the page.
- [ ] **2.6 Noindex.** Tick **Noindex**, save. The page source has
  `<meta name="robots" content="noindex">`, and `/sitemap.xml` no longer
  lists it. Untick it again.
- [ ] **2.7 Page title.** The browser tab shows *About | example.com* (or
  the site's name set under **Sites**).

---

## 3. Page editor

Open *About* (or a copy of a demo page) with **Edit with MCMS**.

### Layout of the editor

- [ ] **3.1** The header shows the page title, **Undo** and **Redo**
  (disabled), **?**, **Select Layout**, **Publish** and **Save**. The left
  panel shows **Structure**, the middle the canvas with **Desktop**,
  **Tablet** and **Mobile**, the right panel **Properties** and
  **Components**.
- [ ] **3.2 Viewports.** **Tablet** and **Mobile** narrow the canvas and the
  page reflows; **Desktop** restores it.
- [ ] **3.3 Layout.** Choose the layout `main` in **Select Layout**. The
  canvas shows the page inside the layout's header and footer. Choose
  *None*: the frame goes away.

### Selecting

- [ ] **3.4** Click an element on the canvas. It is outlined; the same node
  is highlighted in **Structure**; **Properties** shows its fields.
- [ ] **3.5 Breadcrumbs.** Above the canvas, the path to the element is
  shown. Clicking a step selects that parent.
- [ ] **3.6** Press **Escape**: the parent is selected.
- [ ] **3.7** Click a node in **Structure**: the canvas outlines it and
  scrolls it into view if needed.

### Adding and changing content

- [ ] **3.8 Add a component.** Select the root container. In
  **Components**, click **Heading**. A heading appears at the end of the
  container, is selected, and the status becomes "All changes saved".
- [ ] **3.9 Add a template.** In **Components**, scroll to **Templates** and
  click **Pricing**. The pricing section appears and is selected.
- [ ] **3.10 Edit a field.** Change the heading's `content` in
  **Properties**. The canvas updates as you type, the cursor stays in the
  field, and the status shows "Unsaved changes", then "Saving…", then "All
  changes saved".
- [ ] **3.11 Choice fields.** Change the heading's `level` from 2 to 3. The
  canvas shows an `h3` (check with the browser's inspector).
- [ ] **3.12 Inline editing.** Double-click a paragraph, change its text,
  press Enter: the text is saved. Double-click again, type, press Escape:
  the old text comes back. Select an element and press **F2**: editing
  starts.
- [ ] **3.13 Invalid value.** Set a link's `href` to `javascript:alert(1)`.
  The status says "Not saved: …" with a message about the URL, and the
  stored value is unchanged (reload the editor to check).
- [ ] **3.14 Variant.** Select a button and change `variant`. The canvas
  shows the other look.
- [ ] **3.15 Own style.** In the element's **Style**, add a property
  `margin-top` with the value `var(--space-xl)`. The value field suggests
  tokens while you type. The canvas shows the extra space.
- [ ] **3.16 Image from the library.** Add an **Image**, click **Select
  image** next to `src`. The file library opens; pick a file (or upload
  one there). The canvas shows the image.

### Moving, copying, deleting

- [ ] **3.17 Move.** Use **↑** / **↓** in **Structure**, then **Alt+↑** /
  **Alt+↓**. The element moves among its siblings on the canvas too.
- [ ] **3.18 Drag.** Drag a node in **Structure** into another container.
  It moves there, and one **Undo** puts it back.
- [ ] **3.19 Duplicate, copy and paste.** **Ctrl+D** duplicates the selected
  element right after it, and selects the copy. **Ctrl+C**, select another
  element, **Ctrl+V**: the copy is pasted after it. Open another page in a
  new tab and **Paste** there: it works across pages.
- [ ] **3.20 Delete.** Press **Delete** (or **×** in Structure). The element
  goes away; **Undo** brings it back.

### Saving, undo, publishing

- [ ] **3.21 Undo and redo.** Make three changes, press **Ctrl+Z** three
  times: each is undone, in order. **Ctrl+Shift+Z** redoes them. The
  buttons are enabled and disabled accordingly.
- [ ] **3.22 Leave warning.** Type in a field and, within two seconds, try
  to close the tab. The browser asks to confirm. After "All changes saved"
  it no longer asks.
- [ ] **3.23 Save failure.** Stop the development server, change a field.
  The status says "Not saved: …" and the leave warning is on. Start the
  server again and change the field once more: it saves.
- [ ] **3.24 Drafts are private.** Change the page without publishing. The
  public page still shows the published version.
- [ ] **3.25 Publish.** Click **Publish**. The public page shows the change
  after a reload.
- [ ] **3.26 Shortcuts dialog.** Press **?** (or the **?** button). The list
  of shortcuts opens; **Close** or Escape closes it.
- [ ] **3.27 Failing data.** Give an element a data context with Type
  *Internal* and the source `nothing`. The editor's event console shows a
  warning with an error id; the canvas still shows the element (without
  data). After publishing, the public page still renders. Set the data
  context's Type back to *None*.

---

## 4. Data on pages

Uses the demo's **destinations** source.

- [ ] **4.1 List.** On a page, add a **Container** with an **Article**
  holding a **Heading** and a **Paragraph**. On the article set **Data
  Context**: Type *Internal*, Source *destinations*, Context *d*. The
  article is drawn once per destination.
- [ ] **4.2 Insert data.** In the heading's `content`, use **Insert data…**
  and choose `--d.title--`; in the paragraph, `--d.summary--`. The canvas
  shows each destination's title and summary.
- [ ] **4.3 Mixed text.** Set the heading to `Visit --d.title--`. Each
  heading reads "Visit Amboseli", and so on.
- [ ] **4.4 Query.** In **Query**, **+ Add property** `limit`, type *Number*,
  value `2`. Two destinations show. Add `order`, type *List*, value
  `["-title"]`: the order reverses. Type `["title",` (invalid): the box is
  outlined in red and the page does not change; finish it as `["title"]`.
- [ ] **4.5 Pagination.** Move the data context to the **Container** (type
  *Internal*, source *destinations*, context *dests*), tick **Pagination**:
  **Key** (`dests`) and **Per Page** appear; set Per Page to `2`. Give the
  article Type *Context*, Source `--dests.items--`, Context *d*. Two
  destinations show. Add the **Page Navigation** template inside the
  container; set its buttons' `data-key` to `dests` and `data-total` to
  `--dests.pagination.pages--`. Publish. On the public page, the next button
  goes to `?dests_page=2` and shows the third destination.
- [ ] **4.6 Pagination survives other edits.** After 4.5, change the
  container's **Context** name and back. Reload the editor: **Pagination**
  is still ticked with your Key and Per Page, and the `limit`/`order` you
  set are still there.
- [ ] **4.7 A page per record.** (The demo allows looking destinations up by
  `title`.) Add a page with the path `/dest/<title>/`.
  Give its container Type *Internal*, Source *destinations*, Context *d*,
  and a query with `lookup` (*Object*: `field` = `title`, `value` =
  `--url.title--`) and `required` (*Boolean*, ticked). Add a heading
  `--d.summary--`. Publish. `/dest/Amboseli/` shows Amboseli's summary;
  `/dest/Nowhere/` answers 404.
- [ ] **4.8 Escaping.** Edit a destination's summary to
  `<b>bold</b><script>alert(1)</script>`. The public page shows the text
  literally; no bold, no alert.
- [ ] **4.9 Unsafe URLs from data.** On the Safari demo page, destinations'
  images come from their `image` field. Set one destination's image to
  `javascript:alert(1)`. On the public page, that image has no `src`
  attribute (inspect it) and nothing runs. Put the image back.

---

## 5. Layouts

- [ ] **5.1** **MCMS Layouts › Layouts** › **Edit with MCMS** on `main`. The
  layout editor opens with the same panels as the page editor. Layouts have
  no drafts: each change is live once saved.
- [ ] **5.2 Content node.** Select the node that holds page content. Its
  `layout-content` property is ticked.
- [ ] **5.3 Shared change.** Change the footer text and wait for "All
  changes saved". Every page using `main` shows the new footer on the
  public site (layouts take effect when saved).
- [ ] **5.4 Copy between layout and page.** Copy an element in the layout
  (**Ctrl+C**) and paste it into a page.

---

## 6. Themes

- [ ] **6.1** **MCMS Design › Themes**: the active theme is marked. Click
  **Clone** on it, give the copy a new identifier and name. The copy is
  listed.
- [ ] **6.2** **Edit with MCMS** on the copy. The left panel lists
  breakpoints, tokens and styles; the preview shows components in the
  theme, with **Desktop**, **Tablet** and **Mobile**.
- [ ] **6.3 Token.** Change `color.accent` to `#C2410C`. The preview's
  buttons and links change at once. The leave warning is on until **Save**.
- [ ] **6.4 Not allowed values.** Set a token to `red; background:
  url(x)`. It is refused with a message; the theme is unchanged.
- [ ] **6.5 Style.** Open the `button` style, change `border-radius` to
  `var(--radius-lg)`; the value field suggests radius tokens first.
- [ ] **6.6 Undo.** **Ctrl+Z** undoes 6.5, then 6.3; **Ctrl+Shift+Z** redoes.
- [ ] **6.7 Save and use.** **Save** (or **Ctrl+S**). In **MCMS Sites › Site
  settings**, choose the copy as the site's theme. Public pages use it.
- [ ] **6.8 Add.** **Add Token** and **Add Style** create new entries that
  can be edited and saved.
- [ ] **6.9** Choose the original theme for the site again.

---

## 7. Files

- [ ] **7.1 Upload.** **MCMS Files › Files › Add**: select three images and a
  PDF at once. All four appear in the grid with previews (the PDF with an
  icon), newest first.
- [ ] **7.2 Refused types.** Upload `test.html`, `script.js` and
  `icon.svg`. Each is refused with a message; nothing is stored.
- [ ] **7.3 Large file.** Upload a file over 20 MB. It is refused with a
  message about the size.
- [ ] **7.4 Search and filters.** Search for part of a file name; filter by
  category *Image*. The grid narrows accordingly.
- [ ] **7.5 Details.** Open a file: name, type, size and URL show; the URL
  opens the file.
- [ ] **7.6 Delete.** As the superuser, select two files and delete them.
  The message says "2 file(s) deleted." and opening their URLs answers 404.
- [ ] **7.7 Picker upload.** In the page editor (3.16), upload an image from
  inside the picker. It is selected and appears in the library.

---

## 8. The public site

- [ ] **8.1 Sitemap.** `/sitemap.xml` lists the published pages of the
  site, without pages with parameters (`/dest/<title>/`) or noindex pages.
- [ ] **8.2 Robots.** `/robots.txt` allows everything and names the
  sitemap.
- [ ] **8.3 Trailing slash.** `/about-us` (no slash) redirects to
  `/about-us/`.
- [ ] **8.4 Not found.** `/does-not-exist/` answers 404.
- [ ] **8.5 Unpublished.** A page that was never published answers 404 to
  a logged-out visitor.
- [ ] **8.6 Do not translate.** Tick an element's `no_translate`, publish.
  The element has `translate="no"`; Chrome's *Translate* leaves its text
  alone.
- [ ] **8.7 Responsive.** Narrow the browser window on a demo page. The
  layout follows the theme's breakpoints without horizontal scrolling.

---

## 9. Search

- [ ] **9.1** Make a page `/search/` with a **Container** whose data context
  is Type *Search*, Source `--query.q--`, Context *r*, holding a **Link**
  with `href` `--r.path--` and content `--r.title--`, and a **Paragraph**
  `--r.excerpt--`. Publish.
- [ ] **9.2** Add to the layout's header a **Form** (method `get`, action
  `/search/`) with a text **Input** named `q` and a submit button. Save.
- [ ] **9.3** Search for a word from the *About* page. The results list
  *About* with an excerpt; the link opens it.
- [ ] **9.4** Search for a word that appears nowhere. No results; no error.

---

## 10. Forms

- [ ] **10.1** Add the **Contact Form** template to a page and publish.
- [ ] **10.2** Fill it in and send. The page reloads with `?form=sent`
  (and the form plugin's thank-you message, if shown).
  **MCMS Pages › Form submissions** lists the submission with your values.
- [ ] **10.3** Send the form with a required field empty. The browser
  stops it, or the page shows `?form=error` with a message; nothing is
  stored.

---

## 11. Plugins (superuser)

Needs network access for the store tests (11.3–11.5).

- [ ] **11.1** **MCMS Plugins › Plugins** lists the bundled plugins
  `mcms_form`, `mcms_navigation`, `mcms_popup` as bundled and active.
- [ ] **11.2** As **editor**, MCMS Plugins is not in the admin.
- [ ] **11.3 Store.** **Plugin store** lists the store's plugins. Install
  one. It is listed as installed and **off**.
- [ ] **11.4 Activate.** Tick **Active**. Its templates appear at the end of
  the editor's **Components** tab as *plugin/template*, with a tooltip
  naming the plugin; adding one works. The public pages load its scripts
  and styles (inspect the page source: `/_mcms/plugins/…`).
- [ ] **11.5 Update and roll back.** When a newer version is listed, use
  **Update**; then on the plugin's page, **Versions › Roll back to …**. The
  version changes each time and the site keeps working.
- [ ] **11.6 Upload.** **Upload ZIP** shows an at-your-own-risk warning.
  Upload a ZIP of a valid plugin folder: it installs, off. Upload a ZIP that
  contains a `.py` file: it is refused with the reason.
- [ ] **11.7 Editor scripts of uploaded plugins.** An uploaded plugin with
  editor scripts does not load them in the editor until **Allow editor
  scripts** is ticked.
- [ ] **11.8 Dependencies.** Turning off a plugin that an active plugin
  needs is refused with a message naming it.
- [ ] **11.9 Remove.** Remove the uploaded plugin. It leaves the list and
  its templates leave the editor.

---

## 12. Several sites (optional)

Needs a settings change: in `mcms-demo/mcms_demo/settings.py`, comment out
`SITE_ID = 1` and restart the server. `localhost` and `127.0.0.1` then act
as two sites.

- [ ] **12.1** **Sites › Sites**: rename *example.com* to `localhost`; add a
  site `127.0.0.1`. Give each Site settings; make **editor** an editor of
  `localhost` only.
- [ ] **12.2** Load content into the second site:
  `uv run python manage.py mcms_seed load baseline-minimal --site 127.0.0.1 --activate-theme`.
  <http://127.0.0.1:8000/> and <http://localhost:8000/> show different home
  pages and themes.
- [ ] **12.3** Create `/about/` on both sites: both are allowed, and each
  domain shows its own.
- [ ] **12.4** As **editor**, the pages list shows only `localhost`'s pages;
  opening a `127.0.0.1` page's editor URL answers 403.
- [ ] **12.5** Put `SITE_ID = 1` back afterwards.

---

## Recording a run

Copy this into the release issue or pull request.

```text
Version / commit:
Date:
Tester:
Browsers (version): Chrome      Firefox      Safari      Edge
Database: SQLite / PostgreSQL

Sections run: 0 1 2 3 4 5 6 7 8 9 10 11 12
Failed tests (id, browser, what happened, error id):

Notes:
```

A failed test is reported as an issue before the release, with the steps
from this file and what happened instead.
