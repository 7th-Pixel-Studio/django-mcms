# URLs

## Your URLconf

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/editor/", include("mcms.editor.urls")),
    path("admin/files/", include("mcms.files.urls")),
    path("admin/", admin.site.urls),
    # your own URLs
    path("", include("mcms.urls")),  # last
]
```

- `mcms.urls` matches every path: put it **last**.
- Optional: `handler404 = "mcms.views.not_found"` (in the root URLconf, next
  to `urlpatterns`) shows the site's 404 page for every missing URL, also
  those of your own views. MCMS's pages use it already.
- The editor and files URLs may live under any prefix; MCMS finds them by
  name (`mcms_editor:…`, `mcms_files:…`). Put them before `admin/`, whose
  catch-all would otherwise answer them.

## Public URLs (`mcms.urls`)

| Path | Name | Answers |
| --- | --- | --- |
| `/sitemap.xml` | `mcms-sitemap` | Published, indexable pages of the request's site (no paths with parameters) |
| `/robots.txt` | `mcms-robots` | Allows everything; points to the sitemap |
| `/forms/<handler>/` | `mcms-form` | POST only: a form submission for a registered form handler |
| `/_mcms/plugins/<identifier>/<version>/<path>` | `mcms-plugin-asset` | A declared script or style of a plugin that is on |
| any other path | `mcms-page` | The published page, a redirect (301/302), or the site's 404 page with status 404 |

A page is found by, in order: exact path; a redirect from that path; paths
with parameters, most specific first. A path without its trailing slash is
redirected when the path with it has a page.

Forms answer with a redirect to `next` (or the page) plus `?form=sent` or
`?form=error`; with `Accept: application/json`, with
`{"ok": bool, "message": str, "errors": {field: problem}}`.

## Editor (`mcms.editor.urls`, namespace `mcms_editor`)

Pages, for editors of the object's site (others: 403; not logged in: the
admin login):

| Path | Name |
| --- | --- |
| `pages/<page id>/edit/` | `page_edit` |
| `layouts/<layout id>/edit/` | `layout_edit` |
| `sections/<section id>/edit/` | `section_edit` |
| `themes/<theme id>/edit/` | `theme_edit` |

Endpoints the editor's JavaScript calls (POST, JSON body, JSON answer):

| Path | Name | Body |
| --- | --- | --- |
| `tree/<page id>/` | `tree-operation` | `{"operation": …}` plus its arguments |
| `layout/<layout id>/` | `layout-operation` | `{"operation": …}` plus its arguments |
| `section/<section id>/` | `section-operation` | `{"operation": …}` plus its arguments |
| `theme/<theme id>/` | `theme-operation` | `{"section": …, "theme": {…}}` |

Answers are `{"ok": true, …}` or
`{"ok": false, "error", "code", "error_id", "events"}` with status 400,
401, 403, 404, 405, 422 or 500. Operations, answers and codes:
[mcms.editor](../Packages/editor.md#endpoints). These endpoints serve the
editor; they are documented so they can be tested and debugged, and may
change in minor releases.

## Files (`mcms.files.urls`, namespace `mcms_files`)

For editors only:

| Path | Name | Answers |
| --- | --- | --- |
| `picker/?search=&category=&page=` | `file_picker` | `{"results": [{"id", "name", "url", "category"}], "pagination": {…}}`, newest first, 24 a page |
| `picker/upload/` | `file_picker_upload` | POST `file`: the stored file, or `{"error": …}` with status 400 |
