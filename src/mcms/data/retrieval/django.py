from typing import Any

from django.core.paginator import Paginator
from django.db import models

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.pagination import PaginatedData, Pagination
from mcms.data.retrieval.base import DataRetriever


class DjangoModelDataRetriever(DataRetriever):
    """Retrieves data from Django models."""

    def retrieve(
        self,
        source: type[models.Model],
        query: dict | None,
        runtime_context: RuntimeDataContext,
    ) -> Any:
        queryset = source.objects.all()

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
        page = runtime_context.get_page(f"{key}_page")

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
