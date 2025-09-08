import uuid
from django.db import models
from django.conf import settings
from catalog.models import Hall
from schedule.models import TimeSlot


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = 'confirmed', 'Подтверждена'
        CANCELLED = 'cancelled', 'Отменена'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name='bookings')
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT, related_name='bookings')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CONFIRMED)
    comment = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            # один активный (confirmed) booking на слот
            models.UniqueConstraint(
                fields=['time_slot'],
                condition=models.Q(status='confirmed'),
                name='uniq_confirmed_booking_per_slot'
            )
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'Booking #{self.pk} by {self.user} on {self.time_slot}'
