from typing import Any

from django.db import models

from mcms_data.retrieval.base import DataRetriever


class DjangoModelDataRetriever(DataRetriever):
    """Retrieves data from Django models."""

    def retrieve(
        self,
        source: type[models.Model],
    ) -> Any:
        return source.objects.all()