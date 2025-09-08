from django.contrib import admin
from .models import TimeSlot


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('hall', 'start_at', 'end_at', 'status')
    list_filter = ('hall', 'status')
    date_hierarchy = 'start_at'
