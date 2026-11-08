from django.db import models
from mcms_content.fields import TextField
import uuid

class Destination(models.Model):
    id: models.UUIDField = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title: models.TextField = models.TextField()
    image: models.TextField = models.TextField(default="/static/mcms/demo/amboseli.jpg")
    summary: models.TextField = models.TextField()

    def __str__(self):
        return self.title

    class MCMS:
        id: TextField = TextField(
            name="id",
            required=True,
            unique=True,
            default=str(uuid.uuid4())
        )
        title: TextField = TextField(
            name="title",
            required=True,
            default="Title"
        )
        image: TextField = TextField(
            name="image",
            required=True,
            default="image"
        )
        summary: TextField = TextField(
            name="summary",
            required=True,
            default="summary"
        )