from django.contrib import admin

from .forms import DestinationForm
from .models import Destination


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    form = DestinationForm
    change_form_template = "admin/destinations/destination/change_form.html"
