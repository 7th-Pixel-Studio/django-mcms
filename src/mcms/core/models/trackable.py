# """
# Audit tracking model mixins.
# """

# from django.conf import settings
# from django.db import models

# from .timestamped import TimestampedModel


# class TrackableModel(TimestampedModel):
#     """
#     Tracks the users responsible for creating and updating a record.
#     """

#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         null=True,
#         blank=True,
#         editable=False,
#         related_name="%(class)s_created",
#         on_delete=models.SET_NULL,
#     )

#     updated_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         null=True,
#         blank=True,
#         editable=False,
#         related_name="%(class)s_updated",
#         on_delete=models.SET_NULL,
#     )

#     class Meta:
#         abstract = True
