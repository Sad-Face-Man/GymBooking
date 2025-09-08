from django.contrib import admin
from .models import Facility, Hall


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'address')


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ('name', 'facility', 'category', 'capacity', 'active')
    list_filter = ('facility', 'category', 'active')
