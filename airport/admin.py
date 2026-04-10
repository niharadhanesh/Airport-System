from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Airport, Route

admin.site.register(Airport)
admin.site.register(Route)