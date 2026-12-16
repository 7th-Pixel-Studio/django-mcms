import json
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from django.contrib.staticfiles import finders
from django.core.paginator import Paginator

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import RuntimeContextError
from mcms.data.pagination import PaginatedData, Pagination
from mcms.data.retrieval.base import DataRetriever


def resolve_json_source(source: str) -> Path:
    """
    Return the file for a JSON data source, found among the project's static files.

    Only ``.json`` files that Django's staticfiles finders can locate are
    allowed. Static files are public anyway, so this never exposes a file the
    site does not already serve; an absolute path or one containing ``..`` is
    rejected before any lookup.

    Parameters
    ----------
    source:
        Static path of the file, e.g. ``"data/destinations.json"``.

    Returns
    -------
    Path
        The file to read.

    Raises
    ------
    RuntimeContextError
        If the path is not allowed or no such static file exists.
    """
    relative = PurePosixPath(source.replace("\\", "/"))
    windows = PureWindowsPath(source)
    if (
        relative.is_absolute()
        or windows.is_absolute()
        or windows.drive
        or ".." in relative.parts
    ):
        raise RuntimeContextError(
            f"JSON data source '{source}' must be a path inside the static files, "
            "without '..'."
        )
    if relative.suffix.lower() != ".json":
        raise RuntimeContextError(f"JSON data source '{source}' must be a .json file.")

    found = finders.find(str(relative))
    if not found:
        raise RuntimeContextError(
            f"JSON data source '{source}' was not found in the static files."
        )
    # find() returns a list only when called with find_all=True.
    return Path(found if isinstance(found, str) else found[0])


class JsonModelDataRetriever(DataRetriever):
    """Retrieves data from JSON File."""

    def retrieve(
        self,
        source: str,
        query: dict[str, Any] | None,
        runtime_context: RuntimeDataContext,
    ) -> Any:
        path = resolve_json_source(source)
        try:
            with path.open(encoding="utf-8") as file:
                queryset = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeContextError(
                f"JSON data source '{source}' could not be read: {error}"
            ) from error

        # Expected Pagination Query:
        # query={
        #     "pagination": {
        #         "key": "destinations",
        #         "per_page": 12,
        #     },
        # }
        # key is used in the http_request to {key}_page parameter

        pagination_query = (query or {}).get("pagination")

        if pagination_query is None:
            return queryset

        per_page = pagination_query.get("per_page", 12)
        key = pagination_query.get("key")
        page = runtime_context.get_page(f"{key}")

        paginator = Paginator(
            queryset,
            per_page,
        )

        page_object = paginator.get_page(page)

        return PaginatedData(
            items=tuple(page_object.object_list),
            pagination=Pagination(
                page=page_object.number,
                per_page=per_page,
                total=paginator.count,
                pages=paginator.num_pages,
                has_next=page_object.has_next(),
                has_previous=page_object.has_previous(),
            ),
        )
