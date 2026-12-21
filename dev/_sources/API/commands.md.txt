# Commands

Run with `python manage.py <command>`. All of them exit with an error
status and a message when they fail.

## mcms_seed

Starter content: seed bundles of a theme, layouts and pages.

| Usage | Does |
| --- | --- |
| `mcms_seed list` | The bundles that can be loaded: built-in ones, then `MCMS_SEED_DIRS` |
| `mcms_seed load BUNDLE [--site SITE] [--activate-theme]` | Loads a bundle into a site (id or domain; default `SITE_ID`). Skips what exists; `--activate-theme` makes its theme the site's |

Loading is all or nothing: if any part fails, nothing is saved.

## mcms_theme

| Usage | Does |
| --- | --- |
| `mcms_theme check [THEME …] [--errors-only]` | Checks themes: files (`path/to/theme.json`) or stored identifiers; none means every stored theme |
| `mcms_theme export THEME [--output FILE]` | Writes a stored theme's file (to the terminal without `--output`) |
| `mcms_theme import FILE [--replace \| --as-copy IDENTIFIER [--name NAME]]` | Imports a theme file. If its identifier is taken: `--replace` gives that theme the file's design (it keeps its sites and active flag), `--as-copy` imports it under another identifier (name: `--name`, or the file's followed by "(copy)"); without either, nothing is saved |

Exits with an error status when a theme has errors (`check`), or when an
import is refused; the checker's errors are listed, each with its place in
the file.

## mcms_reindex

| Usage | Does |
| --- | --- |
| `mcms_reindex` | Rebuilds the search text of every published page (after an upgrade) |

## mcms_images

| Usage | Does |
| --- | --- |
| `mcms_images rebuild` | Reads every library image's size and makes its smaller copies again (after installing Pillow, or changing `MCMS_IMAGE_WIDTHS` or `MCMS_IMAGE_QUALITY`) |
| `mcms_images rebuild --missing` | Only images whose size is not known yet |
| `mcms_images status` | How many images have a size and copies |

`rebuild` needs Pillow (`pip install "django-mcms[images]"`). Images that
cannot be read are listed and keep being shown at their original size.

## mcms_plugins

| Usage | Does |
| --- | --- |
| `mcms_plugins list` | Bundled and installed plugins, with version and state |
| `mcms_plugins check PACKAGE [--path FOLDER]` | Checks a ZIP or folder without installing; prints its sha256 digest |
| `mcms_plugins install PACKAGE [--activate]` | Installs (or updates) from a ZIP or folder |
| `mcms_plugins store [--refresh]` | Lists the store (`--refresh` skips the cache) |
| `mcms_plugins install-store IDENTIFIER [--version X.Y.Z] [--activate]` | Installs (or updates) from the store; latest version by default |
| `mcms_plugins updates` | Installed plugins with a newer version in the store |
| `mcms_plugins versions IDENTIFIER` | A plugin's version history |
| `mcms_plugins rollback IDENTIFIER [--version X.Y.Z]` | Makes a kept version current; default: the one before |
| `mcms_plugins activate IDENTIFIER` | Turns a plugin on |
| `mcms_plugins deactivate IDENTIFIER` | Turns a plugin off |
| `mcms_plugins remove IDENTIFIER` | Removes a plugin and its files |
| `mcms_plugins allow-editor IDENTIFIER [--off]` | Allows (or stops allowing) an unreviewed plugin's editor scripts |

The same rules apply as in the admin: dependencies must be on, and a plugin
another active plugin needs cannot be turned off or removed.
