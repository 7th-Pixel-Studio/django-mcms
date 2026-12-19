# mcms.files

The file library: images, documents and media uploaded by editors, the file
picker used by the editor (image, video and audio sources), and where the
bytes are kept.

## Settings

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_FILES_STORAGE_ROOT` | required | Folder where uploaded files are kept |
| `MCMS_FILES_BASE_URL` | required | URL the folder is served at (by your web server, or Django's static/media serving in development) |
| `MCMS_FILES_MAX_UPLOAD_SIZE` | 20 MiB | Largest accepted upload |
| `MCMS_FILES_ALLOWED_EXTENSIONS` | see below | Replaces the list of accepted extensions (lower case, with the dot) |
| `MCMS_FILES_ALLOW_SVG` | `False` | Also accept `.svg` (only if every uploader is trusted: an SVG can run scripts) |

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
filters (status, category). **Add** uploads several files at once. A file's
page shows its details and URL. Deleting (one, or a selection) removes the
record and the bytes and needs the delete permission.

## The picker

The editor's file picker uses two endpoints (editors only), under
`admin/files/`:

| URL | Does |
| --- | --- |
| `GET picker/?search=&category=&page=` | Files, newest first, 24 a page: `{results: [{id, name, url, category}], pagination}` |
| `POST picker/upload/` (`file`) | Checks and stores one file; returns it, or `{"error": …}` with status 400 |

Categories: `image`, `video`, `audio`, `document`.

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
| `File` | A file: name, MIME type, size, storage key, status (`active`, `archived`), category |
| `FileManager` | `apps.get_app_config("mcms_files").file_manager`: `create(file, content)`, `archive`, `delete(file_id)`, `purge`, `get_url(storage_key)` |
| `FileStorage` | Where bytes are kept: `save`, `open`, `delete`, `exists`, `url`. `LocalFileStorage(root, base_url)` keeps them in a folder and refuses keys that lead outside it |
| `validate_upload`, `mime_type_for` | The upload checks above |

`create` stores the bytes, then the record (removing the bytes if the record
fails). Errors are `FileError` subclasses: `InvalidFileError` (and
`InvalidFileInfoError`), `FileNotFoundError`, `FileStorageError`.

## Development

```bash
uv run pytest tests/files
```
