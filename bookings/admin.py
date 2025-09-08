from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'hall', 'time_slot', 'status', 'created_at')
    list_filter = ('status', 'hall')
    search_fields = ('user__email', 'comment')
