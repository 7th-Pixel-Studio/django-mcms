# mcms.files

The file library: images, documents and media uploaded by editors, in
folders, with alt text and a focal point for images; the file picker used by
the editor (image, video and audio sources); smaller copies of images for
`srcset`; and where the bytes are kept.

## Settings

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_FILES_STORAGE_ROOT` | required | Folder where uploaded files are kept |
| `MCMS_FILES_BASE_URL` | required | URL the folder is served at (by your web server, or Django's static/media serving in development) |
| `MCMS_FILES_MAX_UPLOAD_SIZE` | 20 MiB | Largest accepted upload |
| `MCMS_FILES_ALLOWED_EXTENSIONS` | see below | Replaces the list of accepted extensions (lower case, with the dot) |
| `MCMS_FILES_ALLOW_SVG` | `False` | Also accept `.svg` (only if every uploader is trusted: an SVG can run scripts) |
| `MCMS_IMAGE_WIDTHS` | `(480, 800, 1200, 1600, 2400)` | Widths of the smaller copies of images, in pixels |
| `MCMS_IMAGE_QUALITY` | `80` | WebP quality of the copies, 1 to 100 |
| `MCMS_IMAGE_MAX_PIXELS` | `50_000_000` | Larger images (width × height) are stored but not read: no size, no copies |

## Upload checks

Every upload (admin and picker) is checked before anything is stored, and
refused with a message the uploader can read:

- a file name is required;
- the **extension** must be allowed. The type is decided from it, never from
  the `Content-Type` the browser sends. By default: images (`.jpg`, `.jpeg`,
  `.png`, `.gif`, `.webp`, `.avif`, `.ico`), documents (`.pdf`, `.txt`,
  `.csv`, Office and OpenDocument files, `.rtf`), video (`.mp4`, `.webm`,
  `.mov`, `.m4v`, `.ogv`), audio (`.mp3`, `.wav`, `.ogg`, `.oga`, `.m4a`,
  `.aac`, `.flac`), fonts (`.woff`, `.woff2`, `.ttf`, `.otf`) and `.zip`.
  HTML, JavaScript and SVG are refused: a browser would run them;
- the size must be within `MCMS_FILES_MAX_UPLOAD_SIZE`.

Files are stored under a random name (`<uuid>.<ext>`); the original name is
kept in the record.

## The library (admin)

**MCMS Files › Files** shows the files as a grid with previews, search and
filters (folder, status, category). **Upload files** uploads several at
once, into a folder (the folder being looked at, or one typed). A selection
can be moved to another folder (**Move selected**, needs the change
permission). Deleting (one, or a selection) removes the record, the bytes
and an image's copies, and needs the delete permission.

A file's page shows its details and URL, and, for users who may change
files, a **Details** form:

- **Alt text**: what an image shows, for people who cannot see it. A page
  uses it where an image is placed with empty alt text of its own; an image
  placed with alt text keeps its own. Leave it empty for decorative images.
- **Folder**: see below.
- **Focal point**: click the most important part of the image. When a page
  shows the image cropped to another shape (`object-fit: cover` and a fixed
  size or `aspect-ratio`), that part stays in view.

Images also show their dimensions and how many smaller copies they have.

### Folders

A folder is a path such as `blog/2026`, stored on each file (`""` is the
top level). There is no folder table: a folder exists while a file is in
it, or in a folder inside it. Names keep their case; spaces around names
and empty parts are dropped (`" Blog / 2026/"` is `Blog/2026`). A name may
not be `.` or `..`, be longer than 60 characters, or contain
`\ < > : " | ? *` or control characters. Folders only organise the
library: a file's URL does not change when it moves.

## Images: sizes and smaller copies

With Pillow installed (`pip install "django-mcms[images]"`), each uploaded
JPEG, PNG or WebP image gets smaller copies in WebP, one for each width in
`MCMS_IMAGE_WIDTHS` narrower than the image, stored under
`renditions/<file id>/<width>w.webp` next to the files. The original is
never changed. GIF images get their size only (they may be animated); SVG,
ICO and AVIF images are shown as they are. Photos with an orientation tag
are measured and copied turned, as browsers show them.

Pages then write, for an `<img>` whose `src` is a library file (see
[The HTML MCMS renders](../API/frontend.md#images)):

- `srcset` (the copies and the original) and `sizes="auto, 100vw"`;
- `width` and `height`, so the page does not move while images load;
- the file's alt text, when the element's own is empty;
- its focal point, as `--mcms-focal`.

An image that cannot be read (damaged, or larger than
`MCMS_IMAGE_MAX_PIXELS`) is still stored and shown at its original size;
the reason is logged to `mcms.files.images`. Without Pillow, images are
shown at their original size and the system check `mcms_files.I001` says
so. `manage.py mcms_images rebuild` makes the sizes and copies of images
uploaded before Pillow was installed, or after the settings change.

## The picker

The editor's file picker uses two endpoints (editors only), under
`admin/files/`:

| URL | Does |
| --- | --- |
| `GET picker/?search=&category=&folder=&page=` | Files, newest first, 24 a page: `{results: [{id, name, url, category, folder, alt_text, width, height}], folders, pagination}`. `folder`: empty for every file, `/` for the top level, or a folder with the folders inside it |
| `POST picker/upload/` (`file`, `folder`) | Checks and stores one file in the folder; returns it, or `{"error": …}` with status 400 |

Categories: `image`, `video`, `audio`, `document`. The picker has a folder
menu; uploads go into the folder chosen. In the page editor, choosing an
image for an image element without alt text also fills in the file's alt
text, which the editor can change.

`FilePickerWidget(category="image")` puts the picker next to a text input in
your own admin forms. The form's template must include the picker's dialog
once, with `{% include "mcms_files/picker.html" %}`; the widget supports one
picker field per page.

The picker finds its endpoints by URL name, so `mcms.files.urls` may be
included under any prefix. Its template (`mcms_files/picker.html`) also carries the CSRF
token for uploads. Errors (a refused upload, a failed request) are shown in
the picker.

## API

| | |
| --- | --- |
| `File` | A file: name, MIME type, size, storage key, status (`active`, `archived`), category, `alt_text`, `folder`, `focal_x` and `focal_y` (percent), `width` and `height` (images, when known) |
| `FileManager` | `apps.get_app_config("mcms_files").file_manager`: `create(file, content)`, `save(file)`, `rebuild_image(file)`, `archive`, `delete(file_id)`, `purge`, `get_url(storage_key)`, `image_for_url(url)` |
| `FileStorage` | Where bytes are kept: `save`, `open`, `delete`, `exists`, `url`, `key_for_url` (the key behind a URL, or `None`). `LocalFileStorage(root, base_url)` keeps them in a folder and refuses keys that lead outside it |
| `validate_upload`, `mime_type_for` | The upload checks above |
| `mcms.files.folders` | `normalize_folder`, `all_folders`, `subfolders`, `in_folder` (a query) |
| `mcms.files.images` | `process_image`, `renditions_of`, `image_details` (an `ImageDetails`: `srcset`, `sizes`, `width`, `height`, `alt_text`, `focal_point`), `pillow_available` |

`create` stores the bytes, then reads an image's size and makes its copies,
then stores the record (removing the bytes and copies if the record
fails). Errors are `FileError` subclasses: `InvalidFileError` (and
`InvalidFileInfoError`), `FileNotFoundError`, `FileStorageError`.

## Development

```bash
uv run pytest tests/files
```
