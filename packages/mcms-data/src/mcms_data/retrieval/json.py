from typing import Any
import json

from django.core.paginator import Paginator
from django.contrib.staticfiles import finders

from mcms_data.retrieval.base import DataRetriever
from mcms_data.pagination import PaginatedData, Pagination
from mcms_data.contexts.runtime import RuntimeDataContext

from mcms_data.exceptions import RuntimeContextError

class JsonModelDataRetriever(DataRetriever):
    """Retrieves data from JSON File."""

    def retrieve(
        self,
        source: str,
        query: dict | None,
        runtime_context: RuntimeDataContext,
    ) -> Any:
        try:
            with open(finders.find(source) or source, 'r') as file:
                queryset =  json.load(file)
        except Exception as e:
            raise RuntimeContextError(
                f"JSON Data Retriever failed. File '{source}' not found!"
            )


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