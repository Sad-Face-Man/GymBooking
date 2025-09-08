import uuid
from django.db import models
from catalog.models import Hall

class TimeSlot(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Открыт'
        BLOCKED = 'blocked', 'Заблокирован'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='time_slots')
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)

    class Meta:
        indexes = [
            models.Index(fields=['hall', 'start_at']),
        ]
        ordering = ['start_at']

    def __str__(self):
        return f'{self.hall.name}: {self.start_at:%Y-%m-%d %H:%M}–{self.end_at:%H:%M} ({self.status})'
