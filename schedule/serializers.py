from rest_framework import serializers
from .models import TimeSlot
from catalog.models import Hall
from catalog.serializers import HallSerializer

class TimeSlotSerializer(serializers.ModelSerializer):
    hall = HallSerializer(read_only=True)

    class Meta:
        model = TimeSlot
        fields = ("id", "hall", "start_at", "end_at", "status")

# отдельный сериализатор для записи (admin)
class AdminTimeSlotWriteSerializer(serializers.ModelSerializer):
    hallId = serializers.PrimaryKeyRelatedField(
        queryset=Hall.objects.all(), source="hall", write_only=True
    )

    class Meta:
        model = TimeSlot
        fields = ("id", "hall", "hallId", "start_at", "end_at", "status")
        read_only_fields = ("id", "hall")
