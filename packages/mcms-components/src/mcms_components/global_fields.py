from mcms_content.fields import TextField
from mcms_content.fields import DictField

def get_global_fields():
    """
    Return a dictionary of global fields that are automatically included
    in every component.
    """
    return {
        "id": TextField(
            name="id",
            required=False,
            default="",
        )
    }

def get_global_attribute_fields():
    """
    Return a dictionary of global attribute fields that are automatically
    included in every component.
    """
    return {
        "id": "id",
    }