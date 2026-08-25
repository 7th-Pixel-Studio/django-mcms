from django.contrib import admin
from .models import Destination

@admin.register(Destination)
class MyModelAdmin(admin.ModelAdmin):
    pass  # Leave blank for default behavior, or customize fields here
