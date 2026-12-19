import uuid

from django.db import models

from mcms.content.fields import TextField


class Destination(models.Model):
    id: models.UUIDField = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    title: models.TextField = models.TextField()
    image: models.TextField = models.TextField(default="/static/mcms/demo/amboseli.jpg")
    summary: models.TextField = models.TextField()

    def __str__(self):
        return self.title

    class MCMS:
        id: TextField = TextField(
            name="id",
        )
        title: TextField = TextField(
            name="title",
        )
        image: TextField = TextField(
            name="image",
        )
        summary: TextField = TextField(
            name="summary",
        )
