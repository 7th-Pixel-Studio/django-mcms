"""Security and resource limits for MCMS plugins."""

from typing import Final

# Maximum size of plugin.json (1 MiB).
MAX_MANIFEST_SIZE: Final[int] = 1024 * 1024

# Maximum number of entries in a plugin package.
MAX_PLUGIN_FILES: Final[int] = 1000

# Maximum size of an individual file (20 MiB).
MAX_PLUGIN_FILE_SIZE: Final[int] = 20 * 1024 * 1024

# Maximum combined uncompressed package size (100 MiB).
MAX_PLUGIN_TOTAL_SIZE: Final[int] = 100 * 1024 * 1024

# Maximum length of metadata values.
MAX_IDENTIFIER_LENGTH: Final[int] = 100
MAX_NAME_LENGTH: Final[int] = 150
MAX_VERSION_LENGTH: Final[int] = 50
MAX_AUTHOR_LENGTH: Final[int] = 150
MAX_DESCRIPTION_LENGTH: Final[int] = 2000

# Maximum resource path length.
MAX_RESOURCE_PATH_LENGTH: Final[int] = 255
