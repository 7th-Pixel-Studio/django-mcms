# Manual tests

Step-by-step checks in a browser that MCMS works as a person uses it. They
complement the automated tests (`scripts/check.py`): those prove the code
does what it should; these prove that the admin, the editors and the public
site work together, look right, and feel right.

Run them:

- **before every release** (all sections);
- after a change to the editor, the admin or the public pages (the
  sections it touches, plus [Smoke](#0-smoke-test));
- in each supported browser for sections 3 to 6, 13, 15 and 17: current **Chrome**,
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
- [ ] **2.4 Path change redirects.** Publish *About* (see 3.25), then
  change its path to `/about-us/`. Open `/about/`: the browser ends at
  `/about-us/`. **MCMS Pages › Redirects** lists `/about/` → `/about-us/`.
  In the browser's developer tools (*Network*, *Preserve log*), the `/about/`
  response is a 301 with `Cache-Control: max-age=3600`.
- [ ] **2.5 Deleting a redirect.** Delete that redirect. In a private window
  (which has not cached it), `/about/` answers 404. In the first window the
  browser may still follow it from its cache for up to an hour; with the
  developer tools open and *Disable cache* ticked, it answers 404 too.
- [ ] **2.6 Search engine fields.** Give *About* a description and the
  language `fr`. Publish, open the page and view its source: `<html
  lang="fr">`, a `<meta name="description">` with your text, and a
  canonical link to the page.
- [ ] **2.7 Noindex.** Tick **Noindex**, save. The page source has
  `<meta name="robots" content="noindex">`, and `/sitemap.xml` no longer
  lists it. Untick it again.
- [ ] **2.8 Page title.** The browser tab shows *About | example.com* (or
  the site's name set under **Sites**).

---

## 3. Page editor

Open *About* (or a copy of a demo page) with **Edit with MCMS**.

### Layout of the editor

- [ ] **3.1** The header shows the page title, **Undo** and **Redo**
  (disabled), **?**, **Select Layout** and **Save**; **Publish** shows only
  when the page has changes that are not published yet (for a page just
  published, it is hidden until you change something). The left
  panel shows **Structure**, the middle the canvas with **Desktop**,
  **Tablet** and **Mobile**, the right panel **Properties** and
  **Components**.
- [ ] **3.2 Viewports.** **Tablet** and **Mobile** narrow the canvas and the
  page reflows; **Desktop** restores it.
- [ ] **3.3 Layout.** Choose the layout `main` in **Select Layout**. The
  status shows "All changes saved" and the canvas shows the page inside the
  layout's header and footer. Hovering or clicking the layout's elements
  outlines and selects nothing; the page's elements still select. Reload the
  editor: **Select Layout** still shows `main`. Choose *None*: the frame
  goes away.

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
- [ ] **3.9a Find a component.** In **Components**, the components of each
  category, and the templates, are in alphabetical order. Type `nav` in
  **Search components…**: only matching components and templates (and their
  categories) remain, e.g. **Navigation Button**. Type `zzz`: "No component
  or template matches." shows. Clear the field: everything is back.
- [ ] **3.10 Edit a field.** Change the heading's `content` in
  **Properties**. The canvas updates as you type, the cursor stays in the
  field, and the status shows "Unsaved changes", then "Saving…", then "All
  changes saved".
- [ ] **3.10a Find a property.** Select the heading. Under its name,
  **Search properties…**: type `lev`. Only `level` remains, with its list
  (still usable); the **Data Context** box stays, whole. Type `sty`: only the
  **Style** box remains, whole. Type `zzz`: "No property matches." Press
  Escape in the field (or clear it): everything is back. Select another
  element: the search starts empty.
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
- [ ] **3.15 Own style.** Select a button. In its **Style**, the sections
  **Properties** (open), **States** and **Responsive** are listed.
  1. **Properties › + Add property**: `margin-top`, value `var(--space-xl)`.
     The name field suggests property names and the value field suggests
     tokens. The canvas shows the extra space; the element has a `style`
     attribute (inspect it).
  2. Open **States**, choose `:hover`, **+ Add state**; add `color` =
     `#C2410C`. Hovering the button on the canvas turns its text orange.
     **States** shows the count 1.
  3. Open **Responsive**, choose `md`, **+ Add breakpoint**; add `padding`
     = `2rem`. With **Desktop** the button has the larger padding; with
     **Mobile** it does not.
  4. Type the value `red; background: blue`: the field is outlined in red
     and the status does not change (nothing is sent).
  5. Remove `:hover` with its **×**. Publish; on the public page, the button
     keeps its margin and padding, and the page source has one
     `<style data-mcms-element-styles>` element.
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
- [ ] **3.25 Publish.** Change something: **Publish** appears. Click it. The
  button disappears, and the public page shows the change after a reload.
  Reload the editor: **Publish** is still hidden. Change a field: it appears
  again.
- [ ] **3.26 Shortcuts dialog.** Press **?** (or the **?** button). The list
  of shortcuts opens; **Close** or Escape closes it.
- [ ] **3.27 Failing data.** Give an element a data context with Type
  *Json*, the source `nothing.json` and the Context `x`. The editor's event console shows a
  warning with an error id; the canvas still shows the element (without
  data). After publishing, the public page still renders. Set the data
  context's Type back to *None*.

---

## 4. Data on pages

Uses the demo's **destinations** source.

- [ ] **4.1 List.** On a page, add a **Container** with an **Article**
  holding a **Heading** and a **Paragraph**. Select the article. In **Data
  Context**, choose Type *Internal*: a **Source** list appears. Choose
  *destinations*: **Context** is filled in as `destinations`; change it to
  `d`. Without selecting anything else, the article is drawn once per
  destination, and the event console shows no error. Select another element
  and the article again: Type, Source and Context are as you set them.
- [ ] **4.2 Insert data.** In the heading's `content`, use **Insert data…**
  and choose `--d.title--`; in the paragraph, `--d.summary--`. The canvas
  shows each destination's title and summary.
- [ ] **4.3 Mixed text.** Set the heading to `Visit --d.title--`. Each
  heading reads "Visit Amboseli", and so on.
- [ ] **4.4 Query.** Under **Query**, the buttons **+ Lookup**, **+ Required**,
  **+ Filter**, **+ Order**, **+ Limit** and **+ Pagination** are shown, then
  **Other properties**. Click **+ Limit** and enter `2`: two destinations
  show. Click **+ Order**, choose `title` and *descending*: the order
  reverses (each condition's and sort field's lists fill the panel's
  width, one per line). Click **+ Filter**, choose `title`, *contains*, `a`:
  only destinations with an "a" remain; remove the filter with its **×**.
  Open **Other properties** and add a property of your own (`note`, *Text*):
  the destinations stay on the canvas, the event console shows an
  information message that `note` was ignored, and the property is saved
  with the query (reload the editor to check); remove it.
- [ ] **4.5 Pagination.** Move the data context to the **Container**: set
  the article's Type to *None*, and give the container Type *Internal*,
  Source *destinations*, Context `dests`. Click **+ Pagination**: **Key**
  (`dests`) and **Per page** appear; set Per page to `2`. Give the article
  Type *Context*: its **Source** list offers `dests › items (this page)`;
  choose it and set Context `d`. Two destinations show. In the heading's
  **Insert data…**, the `d` group lists the destination fields (`title`,
  `summary`, …) and the `dests` group `items` and `pagination.…`. Add the
  **Page Navigation** template inside the container. Select its **Current
  Page** component and set its `content` to
  `--dests.pagination.page-- of --dests.pagination.pages--`. Select a navigation
  button: next to `data-key`, **Choose a paginated context…** offers `dests`;
  choose it. In `data-total`, choose `--dests.pagination.pages--` from
  **Insert data…** (typing `3` works too; typing `abc` outlines the field
  in red and is not saved). Publish. On the public page, the next button
  goes to `?dests_page=2` and shows the third destination, and the current
  page reads "2 of 3" (with the demo's destinations).
- [ ] **4.6 Pagination survives other edits.** After 4.5, change the
  container's **Context** name and back. Reload the editor: **Pagination**
  is still there with your Key and Per page, and the limit and order you
  set are still there.
- [ ] **4.7 A page per record.** (The demo allows looking destinations up by
  `title`.) Add a page with the path `/dests/<title>/`. Give its container
  Type *Internal*, Source *destinations*, Context `d`. Click **+ Lookup**:
  choose the field `title` (only fields that allow a lookup are offered) and,
  in **Insert data…** next to the value, `--url.title--` (group *URL*).
  Click **+ Required** and leave it ticked. Add a heading `--d.title--`. The
  canvas shows the first destination (the editor has no URL to look up).
  Publish. `/dests/Amboseli/` shows Amboseli; `/dests/Nowhere/` answers 404
  with the "Page not found" page (see 8.8).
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
  layout editor opens with the same panels as the page editor, but without
  **Select Layout** and **Publish**: layouts have no drafts, so each change
  is live once saved.
- [ ] **5.2 Content node.** In **Structure**, the node where pages go is
  labelled **Page content**; select it: its `layout-content` property is
  ticked. In **Components**, **Templates** lists **Layout Data Content**
  (the page editor does not).
- [ ] **5.2a A layout keeps its content node.** Delete **Page content**: the
  editor refuses ("needs a page content node…"), nothing is saved, and the
  node stays. Untick its `layout-content`: refused the same way.
- [ ] **5.2b A new layout.** In **MCMS Layouts › Layouts**, add a layout
  `test`. Open it with **Edit with MCMS**: **Structure** already holds
  **Page content**. Add a heading before it and a paragraph after it
  (select the root, add, then drag into place). Give a page the layout
  `test`: the page shows between the heading and the paragraph.
- [ ] **5.3 Shared change.** Change the footer text and wait for "All
  changes saved". Every page using `main` shows the new footer on the
  public site (layouts take effect when saved).
- [ ] **5.4 Copy between layout and page.** Copy an element in the layout
  (**Ctrl+C**) and paste it into a page.
- [ ] **5.5 A broken layout never breaks a page.** Store the layout `test`
  without a content node, as layouts made before this version could be: in
  `python manage.py shell`,

  ```python
  from uuid import UUID
  from mcms.layouts.repository import LayoutRepository

  repository = LayoutRepository()
  layout = repository.get("test")
  node = layout.render_tree.get_node(UUID(layout.content_node))
  node.values["layout-content"] = False
  repository.update(layout)  # the repository does not check; the editor does
  ```

  A published page using `test` still answers 200 and shows its content,
  without the layout; the server log has a `render.layout_unusable` warning.
  Opening `test` in the layout editor shows a warning in the event console;
  adding the **Layout Data Content** template (to the root) fixes it.

---

## 6. Themes

- [ ] **6.1** **MCMS Design › Themes**: the column **Active (default)**
  shows a tick on the active theme only, and **Chosen by sites** names the
  sites whose Site settings choose each theme. Click **Clone** on the active
  theme, give the copy a new identifier and name. The copy is listed (not
  active).
- [ ] **6.1a One active theme.** Open the copy, tick **Active (default
  theme)**, save. In the list, only the copy is ticked; the original is not.
  Tick the original again the same way: only it is ticked.
- [ ] **6.2** **Edit with MCMS** on the copy. The left panel lists
  breakpoints, tokens and styles; the preview, with **Desktop**, **Tablet**
  and **Mobile**, shows the **Sample page (every component)**: each
  category under its name, each component under its name, and one sample
  per variant (link `variant: button`, heading `level: 1`–`6`, button
  `variant: danger`, `disabled`, every input `type`, badges, alerts…), with
  no layout around it.
- [ ] **6.2a Preview page.** **Preview on** lists the sample page, then the
  pages of the sites you may edit. Choose a page: the preview shows it
  (inside its layout) in the theme as edited, unsaved changes included;
  reload: the page is still chosen. Choose the sample page again.
- [ ] **6.3 Token.** Open `color.accent` and type `#C2410C` one character at
  a time, pausing: while the value is not a colour yet (`#C2`, `#C2410`) it
  is outlined in red and nothing is sent; the status bar shows no error.
  The preview's buttons and links change once it is complete. Pick a
  colour with the colour picker: the text field shows it and the preview
  changes; no error. The leave warning is on until **Save**.
- [ ] **6.4 Not allowed values.** Set a `string` or `shadow` token to
  `red; background: url(x)`. It is refused with a message naming the token;
  the theme is unchanged, and the next change (a valid value) works.
- [ ] **6.4a Find a token.** Open the `color` tokens: they are in
  alphabetical order (`accent`, `accent-hover`, `border`…). Type `text mu`
  in **Search tokens…**: only `text-muted` remains, with its type and value
  (editable). Open another token group (`space`): the search is kept and
  applies there; clear it.
- [ ] **6.5 Style.** Open the `button` style: its properties are in
  alphabetical order (`Align-Items`, `Background-Color`, …) under
  **Properties** (and each state). Type `align` in **Search style
  properties…**: only `Align-Items` remains, and only the groups that hold a
  match. Clear the search, change `border-radius` to `var(--radius-lg)`; the
  value field suggests radius tokens first.
- [ ] **6.5a A mistake, then the fix.** In the `button` style, set
  `border-radius` to `var(--radius-lfull)` (a token that does not exist).
  The status says it was not saved, naming `--radius-lfull`. Correct it to
  `var(--radius-full)`: the status becomes "Unsaved changes" and the
  preview's buttons are fully rounded; change another property (`cursor`):
  it applies too, and no error comes back.
- [ ] **6.6 Undo.** **Ctrl+Z** undoes 6.5, then 6.3; **Ctrl+Shift+Z** redoes.
- [ ] **6.7 Save and use.** **Save** (or **Ctrl+S**). In **MCMS Sites › Site
  settings**, choose the copy as the site's theme. Public pages use it.
- [ ] **6.8 Add.** **Add Token** and **Add Style** create new entries; each
  appears in the tree and is selected once the server has applied it (an
  empty new style too), can be edited, and is still there after **Save** and
  a reload.
- [ ] **6.9** Choose the original theme for the site again.
- [ ] **6.10 Export.** In the themes list, **Export** on the copy downloads
  `<identifier>.json`. Open it: it starts with `"mcms_theme_format": 1` and
  has `metadata`, `tokens`, `styles`, `animations` and `effects`. In the
  theme editor of the copy, change `color.accent` (do not save) and click
  **Export**: the downloaded file has the new colour.
- [ ] **6.11 Import a new theme.** In the file from 6.10, change
  `metadata.identifier` to `imported-theme` and `metadata.name` to
  `Imported`. **Import theme**, choose the file, **Import**: "The theme
  Imported (imported-theme) is imported." It is in the list (not active)
  and opens in the editor.
- [ ] **6.12 Replace.** Import the same file again: the page says a theme
  with the identifier `imported-theme` exists and offers **Replace it** or
  **Import a copy**. Choose **Replace it**: it is replaced, and the list
  still has one *imported-theme*. Choose it for *example.com* in Site
  settings first, then replace again: the site still uses it.
- [ ] **6.13 Copy.** Import the file once more, choose **Import a copy**,
  type `Copy 1` as the identifier: refused (lowercase letters, digits and
  `-`), the choice is still shown. Type `imported-copy`: imported as
  *Imported (copy)*.
- [ ] **6.14 Refused files.** Import a text file renamed to `.json`: "The
  file is not JSON". In a theme file, delete the `accent` token and
  import: nothing is imported, and the errors are listed with their place
  (`tokens.color.accent`…). As **editor** (the MCMS Editors group may add
  and change themes), **Import theme** and **Export** work; as **staff**
  (no theme permissions), <http://localhost:8000/admin/mcms_design/thememodel/import/>
  answers 403. Afterwards, choose the original theme for the site again.

---

## 7. Files

- [ ] **7.1 Upload.** **MCMS Files › Files › Add**: select three images and a
  PDF at once. All four appear in the grid with previews (the PDF with an
  icon), newest first.
- [ ] **7.2 Refused types.** Upload `test.html`, `script.js` and
  `icon.svg` together with one image. Above the drop zone, a red box says
  "Nothing was uploaded:" and lists each refused file by name with the
  reason (type not allowed, and the allowed types). Nothing is stored, the
  image included; upload the image alone and it is stored.
- [ ] **7.3 Large file.** Upload a file over 20 MB. The red box names it
  with its size and the largest allowed size; nothing is stored. (Behind a
  proxy, see *Deploying*: the proxy's own limit must be above 20 MB.)
- [ ] **7.4 Search and filters.** Search for part of a file name; filter by
  category *Image*. The grid narrows accordingly.
- [ ] **7.5 Details.** Open a file: name, type, size and URL show; the URL
  opens the file.
- [ ] **7.6 Delete.** As the superuser, select two files and delete them.
  The message says "2 file(s) deleted." and opening their URLs answers 404.
- [ ] **7.7 Picker upload.** In the page editor (3.16), upload an image from
  inside the picker. It is selected and appears in the library.
- [ ] **7.8 Picker errors.** In the picker, upload `test.html`. The picker
  shows "Upload failed: …" with the reason, above the files.
- [ ] **7.9 Fresh assets.** In the browser's developer tools, *Network* tab,
  reload the editor. Every `mcms_editor/…` and `mcms_files/…` script and style
  is requested with `?v=…`.

---

## 8. The public site

- [ ] **8.1 Sitemap.** `/sitemap.xml` lists the published pages of the
  site, without pages with parameters (`/dest/<title>/`) or noindex pages.
- [ ] **8.2 Robots.** `/robots.txt` allows everything and names the
  sitemap.
- [ ] **8.3 Trailing slash.** `/about-us` (no slash) redirects to
  `/about-us/`.
- [ ] **8.4 Not found.** `/does-not-exist/` answers 404 with MCMS's
  default "Page not found" page, in the site's theme, with a link to the
  home page.
- [ ] **8.5 Unpublished.** A page that was never published answers 404 to
  a logged-out visitor.
- [ ] **8.6 Do not translate.** Tick an element's `no_translate`, publish.
  The element has `translate="no"`; Chrome's *Translate* leaves its text
  alone.
- [ ] **8.7 Responsive.** Narrow the browser window on a demo page. The
  layout follows the theme's breakpoints without horizontal scrolling.
- [ ] **8.8 Your own 404 page.** Add a page *Not found* at `/not-found/`
  with a heading "Lost?" and a link home; publish it. In the admin, open
  **Site settings**, choose it as **404 page** (the list offers the site's
  pages without parameters), save. `/does-not-exist/` and `/dests/Nowhere/`
  now show "Lost?" with status 404 (the address stays as typed: it is not a
  redirect; check the status in the browser's Network tab). `/sitemap.xml`
  does not list `/not-found/`. Set the 404 page back to *MCMS default page*:
  the default page shows again.

---

## 9. Search

A data context of type *Search* lists the site's published pages that
contain the words in its source (`--query.q--`: the `q` of the address).

- [ ] **9.1** Make a page `/search/`, add the **Search Results** template
  and publish. (It is a heading and an article with a Search data context,
  source `--query.q--`, context `result`, holding a link `--result.title--`
  to `--result.path--` and a paragraph `--result.excerpt--`.) Opened without
  `?q=`, it shows only the heading.
- [ ] **9.2** In the layout, add the **Search Box** template to the header
  (a GET form to `/search/` with a field `q`). Save.
- [ ] **9.3** On any public page, search for a word from the *About* page.
  The browser goes to `/search/?q=…`, which lists *About* with an excerpt
  around the word; the link opens it.
- [ ] **9.4** Search for a word that appears nowhere. Only the heading
  shows; no error.

---

## 10. Forms

- [ ] **10.1** Add the **Contact Form** template to a page and publish. It
  has *Your name*, *E-mail address* and *Message* fields and **Send
  Message**.
- [ ] **10.2** Fill it in and send. The page stays; under the form, "Thank
  you. Your message was sent." appears and the fields are cleared.
  **MCMS Pages › Form submissions** lists the submission (form `contact`)
  with your values.
- [ ] **10.3** Try to send it with a field empty: the browser stops it and
  points at the field; nothing is stored.
- [ ] **10.4 Without JavaScript.** Turn JavaScript off in the browser (or
  in its developer tools) and send the form: the page reloads with
  `?form=sent`, and the submission is listed.
- [ ] **10.5 The submissions list.** **MCMS Pages › Form submissions**
  shows, for each submission, the date, the form, its fields and values
  (long values shortened, at most six fields, then "and N more"), the page
  and the site. Open one: every field in full, in a table.
- [ ] **10.6 Spam trap.** View the page's source (or inspect the form): it
  holds a field `mcms_website` inside a box marked `aria-hidden="true"`,
  placed off-screen; it is not visible, and Tab skips it. In the developer
  tools, type something into that field and send the form: "Thank you…"
  shows, but no submission is stored.
- [ ] **10.7 E-mail.** In the demo, e-mails are printed in the terminal
  running `runserver` (console e-mail backend). In **Site settings**, set
  **Form notification e-mails** to `you@example.com, not-an-address`: saving
  is refused, naming `not-an-address`. Set it to `you@example.com` and send
  the contact form with your e-mail address: the terminal shows a message to
  `you@example.com`, Reply-To your address, listing the form, the page and
  every field.
- [ ] **10.8 Too many.** Send the contact form six times within ten
  minutes: the sixth shows "Too many submissions. Please wait a few minutes
  and try again." and is not stored (nor e-mailed).
- [ ] **10.9 A plugin's hook.** In the browser console on that page, run
  `document.addEventListener("mcms:form:submit", (e) => { e.preventDefault(); console.log("stopped", e.detail.form.name); })`
  and send the form: the console says `stopped contact`, and nothing is sent
  (reload the page to remove the listener).

---

## 11. Plugins (superuser)

Uses the sample plugins (`mcms-sample-plugins.zip`, see its README). The
store tests (11.3–11.5) need network access and the sample store plugin
published on GitHub and listed in the store's `index.json`.

- [ ] **11.1** **MCMS Plugins › Plugins**: above the installed plugins, a
  table **Bundled plugins — part of MCMS, always on** lists *MCMS Form*,
  *MCMS Navigation* and *MCMS Popup* (`mcms_form`, `mcms_navigation`,
  `mcms_popup`), version 1.0.0, what each provides, and a green tick.
- [ ] **11.2** As **editor**, MCMS Plugins is not in the admin.
- [ ] **11.3 Store.** **Plugin store** lists *Back to Top*. Install it. It
  is listed under **Installed plugins**, reviewed, and **off**.
- [ ] **11.4 Activate.** Tick **Active**, save. In the editor's
  **Components** tab, **Templates** ends with *Back to Top Link*, with a
  tooltip naming the plugin; adding it works. On a long public page, scroll
  down: a round "↑" button appears bottom right in the theme's accent
  colour; it scrolls back up. The page source loads
  `/_mcms/plugins/pixel_back_to_top/1.0.0/…`.
- [ ] **11.5 Update and roll back.** After 1.1.0 is in the store, the list's
  **Update** column shows 1.1.0; use **Update**: the button becomes fully
  round with a shadow. On the plugin's page, **Versions › Roll back to
  1.0.0**: it is as before. The site keeps working each time.
- [ ] **11.6 Upload.** **Upload ZIP** shows an at-your-own-risk warning.
  Upload `sample_notice-1.0.0.zip`: it installs, not reviewed, off. Upload
  `sample_refused-1.0.0.zip`: it is refused, naming `server.py`.
- [ ] **11.7 Editor scripts of uploaded plugins.** Turn *Sample Notice* on.
  Its template *Sample Notice* is offered in the editor and public pages
  show articles with a dashed outline (and "Sample Notice plugin: public
  script loaded." in the browser console). The editor shows **no** purple
  badge. Tick **Allow editor scripts**, reload the editor: the badge
  "Sample Notice: editor script loaded" appears bottom left.
- [ ] **11.8 Dependencies.** Upload `sample_notice_dark-1.0.0.zip`. With
  *Sample Notice* off, turning *Sample Notice Dark* on is refused, naming
  `sample_notice`. With both on (articles turn dark), turning *Sample
  Notice* off is refused with a message naming *Sample Notice Dark*.
- [ ] **11.9 Remove.** Remove *Sample Notice Dark*, then *Sample Notice*.
  They leave the list, their template leaves the editor, and public pages
  no longer load their files.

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

## 13. Animations and effects

Uses the `baseline-business` home page loaded while setting up. First, in
**MCMS Sites › Site settings**, choose the theme **Business** for
*example.com* (put the original back at the end).

- [ ] **13.1 Public page.** Open <http://localhost:8000/>. The hero's badge,
  heading, text and buttons rise into place one after another. Scroll down
  slowly: the "What we do" heading and the three cards appear as each comes
  into view (the cards one after another); the two halves of the grey
  section slide in from the left and the right; the closing section zooms
  in. Scrolling back up does not play them again.
- [ ] **13.2 Effects.** Point at a card: it lifts and its shadow deepens.
  Point at **Contact** in the header and **Get in touch**: an accent ring
  appears. Tab to them with the keyboard: the ring shows on focus too.
- [ ] **13.3 Navigation.** Click **Services**, **About** and **Contact** in
  the header: the page scrolls smoothly to each section, which is not
  hidden under the header. **Back to top** in the footer goes back up.
- [ ] **13.4 Reduced motion.** Turn on reduced motion (Windows: *Settings ›
  Accessibility › Visual effects › Animation effects* off; macOS: *System
  Settings › Accessibility › Display › Reduce motion*; or Chrome DevTools ›
  Rendering › *Emulate CSS media feature prefers-reduced-motion*). Reload:
  everything is shown at once, nothing moves, cards do not lift. Turn it
  off again.
- [ ] **13.5 Without JavaScript.** Disable JavaScript for the site (DevTools
  › Settings › Debugger › *Disable JavaScript*) and reload: every element
  is visible (the animations play once, on load). Enable it again.
- [ ] **13.6 Element animation.** Open the home page in the editor and
  select the quote. Its properties have **Effects** and **Animation**
  sections below **Style**, and the `motion` fields are not listed with the
  other fields. **Animation** lists the theme's animations. Choose
  `zoom-in`: the canvas plays it; **Play** plays it again. Type `fast` as
  the **Delay**: the field is outlined in red and nothing is saved; type
  `200ms`: it is saved. Set **Plays** to *Repeat continuously*: it keeps
  playing. Set the animation back to **None**.
- [ ] **13.7 Element effects.** With the quote selected, tick `raised` under
  **Effects**: the quote gets a shadow on the canvas. Add a property under
  **Style › Properties** (`padding` = `var(--space-lg)`): the shadow stays
  (the effect is kept). Untick `raised`; publish and check the public page.
- [ ] **13.8 Theme editor: animations.** **Edit with MCMS** on a copy of
  *Business* (clone it as in 6.1). The tree has **Animations** and
  **Effects**. The sample page ends with an **Animations** section (a card
  per animation) and an **Effects** section (a card per effect). Open
  `rise-in`: its keyframes `from` and `to` are listed with their
  properties. **Play on the sample page** scrolls to its card and plays
  it. Change `opacity` under `from` to `0.3`: the card plays from a
  half-visible start (after **Play**). **Add keyframe** `50%`, then **Add
  property** `transform` = `translateY(-0.5rem)`: the card overshoots on
  **Play**. Undo (Ctrl+Z) removes the change.
- [ ] **13.9 Theme editor: add and delete.** **Add Animation** `pop-in`,
  starting from *Zoom in*: it appears in the tree, selected, and on the
  sample page. Type `Pop In` as a name: refused (lowercase letters, digits
  and `-`). **Add Effect** `dim`, then under **Properties** add `opacity` =
  `0.85` and under **States** `hover` with `opacity` = `1`: the `dim` card
  on the sample page is faded until pointed at. Open the `header` style and
  tick `dim` under **Effects**: the preview's header fades. Open `dim` and
  **Delete effect**: refused, naming `styles.header.effects`. Untick it in
  the header, delete `dim` again: it is gone. **Save**, reload: `pop-in` is
  still there.
- [ ] **13.10 Other themes.** Load the other baselines on the second site of
  section 12 (or look at them in the theme editor's sample page):
  `baseline-product` and `baseline-portfolio` have a see-through blurred
  header over the page as it scrolls (`glass`); `baseline-minimal` moves
  nothing on hover (its `lift` only darkens the border).

---

## 14. Access and members

Setup, as the superuser: **Users › Groups › Add** a group `Members`. Add a
user **member** (no staff status) in `Members`, and a user **plain** (no
staff status, no groups). Use a private window for each visitor; the
demo's sign-in page is <http://localhost:8000/accounts/login/>.

- [ ] **14.1 Members-only page.** **Pages › Add** a page `/members/`
  (title *Members*), open it in the editor, add a paragraph "Welcome,
  --viewer.name--", publish. In the admin, open the page: under **Who can
  see this page** choose *Members of groups*, Groups `Members`, leave
  *Ask guests to sign in*, save. The list's **Who can see it** column says
  *Members of groups: Members*.
- [ ] **14.2 Guest.** As a guest, open <http://localhost:8000/members/>: you
  are sent to the sign-in page. Sign in as **member**: you come back to
  `/members/` and see "Welcome, member". (DevTools › Network: the page's
  `Cache-Control` says `private`.)
- [ ] **14.3 Not a member.** Sign in as **plain** and open `/members/`: a
  "No access" page in the site's theme (status 403), without the page's
  content.
- [ ] **14.4 Other answers.** Set the page to *Send them to another page*
  with no path: saving is refused (name the page by its path). Set `/`:
  a guest opening `/members/` lands on the home page with
  `?next=%2Fmembers%2F`. Set *Answer 'page not found'*: a guest gets the
  404 page. Set *Ask guests to sign in* again.
- [ ] **14.5 Sitemap and search.** <http://localhost:8000/sitemap.xml>
  does not list `/members/`; searching for "Members" (its title; section 9)
  does not find it.
- [ ] **14.6 Elements.** On the home page (`/`), select the quote, open
  **Access**: choose *Signed-in visitors*: the quote gets a dashed outline.
  Add a paragraph "Sign in to read the quote" with *Guests only*. Choose
  *Members of groups* on the closing section with Groups `Members`. Publish.
  As a guest: the paragraph shows, the quote and closing section do not.
  As **plain**: the quote shows, the paragraph and closing section do not.
  As **member**: the quote and closing section show.
- [ ] **14.7 Preview as.** In the editor, **Preview as** *A guest*: the
  quote and closing section disappear from the canvas and the guest
  paragraph stays; *A member of Members*: the closing section is back;
  *Everyone (editing)*: everything shows. Editing still works in each.
- [ ] **14.8 A rule that is not complete.** Choose *Members of groups* on
  an element and leave Groups empty: the status bar warns that its access
  rule is not valid; on the public page the element is hidden for
  everyone. Set it back to *Everyone*.
- [ ] **14.9 Condition (developers, optional).** Add to the demo's
  `settings.py` `MCMS_VIEWER_CONTEXT = "mcms_demo.views.viewer_fields"`
  with, in `mcms_demo/views.py`,
  `def viewer_fields(request): return {"tier": "gold" if request.user.get_username() == "member" else "free"}`.
  Restart. Set an element to *Visitors matching a condition*, field `tier`,
  *is*, `gold`, and add a paragraph "Tier: --viewer.tier--". **member**
  sees the element and "Tier: gold"; **plain** sees "Tier: free" only.
  Remove the setting and the function afterwards (`scripts/check.py` lint
  and format fail on them otherwise).
- [ ] **14.10 A field for members only (developers, optional).** In
  `mcms_demo/apps.py`, give the demo's destinations source
  `field_access={"summary": AccessRule(Audience.SIGNED_IN)}` (from
  `mcms.core.access`). On a page listing destinations with their summary: a
  guest sees the titles without summaries, a signed-in visitor sees both.
  A query filtering on `summary` fails for guests (the element falls back,
  with a warning) and works for signed-in visitors. Remove the change and
  its import afterwards.

Afterwards, set the home page's elements back to *Everyone* (or reload the
database).

## 15. Images, alt text and folders

Pillow must be installed for 15.2 and 15.5 (`uv sync --all-packages
--all-extras` installs it). Have a photo wider than 1600 pixels ready, such
as one from a phone.

- [ ] **15.1 Upload into a folder.** **MCMS Files › Files › Upload files**:
  choose the photo, type the folder ` Test / photos `, upload. The card
  shows the folder `Test/photos`. The **folder** filter lists *Top level
  only*, *Test* and, indented, *photos*; choosing *Test* shows the photo.
  **Upload files** from there suggests the folder `Test`.
- [ ] **15.2 Size and copies.** Open the photo: **Dimensions** shows its
  size in pixels (a photo taken upright is taller than wide), **Smaller
  copies** a number from 1 to 5. On disk,
  `mcms-demo/static/media/mcms/renditions/<id>/` holds files such as
  `480w.webp`.
- [ ] **15.3 Alt text and focal point.** On the photo's page, type alt text
  "A test photo", click its most important part (the round marker moves
  there), **Save details**: "Details saved", and the values are kept after
  a reload.
- [ ] **15.4 In the editor.** Open the home page in the editor, add an
  **Image**, leave its alt empty, **Select image**: the picker has a folder
  menu; choose *photos*, select the photo. The element's **alt** becomes "A
  test photo". Publish.
- [ ] **15.5 On the public page.** Open the home page; in DevTools,
  inspect the image: it has `srcset` with several widths (`… 480w, …`),
  `sizes="auto, 100vw"`, `width` and `height`, and `alt="A test photo"`.
  Then open the page in a **new tab**, turn on DevTools' device mode at
  390 pixels wide with **DPR 1**, tick **Network › Disable cache** and
  reload: the **Network** tab loads `480w.webp`, not the original.
  (Browsers multiply the width by the screen's density and never switch
  to a smaller copy once a larger one is loaded, so a higher DPR or the
  same tab can rightly load a larger copy or the original.)
- [ ] **15.6 Cropped images.** Give the image its own style `width: 300px`,
  `height: 300px`, `object-fit: cover`: the square shows the part you
  clicked in 15.3. Move the focal point to another corner in the library,
  save, reload the page: the square shows that corner.
- [ ] **15.7 Move files.** In the library, select two files, type
  `archive` in **Move to folder**, **Move selected**: "2 file(s) moved to
  the folder archive", and the filter *archive* shows them. A moved image
  still shows on the pages using it.
- [ ] **15.8 Names that are not allowed.** Move a file to `..`: an error
  says it cannot be a folder name, and nothing moved.
- [ ] **15.9 Upload in the picker.** In the editor's picker, choose the
  folder *archive* and upload an image: it is listed in *archive* (also in
  the library).
- [ ] **15.10 Delete.** Delete the photo in the library: its folder under
  `mcms-demo/static/media/mcms/renditions/` is gone too. (Pages that used
  the photo now show a missing image: remove the element.)
- [ ] **15.11 Without Pillow (developers, optional).** `uv pip uninstall
  pillow`, restart: `uv run python manage.py check` shows
  `mcms_files.I001`. Upload an image: it works, its page says the
  dimensions are not known, and the public page has no `srcset`. Run
  `uv sync --all-packages --all-extras`, then
  `uv run python manage.py mcms_images rebuild --missing`: it reports the
  images read, and they now have sizes and copies.

## 16. Shared sections

Use the demo site's home page and a second page (add `/contact/` if the
site has none). Sign in as the superuser; 16.9 needs an editor of another
site and is optional.

- [ ] **16.1 Create.** **MCMS Shared sections › Shared sections › Add**: the
  site, name *Newsletter*, identifier `Newsletter Box`: refused (lowercase
  words with dashes). Use `newsletter`: saved; the list says *Not
  published: pages show nothing yet* and *Nowhere*.
- [ ] **16.2 Edit and publish.** **Edit with MCMS**: the editor has
  **Publish** but no **Select Layout**, and the Components list has no
  **Shared section**. Add a heading "Join our newsletter" and a paragraph,
  **Publish**: the button hides; the list says *Published*.
- [ ] **16.3 Place it.** Open the home page in the editor, add a **Shared
  section** (Structure) at the end, type `n` in its `section` field: the
  list offers `newsletter`. Choose it: the canvas shows the section with a
  dashed outline. Clicking its heading selects the Shared section element
  (its text cannot be edited there). Publish the page. Do the same on the
  second page.
- [ ] **16.4 Visitors.** Open both pages in a private window: both show
  "Join our newsletter".
- [ ] **16.5 Change once.** In the section's editor (**Edit shared
  section** opens it in a new tab), change the heading to "Get our
  newsletter" and save without publishing: the public pages still show
  "Join…", and the list says *Published, with unpublished changes*.
  **Publish**: both public pages now show "Get our newsletter". Site
  search for "newsletter" finds both pages.
- [ ] **16.6 Its own data.** In the section, add a paragraph "Hello
  --viewer.name--" and publish: signed in, the pages show your user name;
  as a guest, "Hello" alone.
- [ ] **16.7 Not deletable while used.** Delete the section from the list
  (or select it and use the delete action): the page says it cannot be
  deleted and lists *Page "…"* for both pages; nothing is deleted.
- [ ] **16.8 Make it part of this page.** On the second page, select the
  Shared section, **Make it part of this page**, confirm: the element is
  replaced by the section's content, now selectable and editable. Change a
  word, publish: the first page is unchanged. The section's **Used on**
  now lists only the home page.
- [ ] **16.9 Nesting and other sites.** On the home page, select the Shared
  section element and copy it (Ctrl+C); in the section's editor, paste it
  (Ctrl+V): refused ("cannot hold another shared section"), nothing
  changes.
  (Optional) An editor of another site does not see the section in the
  list, and opening its editor URL is refused.
- [ ] **16.10 In a layout.** Add a Shared section `newsletter` to a layout
  above its footer: every page with that layout shows it.

## 17. Menus

Use the demo site and its pages; check 17.5 to 17.7 at a wide window and
with DevTools' device mode at 390 pixels wide.

- [ ] **17.1 Create.** **MCMS Menus › Menus › Add**: the site, name *Main*,
  identifier `main`, save and continue: the page shows **+ Add link** and
  **Show JSON**.
- [ ] **17.2 Links.** Add a link, **Page**, the home page, empty label (the
  placeholder shows the page's title). Add a second, **Page**, another
  page; on it **+ Link inside** twice (an address `/x/` with label *X*, and
  a page). On the first inner link, **+ Link inside** once more: a third
  level. The third level has no **+ Link inside**. Add a last top link,
  **Address**, `https://example.com/`, label *Example*, **New tab**. Save:
  saved.
- [ ] **17.3 Checks.** Change *Example*'s address to `javascript:alert(1)`
  and save: refused, naming the link; nothing changed. Move a link with
  links inside it **→** into the link above when that would make a fourth
  level: the button is disabled.
- [ ] **17.4 Place it.** In the layout editor, add a **Menu** element
  (Navigation) to the header, type `m` in `menu`: `main` is offered; choose
  it. The canvas shows the links; **Edit menu** opens the menu in the
  admin in a new tab. Save the layout.
- [ ] **17.5 Wide window.** Open a page with that layout: the links form a
  row; the current page is highlighted (DevTools: `aria-current="page"`).
  Hover the second link: its links drop down, the third level indented.
  Press Tab to its arrow button: the drop-down opens on focus too; Escape
  closes it.
- [ ] **17.6 Phone.** At 390 pixels wide (reload): only **Menu** shows.
  Press it: the links open as a panel over the page, just below the
  button; the header and the content behind it do not move. The arrow next
  to the second link opens its links; the next arrow the third level.
  Escape closes them; a tap outside the panel closes the menu. Scroll a
  little with the menu open: the panel stays below the button.
- [ ] **17.6b Choosing a link.** Open the menu and choose a link: the page
  opens and the menu is closed. Press Back: the menu is closed there too.
- [ ] **17.7 Without JavaScript (optional).** DevTools › Settings › Disable
  JavaScript, reload at 390 pixels: every link shows, without buttons; at a
  wide window, hovering still opens the drop-downs.
- [ ] **17.8 Pages change, menus follow.** In **MCMS Pages › Pages**, change
  the second page's title and path and save: the menu shows the new title
  and link without editing the menu. Delete that page: its link and the
  links inside it disappear.
- [ ] **17.9 Access.** Give a page in the menu the rule *Signed-in
  visitors*: guests do not see its link; signed in, it shows.
- [ ] **17.10 Theme.** Switch the site's theme to another baseline theme:
  the menu takes its colours and spacing.

## 18. Plugin settings (superuser)

A plugin with settings is needed. Make a folder `notice_bar` outside the
repository with `js/notice_bar.js` holding
`console.log(window.MCMS.pluginSettings("notice_bar"));` and this
`plugin.json`:

```json
{
  "identifier": "notice_bar",
  "name": "Notice bar",
  "version": "1.0.0",
  "author": "Tester",
  "description": "A test plugin with settings.",
  "js": ["notice_bar.js"],
  "settings": {
    "message": {"type": "long_text", "default": "Free delivery this week."},
    "background": {"type": "color", "default": "#111827"},
    "days": {"type": "integer", "default": 7, "minimum": 1, "maximum": 30},
    "position": {"type": "choice", "default": "top",
                 "choices": [{"value": "top", "label": "Top"}, {"value": "bottom", "label": "Bottom"}]}
  }
}
```

Install it: `uv run python manage.py mcms_plugins install ../notice_bar
--activate` (with `MCMS_PLUGINS_ROOT` set).

- [ ] **18.1 Checked.** Change one setting's name to `api_key` and run
  `uv run python manage.py mcms_plugins check ../notice_bar`: refused ("looks like
  a secret"). Give a colour setting the default `red`: refused. Put them
  back.
- [ ] **18.2 Set values.** **MCMS Plugins › Plugin settings › Add**: the
  site and the plugin, **Save**: the plugin's settings show, each with the
  default (empty text fields show it as a hint). A colour setting has a
  colour picker.
- [ ] **18.3 Refused values.** Type a number above the setting's maximum,
  save: refused, naming the limit; nothing saved.
- [ ] **18.4 On the page.** Set a message and a colour, save. On a page,
  add a paragraph `--plugin.notice_bar.message--` and publish: the page
  shows the message. In DevTools, the page has `<script
  type="application/json" id="mcms-plugin-settings">` with the values, and
  `:root { --plugin-notice-bar-background: … }` in its style; the Console
  shows the values (logged by the plugin's script), and
  `window.MCMS.pluginSettings("notice_bar")` returns them.
- [ ] **18.5 Defaults.** Empty the message and save: the page shows the
  plugin's default message again.
- [ ] **18.6 Per site (optional, several sites).** Another site shows its
  own values, or the defaults.
- [ ] **18.7 Superusers only.** Signed in as an editor (not a superuser),
  **MCMS Plugins** is not in the admin and the settings URL is refused.

---

## 19. Plugin hooks and the first common plugins

Unzip the plugins delivery next to the repository, so the folders are
`../mcms-plugins/mcms-plugin-cookie-consent`, `…-analytics` and
`…-countdown`. Install and turn on all three (with `MCMS_PLUGINS_ROOT` set):

```bash
uv run python manage.py mcms_plugins check ../mcms-plugins/mcms-plugin-cookie-consent
uv run python manage.py mcms_plugins install ../mcms-plugins/mcms-plugin-cookie-consent --activate
uv run python manage.py mcms_plugins install ../mcms-plugins/mcms-plugin-analytics --activate
uv run python manage.py mcms_plugins install ../mcms-plugins/mcms-plugin-countdown --activate
```

Use a private window for each visitor test, or clear the site's local
storage (DevTools › Application › Local storage) between tests.

- [ ] **19.1 Hooks.** In the page editor, select any element: its
  properties have **Plugin** and **Plugin options**. Set **Plugin** to
  `test` on a paragraph and publish: the public page's paragraph has
  `data-mcms-plugin="test"`; other elements have no such attribute. Clear
  it again.
- [ ] **19.2 Checked.** Each `mcms_plugins check` above prints the
  plugin's identifier, version and checksum, with no error.
- [ ] **19.3 Banner.** Open a public page: the cookie banner shows at the
  bottom with **Reject** and **Accept** looking the same. At 390 px wide
  (DevTools) it spans the screen's width and the buttons share the row.
- [ ] **19.4 Settings.** **MCMS Plugins › Plugin settings › Add**, the
  site and `cookie_consent`: set the message, a privacy policy address
  (`/privacy/`), position **Top** and a background colour. Save; reload
  the page in a new private window: the banner is at the top, with the new
  message, the link and the colour.
- [ ] **19.5 Remembered.** Click **Reject**: the banner closes. Reload:
  it stays closed. In the Console, `MCMS.consent.status()` is
  `"rejected"`.
- [ ] **19.6 Cookie settings link.** In the editor, insert the **Cookie settings link**
  template (from Cookie consent) into the footer and publish.
  Click it on the public page: the banner opens with focus on **Reject**;
  **Escape** closes it and focus returns to the link.
- [ ] **19.7 Analytics waits.** Plugin settings for `analytics`: **Google
  Analytics 4** and the ID `G-TEST12345`. In a new private window, open a
  page with DevTools › Network filtered by `googletagmanager`: nothing
  loads while the banner is open. Click **Accept**: `gtag/js?id=G-TEST12345`
  loads. Reload: it loads at once and the banner stays closed.
- [ ] **19.8 Plausible at once.** Set the service to **Plausible** and the
  ID to your domain: in a new private window `plausible.io/js/script.js`
  loads before any choice, with `data-domain`. (Clear the setting, or turn
  the plugin off, after the test.)
- [ ] **19.9 Bad ID.** Set the service to **Google Analytics 4** and the
  ID to `hello`: nothing loads and the Console says the ID is not a ga4
  site ID.
- [ ] **19.10 Countdown.** Insert the **Countdown** template,
  set the Time element's **Datetime** to a time a few minutes ahead (for
  example `2026-12-31T18:05:00+03:00`) and publish: the page shows days,
  hours, minutes and seconds, counting down each second; at 390 px the
  four boxes share one row.
- [ ] **19.11 Countdown ends.** Set the **Datetime** to a time in the past
  and publish: the page shows "The offer has ended." (from **Plugin
  options**). Clear the options: it shows the plugin's **Text when it
  ends**.
- [ ] **19.12 Without JavaScript.** With JavaScript off (DevTools ›
  Command menu › Disable JavaScript), the countdown shows its text
  (`1 January 2027`) and no banner appears.

---

## 20. Charts, Back to Top 1.2.0 and plugin requirements

Unzip the plugins delivery as for section 19; it also holds
`mcms-plugin-charts` and `mcms-plugin-back-to-top` (whose plugin is in its
`plugin` folder). Install and turn on both:

```bash
uv run python manage.py mcms_plugins install ../mcms-plugins/mcms-plugin-charts --activate
uv run python manage.py mcms_plugins install ../mcms-plugins/mcms-plugin-back-to-top/plugin --activate
```

- [ ] **20.1 Requirement.** Copy `mcms-plugin-charts` to `charts-test`, set
  its `"requires_mcms"` to `">=9.0.0"` and run `uv run python manage.py
  mcms_plugins check ../mcms-plugins/charts-test`: refused, saying it needs
  MCMS >=9.0.0 and this site runs 0.3.0. Set it to `"9"`: refused, naming
  `requires_mcms`. Delete the copy.
- [ ] **20.2 Bar chart.** Insert the **Bar chart** template and publish:
  the public page shows four bars and a **Show data** button; the list
  itself is hidden. Hover a bar: a tooltip shows `Guides: 8 posts`.
- [ ] **20.3 Keyboard.** Tab to the chart (one stop), then the arrow keys
  move between bars with the tooltip following; **Tab** leaves the chart.
- [ ] **20.4 Show data.** **Show data** shows the list under the chart
  (the button becomes **Hide data**); click again to hide it.
- [ ] **20.5 Phone.** At 390 px wide, the bars of a chart with long labels
  (change one label to `Events and meetups in East Africa`) are drawn
  horizontally and nothing scrolls sideways.
- [ ] **20.6 Filter.** Insert **Chart that filters** and publish. Click
  **Guides**: only the two Guides articles stay, the other bars fade, and
  "Showing 2 of 5: Guides" appears with **Show all**. Click **Guides**
  again (or **Show all**): all five articles come back.
- [ ] **20.7 Link.** On the bar chart's List, add `; link=/blog/?category={label}`
  to **Plugin options** and publish: clicking **News** opens
  `/blog/?category=News`.
- [ ] **20.8 Line and donut.** Insert **Line chart** and **Donut chart**.
  The line chart's legend shows 2025 (solid) and 2026 (dotted); clicking
  2025 hides that line, and clicking again shows it. The donut shows
  `100%` in its centre and a legend with each share.
- [ ] **20.9 Your data (optional).** Repeat the bar chart's List item over
  a data source of the demo (data context **Internal**), with **Plugin
  options** `label=--row.<field>--; value=--row.<number field>--`: one bar
  per record.
- [ ] **20.10 Back to Top settings.** Plugin settings for
  `pixel_back_to_top`: label `Nach oben`, side **Left**, appears after
  `0.5`. On a long page the button appears on the left after half a
  screen, and its tooltip says "Nach oben".
- [ ] **20.11 Above the banner.** With cookie_consent on, in a new private
  window at 390 px, scroll down: the button sits above the cookie banner.
  Click **Reject**: the button moves down to the corner.
- [ ] **20.12 Store requirement (optional, needs a store index you
  control).** A release with `"requires_mcms": ">=9.0.0"` shows **Needs
  MCMS >=9.0.0** in **Plugin store** and has no **Install** button.

---

## 21. Tabs, slider and gallery

Unzip the plugins delivery as for section 19 and install and turn on
`mcms-plugin-tabs`, `mcms-plugin-slider` and `mcms-plugin-gallery`
(`mcms_plugins install ../mcms-plugins/mcms-plugin-<name> --activate`).
Reinstall `mcms-plugin-charts` too (1.0.1).

- [ ] **21.1 Tabs.** Insert the **Tabs** template and publish: three tabs,
  one panel shown. Click **Business**: its panel shows. With the keyboard,
  **Tab** to the chosen tab and press **→**: the next tab is chosen and its
  panel shown.
- [ ] **21.2 Accordion on phones.** At 390 px wide the same tabs are an
  accordion with the first panel open; back at full width they are tabs
  again.
- [ ] **21.3 Accordion.** Insert the **Accordion** template and publish:
  all four questions closed. Open two: both stay open (`multiple=yes`).
  Remove `multiple=yes` from **Plugin options** and publish: opening one
  closes the other.
- [ ] **21.4 Link to a panel.** Open the page at `…#<id of the Enterprise
  panel>` (the panel element's id in the editor): the Enterprise tab is
  chosen.
- [ ] **21.5 Without JavaScript.** With JavaScript off, every panel shows
  under its heading, the slides scroll sideways and the galleries keep
  their layout.
- [ ] **21.6 Slider.** Insert the **Image slider** template, replace two
  images with library images and publish. The arrows and dots move between
  slides, swiping works on a phone (or DevTools' touch mode), and after the
  last slide **→** goes back to the first (`loop=yes`).
- [ ] **21.7 Autoplay.** Add `; autoplay=3` to its **Plugin options** and
  publish: it moves every 3 seconds, stops while the pointer is over it,
  and the pause button stops it. With DevTools › Rendering › *Emulate CSS
  prefers-reduced-motion: reduce*, reload: it does not move.
- [ ] **21.8 Cards.** Insert the **Card slider**: three cards at full
  width, one on a phone.
- [ ] **21.9 Gallery.** Insert **Gallery (grid)**, replace the images with
  library images (with alt text) and publish. Click an image: the lightbox
  shows it large with its caption and "1 of 6"; **→**, **←** and swiping
  move; **Escape** closes it and focus returns to the image.
- [ ] **21.10 Layouts.** Insert **Gallery (masonry)** and **Gallery
  (justified)** with library images: columns with images at their own
  heights, and rows of equal height filling the width. At 390 px: two
  columns, and nothing scrolls sideways.
- [ ] **21.11 Single image.** Insert **Image with lightbox**: it opens alone
  (no counter, no arrows).
- [ ] **21.12 Charts 1.0.1.** In the **Chart that filters** template
  (section 20.6), clicking **Guides** now also hides the other articles in
  themes whose Articles have their own layout.

---

## 22. Hidden elements (0.3.1), pricing, testimonials, sharing and maps

Unzip the plugins delivery as for section 19 and install and turn on
`mcms-plugin-pricing`, `mcms-plugin-testimonials`, `mcms-plugin-share` and
`mcms-plugin-map` (`mcms_plugins install ../mcms-plugins/mcms-plugin-<name>
--activate`). Keep cookie consent and the slider on.

- [ ] **22.1 Hidden stays hidden.** In the editor, add a Stack with a
  Paragraph and publish. In the public page's DevTools, add the `hidden`
  attribute to the Stack: it disappears, although the theme gives Stacks
  `display: flex`.
- [ ] **22.2 Pricing.** Insert the **Pricing table** template and publish:
  three cards with their buttons on one line, the middle one with a border
  and **Most popular**. Choose **Yearly**: every price changes to the yearly
  one and "Billed … once a year" appears; **Monthly** changes them back.
  At 390 px the cards are stacked.
- [ ] **22.3 Testimonials.** Insert **Testimonials** and **Testimonial
  (large quote)**: three cards with stars (the third with four and a half),
  and one large centred quote. With a screen reader (or DevTools'
  accessibility pane) the stars read "Rated 4.5 out of 5".
- [ ] **22.4 Quotes in a slider.** In the Testimonials group, change
  **Plugin** from `testimonials` to `slider` and set **Plugin options** to
  `per_view=2`: the quotes become a slider of cards, two at a time.
- [ ] **22.5 Share.** Insert **Share buttons** and publish: WhatsApp, X,
  Facebook, LinkedIn, Email and Copy link. Each network opens in a new tab
  with the page's address filled in; **Copy link** says "Link copied" (on
  https or localhost). On a phone, **Share…** opens the phone's share
  sheet. With JavaScript off, the share element is not shown.
- [ ] **22.6 Map waits.** Insert the **Map** template and publish. With
  DevTools › Network open, reload: nothing from `openstreetmap.org` loads
  until you click **Show map**; then the map shows Kenyatta Avenue in the
  same space, without the page jumping.
- [ ] **22.7 Map after consent.** In the plugin settings for `map`, tick
  **Load at once after cookie consent**. In a new private window, the map
  waits while the cookie banner is open, and loads when you click
  **Accept**.
- [ ] **22.8 Google.** Set **Plugin options** to `provider=google;
  query=Kenyatta Avenue, Nairobi`: **Show map** loads Google Maps.

---

## 23. The theme store in MCMS (M14a)

The store itself comes in M14b; these tests use a package exported from
your own installation. Run `uv run python manage.py migrate` first
(migration `mcms_themestore.0001`). The packages below declare
`--requires ">=0.3.0"`, because store themes will ask for 0.4.0.

- [ ] **23.1 Superusers only.** As a superuser, the admin has **MCMS Theme
  store › Store themes**, and **Theme store** above **MCMS Design ›
  Themes**. As a member of "MCMS Editors", neither appears.
- [ ] **23.2 No store yet.** **Store themes › Theme store** says the store
  could not be read (it does not exist until M14b), without an error page.
  With `MCMS_THEME_STORE_URL = None`, it says the store is turned off.
- [ ] **23.3 Export.** Export the Business baseline and your home page:

  ```bash
  uv run python manage.py mcms_theme export-package baseline-business \
      --output ../theme-test --release 1.0.0 --identifier studio-test \
      --name "Studio test" --author "Test" --requires ">=0.3.0" \
      --site 1 --pages home
  ```

  It writes `manifest.json`, `theme.json`, `layouts/`, `pages/`, a README
  and a CHANGELOG, and prints a `sha256`, or what the package still needs
  (for example a picture that is not from Unsplash: replace it, or leave
  the page out, and run the check below).
- [ ] **23.4 Check.** `uv run python manage.py mcms_theme check-package
  ../theme-test` prints `studio-test 1.0.0: OK`, the counts and the
  `sha256`. Add a file `../theme-test/notes.txt`: the check refuses it by
  name. Delete it again.
- [ ] **23.5 Install.** `uv run python manage.py mcms_theme install-package
  ../theme-test`: **Store themes** lists *Studio test 1.0.0*, installed as
  the theme `studio-test`, from a "Package file (not reviewed)". Running
  the command again says it is installed already.
- [ ] **23.6 Beside, never over.** In the theme editor, change a colour of
  `studio-test` and save. Set `"version": "1.1.0"` in
  `../theme-test/manifest.json` and install again: a second theme,
  `studio-test-1-1-0` ("… 1.1.0"), appears; `studio-test` keeps your
  colour.
- [ ] **23.7 Starter plan.** On *Studio test 1.0.0*, click **Load
  starter…** and choose site 1: it lists the layout and the page; those
  whose names or addresses are taken are shown with their new ones
  (`main-2`, `/home/`).
- [ ] **23.8 Load.** Tick **Use … on example.com**, leave **Publish**
  unticked, and **Load the starter**: the message lists what was added; the
  pages are drafts in **Pages**; your own pages and layouts are unchanged;
  the site now uses the theme.
- [ ] **23.9 Command.** `uv run python manage.py mcms_theme starter
  studio-test@1.0.0 --site 1 --dry-run` lists what would be added and adds
  nothing.
- [ ] **23.10 Deleting.** Delete the theme `studio-test-1-1-0` in **MCMS
  Design › Themes**: its row leaves **Store themes** too.

## 24. The theme store and its themes (M14b, after 0.4.0 is released)

The store's workflows install the released MCMS, so run this section after
**0.4.0** is tagged and published, and after the plugins the themes use
(Countdown, Gallery, Pricing, Share, Tabs, Testimonials) are listed in the
plugin store. You need the `mcms-themes` and
`mcms-theme-store` repositories pushed (see their READMEs) and GitHub Pages
on for the store (**Settings › Pages › Source: GitHub Actions**).

- [ ] **24.1 The themes check.** The *Check the themes* run of
  `mcms-themes` passes and prints six digests; they equal the `sha256`
  values in `store-index-entries.json`.
- [ ] **24.2 Listing by pull request.** In `mcms-theme-store`, a pull request
  that puts the six entries in `index.json` (commit: the pushed commit of
  `mcms-themes`) passes *Check the index*: both jobs green; its **previews**
  artifact opens (`index.html`) with six screenshots, and each theme's
  Home, About and Contact pages link to each other.
- [ ] **24.3 Published previews.** After merging, *Publish the previews*
  passes and <https://7th-pixel-studio.github.io/mcms-theme-store/> lists
  the six themes with screenshots.
- [ ] **24.4 The admin store.** On a site with no theme store settings,
  **MCMS Theme store › Store themes › Theme store** lists the six themes
  with their desktop screenshots (use **Refresh** if it was opened before).
- [ ] **24.5 Preview.** **Preview** on *Editorial*: the pages show in the
  frame; **Phone** narrows it and the menu becomes the phone menu; the
  frame's links move between Home, About and Contact; nothing outside the
  frame changes.
- [ ] **24.6 Install and starter.** Install *Portfolio*: a page lists the
  Gallery plugin ("will be installed from the plugin store"); **Install
  the plugins and the theme**. Then **Load starter…** into site 1 with
  **Use** and **Publish** ticked: `/`, `/work/`, `/work/harbour/`,
  `/studio/` and `/contact/` (or their new addresses, if taken) show the
  pages in the Portfolio theme, on a phone and a desktop, and the Work
  pictures open in the lightbox.
- [ ] **24.7 Command line.** `uv run python manage.py mcms_theme store`
  lists the six themes as installable or installed;
  `uv run python manage.py mcms_theme install-store minimal` installs
  *Minimal*.

## 25. Theme starters, shared sections, templates and plugins (M14c, before 0.4.0)

You need the `mcms-themes` folder from the delivery beside the project
(`../mcms-themes`), `MCMS_PLUGINS_ROOT` set, and the plugin zips (Tabs,
Testimonials) from M13b. Run on a test database.

- [ ] **25.1 Check.** `uv run python manage.py mcms_theme check-package
  ../mcms-themes/business`: OK, "5 page(s), 2 shared section(s), 6
  template(s)", and the lines `plugin: testimonials >=1.0.0 (plugin store)`
  and `plugin: tabs >=1.0.0 (plugin store)`. All six folders pass.
- [ ] **25.2 No plugins needed.** `mcms_theme install-package
  ../mcms-themes/minimal` installs; **Load starter…** on site 1 with **Use**
  and **Publish**: five pages, two layouts and the shared section
  `elsewhere` (in **MCMS Sections**, published). The footer shows its links
  on every page; edit the section, publish, and every page changes.
- [ ] **25.3 Missing plugins are listed.** `mcms_theme install-package
  ../mcms-themes/business` (Tabs and Testimonials not installed) refuses and
  lists both; until they are in the plugin store, as "cannot be provided".
  Nothing is installed.
- [ ] **25.4 Turned on with the theme.** Install the Tabs and Testimonials
  zips with `mcms_plugins install` and leave them off. The same command now
  says each "will be turned on"; with `--with-plugins` it turns them on and
  installs the theme.
- [ ] **25.5 Renamed sections.** Create a shared section `contact-band` on
  site 1, then load Business's starter there: the plan lists
  `contact-band-2`; afterwards your section is unchanged, and the Main
  layout places `contact-band-2`.
- [ ] **25.6 Theme templates.** On site 1 (using Business), open a page in
  the editor: **Templates** lists "Service with picture", "Figures band" and
  the others, marked "Business theme". Add one; change its text; the
  template itself is unchanged. On a site using another theme they are not
  offered.
- [ ] **25.7 Starter warning.** Turn Tabs off; **Load starter…** for
  Business warns that Tabs is not installed or not on (the starter still
  loads, and the Services questions show open, without the accordion).
- [ ] **25.8 Export.** `mcms_theme export-package business --output
  ../business-export --release 1.1.0 --site 1 --pages home,services`: the
  folder has `sections/contact-band-2.json` (or `contact-band.json`),
  `templates/`, and the manifest lists `testimonials` and `tabs` with
  `>=` their installed versions; `check-package` passes.
- [ ] **25.9 Each starter looks right.** Load every theme's starter into a
  fresh site, published, and look at each page on a phone and a desktop:
  Editorial's story uses the reading layout with the author box and
  newsletter; Portfolio's case study uses its own layout; Community's
  countdown counts down; Product's pricing switches between monthly and
  yearly.

---

## Recording a run

Copy this into the release issue or pull request.

```text
Version / commit:
Date:
Tester:
Browsers (version): Chrome      Firefox      Safari      Edge
Database: SQLite / PostgreSQL

Sections run: 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25
Failed tests (id, browser, what happened, error id):

Notes:
```

A failed test is reported as an issue before the release, with the steps
from this file and what happened instead.
