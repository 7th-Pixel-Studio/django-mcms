from django.contrib import admin
from .models import Destination
from .forms import DestinationForm

@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    form = DestinationForm
    change_form_template = (
        "admin/destinations/destination/change_form.html"
    )

