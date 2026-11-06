"""Security and resource limits for MCMS plugins."""


# Maximum size of plugin.json (1 MiB).
MAX_MANIFEST_SIZE = 1024 * 1024

# Maximum number of entries in a plugin package.
MAX_PLUGIN_FILES = 1000

# Maximum size of an individual file (20 MiB).
MAX_PLUGIN_FILE_SIZE = 20 * 1024 * 1024

# Maximum combined uncompressed package size (100 MiB).
MAX_PLUGIN_TOTAL_SIZE = 100 * 1024 * 1024

# Maximum length of metadata values.
MAX_IDENTIFIER_LENGTH = 100
MAX_NAME_LENGTH = 150
MAX_VERSION_LENGTH = 50
MAX_AUTHOR_LENGTH = 150
MAX_DESCRIPTION_LENGTH = 2000

# Maximum resource path length.
MAX_RESOURCE_PATH_LENGTH = 255

ALLOWED_FIELDS = {
    "identifier",
    "name",
    "version",
    "author",
    "description",
    "templates",
    "js",
    "css",
    "editor_js",
    "editor_css",
    "dependencies",
}