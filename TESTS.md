# Manual tests

Step-by-step checks in a browser that MCMS works as a person uses it. They
complement the automated tests (`scripts/check.py`): those prove the code
does what it should; these prove that the admin, the editors and the public
site work together, look right, and feel right.

Run them:

- **before every release** (all sections);
- after a change to the editor, the admin or the public pages (the
  sections it touches, plus [Smoke](#0-smoke-test));
- in each supported browser for sections 3 to 6 and 13: current **Chrome**,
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
   only the permission _mcms_files | file | Can view file_.
4. **MCMS Sites › Site settings**: open (or add) the settings of
   _example.com_, add **editor** to its editors, save.
5. **Destinations › Add destination** three times: _Amboseli_, _Serengeti_,
   _Masai Mara_, each with a summary.

Use a second browser profile (or a private window) for the other users, so
you can stay logged in as the superuser.

---

## 0. Smoke test

A five-minute check that nothing is badly broken.

- [ ] **0.1** Open <http://localhost:8000/demo/>. The Safari demo page shows
      with its theme (colours, fonts) and the three destinations.
- [ ] **0.2** Open <http://localhost:8000/>. The baseline-business home page
      shows.
- [ ] **0.3** Admin › **MCMS Pages › Pages** › **Edit with MCMS** on _Safari
      demo_. The editor opens; the canvas shows the page; the status line is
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
      no MCMS sections. Opening the editor URL answers _403 Forbidden_.
- [ ] **1.3 Editors.** Log in as **editor**. The admin shows MCMS Pages,
      MCMS Layouts, MCMS Design and MCMS Files. It does **not** show MCMS
      Plugins or Site settings. The pages list shows the pages of _example.com_,
      and each opens in the editor.
- [ ] **1.4 Editor removed from the site.** As the superuser, remove
      **editor** from the site's editors. As **editor**, reload the pages list:
      it is empty, and the editor URL answers 403. Add **editor** back.
- [ ] **1.5 View-only files.** Log in as **viewer**. **MCMS Files › Files**
      lists files but offers no delete. Select files and try the _Delete
      selected_ action (if offered): it is refused with _403_ or a message, and
      the files remain.

---

## 2. Pages in the admin

- [ ] **2.1 Add a page.** **MCMS Pages › Pages › Add page**: site
      _example.com_, title _About_, identifier and slug `about`, path `/about/`.
      Save. It appears in the list with an **Edit with MCMS** button.
- [ ] **2.2 Path must start with /.** Edit the page, set the path `about/`,
      save. The form shows "The path must begin with '/'." and nothing is saved.
- [ ] **2.3 Duplicate path.** Add another page with the path `/about/`. The
      form refuses it.
- [ ] **2.4 Path change redirects.** Publish _About_ (see 3.25), then
      change its path to `/about-us/`. Open `/about/`: the browser ends at
      `/about-us/`. **MCMS Pages › Redirects** lists `/about/` → `/about-us/`.
      In the browser's developer tools (_Network_, _Preserve log_), the `/about/`
      response is a 301 with `Cache-Control: max-age=3600`.
- [ ] **2.5 Deleting a redirect.** Delete that redirect. In a private window
      (which has not cached it), `/about/` answers 404. In the first window the
      browser may still follow it from its cache for up to an hour; with the
      developer tools open and _Disable cache_ ticked, it answers 404 too.
- [ ] **2.6 Search engine fields.** Give _About_ a description and the
      language `fr`. Publish, open the page and view its source: `<html
lang="fr">`, a `<meta name="description">` with your text, and a
      canonical link to the page.
- [ ] **2.7 Noindex.** Tick **Noindex**, save. The page source has
      `<meta name="robots" content="noindex">`, and `/sitemap.xml` no longer
      lists it. Untick it again.
- [ ] **2.8 Page title.** The browser tab shows _About | example.com_ (or
      the site's name set under **Sites**).

---

## 3. Page editor

Open _About_ (or a copy of a demo page) with **Edit with MCMS**.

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
      editor: **Select Layout** still shows `main`. Choose _None_: the frame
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
      _Json_, the source `nothing.json` and the Context `x`. The editor's event console shows a
      warning with an error id; the canvas still shows the element (without
      data). After publishing, the public page still renders. Set the data
      context's Type back to _None_.

---

## 4. Data on pages

Uses the demo's **destinations** source.

- [ ] **4.1 List.** On a page, add a **Container** with an **Article**
      holding a **Heading** and a **Paragraph**. Select the article. In **Data
      Context**, choose Type _Internal_: a **Source** list appears. Choose
      _destinations_: **Context** is filled in as `destinations`; change it to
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
      show. Click **+ Order**, choose `title` and _descending_: the order
      reverses (each condition's and sort field's lists fill the panel's
      width, one per line). Click **+ Filter**, choose `title`, _contains_, `a`:
      only destinations with an "a" remain; remove the filter with its **×**.
      Open **Other properties** and add a property of your own (`note`, _Text_):
      the destinations stay on the canvas, the event console shows an
      information message that `note` was ignored, and the property is saved
      with the query (reload the editor to check); remove it.
- [ ] **4.5 Pagination.** Move the data context to the **Container**: set
      the article's Type to _None_, and give the container Type _Internal_,
      Source _destinations_, Context `dests`. Click **+ Pagination**: **Key**
      (`dests`) and **Per page** appear; set Per page to `2`. Give the article
      Type _Context_: its **Source** list offers `dests › items (this page)`;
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
      Type _Internal_, Source _destinations_, Context `d`. Click **+ Lookup**:
      choose the field `title` (only fields that allow a lookup are offered) and,
      in **Insert data…** next to the value, `--url.title--` (group _URL_).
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
      still has one _imported-theme_. Choose it for _example.com_ in Site
      settings first, then replace again: the site still uses it.
- [ ] **6.13 Copy.** Import the file once more, choose **Import a copy**,
      type `Copy 1` as the identifier: refused (lowercase letters, digits and
      `-`), the choice is still shown. Type `imported-copy`: imported as
      _Imported (copy)_.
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
      proxy, see _Deploying_: the proxy's own limit must be above 20 MB.)
- [ ] **7.4 Search and filters.** Search for part of a file name; filter by
      category _Image_. The grid narrows accordingly.
- [ ] **7.5 Details.** Open a file: name, type, size and URL show; the URL
      opens the file.
- [ ] **7.6 Delete.** As the superuser, select two files and delete them.
      The message says "2 file(s) deleted." and opening their URLs answers 404.
- [ ] **7.7 Picker upload.** In the page editor (3.16), upload an image from
      inside the picker. It is selected and appears in the library.
- [ ] **7.8 Picker errors.** In the picker, upload `test.html`. The picker
      shows "Upload failed: …" with the reason, above the files.
- [ ] **7.9 Fresh assets.** In the browser's developer tools, _Network_ tab,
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
      The element has `translate="no"`; Chrome's _Translate_ leaves its text
      alone.
- [ ] **8.7 Responsive.** Narrow the browser window on a demo page. The
      layout follows the theme's breakpoints without horizontal scrolling.
- [ ] **8.8 Your own 404 page.** Add a page _Not found_ at `/not-found/`
      with a heading "Lost?" and a link home; publish it. In the admin, open
      **Site settings**, choose it as **404 page** (the list offers the site's
      pages without parameters), save. `/does-not-exist/` and `/dests/Nowhere/`
      now show "Lost?" with status 404 (the address stays as typed: it is not a
      redirect; check the status in the browser's Network tab). `/sitemap.xml`
      does not list `/not-found/`. Set the 404 page back to _MCMS default page_:
      the default page shows again.

---

## 9. Search

A data context of type _Search_ lists the site's published pages that
contain the words in its source (`--query.q--`: the `q` of the address).

- [ ] **9.1** Make a page `/search/`, add the **Search Results** template
      and publish. (It is a heading and an article with a Search data context,
      source `--query.q--`, context `result`, holding a link `--result.title--`
      to `--result.path--` and a paragraph `--result.excerpt--`.) Opened without
      `?q=`, it shows only the heading.
- [ ] **9.2** In the layout, add the **Search Box** template to the header
      (a GET form to `/search/` with a field `q`). Save.
- [ ] **9.3** On any public page, search for a word from the _About_ page.
      The browser goes to `/search/?q=…`, which lists _About_ with an excerpt
      around the word; the link opens it.
- [ ] **9.4** Search for a word that appears nowhere. Only the heading
      shows; no error.

---

## 10. Forms

- [ ] **10.1** Add the **Contact Form** template to a page and publish. It
      has _Your name_, _E-mail address_ and _Message_ fields and **Send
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
      table **Bundled plugins — part of MCMS, always on** lists _MCMS Form_,
      _MCMS Navigation_ and _MCMS Popup_ (`mcms_form`, `mcms_navigation`,
      `mcms_popup`), version 1.0.0, what each provides, and a green tick.
- [ ] **11.2** As **editor**, MCMS Plugins is not in the admin.
- [ ] **11.3 Store.** **Plugin store** lists _Back to Top_. Install it. It
      is listed under **Installed plugins**, reviewed, and **off**.
- [ ] **11.4 Activate.** Tick **Active**, save. In the editor's
      **Components** tab, **Templates** ends with _Back to Top Link_, with a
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
- [ ] **11.7 Editor scripts of uploaded plugins.** Turn _Sample Notice_ on.
      Its template _Sample Notice_ is offered in the editor and public pages
      show articles with a dashed outline (and "Sample Notice plugin: public
      script loaded." in the browser console). The editor shows **no** purple
      badge. Tick **Allow editor scripts**, reload the editor: the badge
      "Sample Notice: editor script loaded" appears bottom left.
- [ ] **11.8 Dependencies.** Upload `sample_notice_dark-1.0.0.zip`. With
      _Sample Notice_ off, turning _Sample Notice Dark_ on is refused, naming
      `sample_notice`. With both on (articles turn dark), turning _Sample
      Notice_ off is refused with a message naming _Sample Notice Dark_.
- [ ] **11.9 Remove.** Remove _Sample Notice Dark_, then _Sample Notice_.
      They leave the list, their template leaves the editor, and public pages
      no longer load their files.

---

## 12. Several sites (optional)

Needs a settings change: in `mcms-demo/mcms_demo/settings.py`, comment out
`SITE_ID = 1` and restart the server. `localhost` and `127.0.0.1` then act
as two sites.

- [ ] **12.1** **Sites › Sites**: rename _example.com_ to `localhost`; add a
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
_example.com_ (put the original back at the end).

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
- [ ] **13.4 Reduced motion.** Turn on reduced motion (Windows: _Settings ›
      Accessibility › Visual effects › Animation effects_ off; macOS: _System
      Settings › Accessibility › Display › Reduce motion_; or Chrome DevTools ›
      Rendering › _Emulate CSS media feature prefers-reduced-motion_). Reload:
      everything is shown at once, nothing moves, cards do not lift. Turn it
      off again.
- [ ] **13.5 Without JavaScript.** Disable JavaScript for the site (DevTools
      › Settings › Debugger › _Disable JavaScript_) and reload: every element
      is visible (the animations play once, on load). Enable it again.
- [ ] **13.6 Element animation.** Open the home page in the editor and
      select the quote. Its properties have **Effects** and **Animation**
      sections below **Style**, and the `motion` fields are not listed with the
      other fields. **Animation** lists the theme's animations. Choose
      `zoom-in`: the canvas plays it; **Play** plays it again. Type `fast` as
      the **Delay**: the field is outlined in red and nothing is saved; type
      `200ms`: it is saved. Set **Plays** to _Repeat continuously_: it keeps
      playing. Set the animation back to **None**.
- [ ] **13.7 Element effects.** With the quote selected, tick `raised` under
      **Effects**: the quote gets a shadow on the canvas. Add a property under
      **Style › Properties** (`padding` = `var(--space-lg)`): the shadow stays
      (the effect is kept). Untick `raised`; publish and check the public page.
- [ ] **13.8 Theme editor: animations.** **Edit with MCMS** on a copy of
      _Business_ (clone it as in 6.1). The tree has **Animations** and
      **Effects**. The sample page ends with an **Animations** section (a card
      per animation) and an **Effects** section (a card per effect). Open
      `rise-in`: its keyframes `from` and `to` are listed with their
      properties. **Play on the sample page** scrolls to its card and plays
      it. Change `opacity` under `from` to `0.3`: the card plays from a
      half-visible start (after **Play**). **Add keyframe** `50%`, then **Add
      property** `transform` = `translateY(-0.5rem)`: the card overshoots on
      **Play**. Undo (Ctrl+Z) removes the change.
- [ ] **13.9 Theme editor: add and delete.** **Add Animation** `pop-in`,
      starting from _Zoom in_: it appears in the tree, selected, and on the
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
      (title _Members_), open it in the editor, add a paragraph "Welcome,
      --viewer.name--", publish. In the admin, open the page: under **Who can
      see this page** choose _Members of groups_, Groups `Members`, leave
      _Ask guests to sign in_, save. The list's **Who can see it** column says
      _Members of groups: Members_.
- [ ] **14.2 Guest.** As a guest, open <http://localhost:8000/members/>: you
      are sent to the sign-in page. Sign in as **member**: you come back to
      `/members/` and see "Welcome, member". (DevTools › Network: the page's
      `Cache-Control` says `private`.)
- [ ] **14.3 Not a member.** Sign in as **plain** and open `/members/`: a
      "No access" page in the site's theme (status 403), without the page's
      content.
- [ ] **14.4 Other answers.** Set the page to _Send them to another page_
      with no path: saving is refused (name the page by its path). Set `/`:
      a guest opening `/members/` lands on the home page with
      `?next=%2Fmembers%2F`. Set _Answer 'page not found'_: a guest gets the
      404 page. Set _Ask guests to sign in_ again.
- [ ] **14.5 Sitemap and search.** <http://localhost:8000/sitemap.xml>
      does not list `/members/`; searching for "Members" (its title; section 9)
      does not find it.
- [ ] **14.6 Elements.** On the home page (`/`), select the quote, open
      **Access**: choose _Signed-in visitors_: the quote gets a dashed outline.
      Add a paragraph "Sign in to read the quote" with _Guests only_. Choose
      _Members of groups_ on the closing section with Groups `Members`. Publish.
      As a guest: the paragraph shows, the quote and closing section do not.
      As **plain**: the quote shows, the paragraph and closing section do not.
      As **member**: the quote and closing section show.
- [ ] **14.7 Preview as.** In the editor, **Preview as** _A guest_: the
      quote and closing section disappear from the canvas and the guest
      paragraph stays; _A member of Members_: the closing section is back;
      _Everyone (editing)_: everything shows. Editing still works in each.
- [ ] **14.8 A rule that is not complete.** Choose _Members of groups_ on
      an element and leave Groups empty: the status bar warns that its access
      rule is not valid; on the public page the element is hidden for
      everyone. Set it back to _Everyone_.
- [ ] **14.9 Condition (developers, optional).** Add to the demo's
      `settings.py` `MCMS_VIEWER_CONTEXT = "mcms_demo.views.viewer_fields"`
      with, in `mcms_demo/views.py`,
      `def viewer_fields(request): return {"tier": "gold" if request.user.get_username() == "member" else "free"}`.
      Restart. Set an element to _Visitors matching a condition_, field `tier`,
      _is_, `gold`, and add a paragraph "Tier: --viewer.tier--". **member**
      sees the element and "Tier: gold"; *Members*plain\*\* sees "Tier: free" only.
      Remove the setting afterwards.
- [ ] **14.10 A field for members only (developers, optional).** In
      `mcms_demo/apps.py`, give the demo's destinations source
      `field_access={"summary": AccessRule(Audience.SIGNED_IN)}` (from
      `mcms.core.access`). On a page listing destinations with their summary: a
      guest sees the titles without summaries, a signed-in visitor sees both.
      A query filtering on `summary` fails for guests (the element falls back,
      with a warning) and works for signed-in visitors. Remove the change
      afterwards.

Afterwards, set the home page's elements back to _Everyone_ (or reload the
database).

---

## Recording a run

Copy this into the release issue or pull request.

```text
Version / commit:
Date:
Tester:
Browsers (version): Chrome      Firefox      Safari      Edge
Database: SQLite / PostgreSQL

Sections run: 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14
Failed tests (id, browser, what happened, error id):

Notes:
```

A failed test is reported as an issue before the release, with the steps
from this file and what happened instead.
