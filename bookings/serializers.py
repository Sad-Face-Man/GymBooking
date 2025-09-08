from rest_framework import serializers
from .models import Booking
from catalog.models import Hall
from schedule.models import TimeSlot

from catalog.serializers import HallSerializer
from schedule.serializers import TimeSlotSerializer

class BookingSerializer(serializers.ModelSerializer):
    # читаемые вложенные объекты в ответе
    hall = HallSerializer(read_only=True)
    time_slot = TimeSlotSerializer(read_only=True)

    # приём ID в запросе
    hallId = serializers.PrimaryKeyRelatedField(
        queryset=Hall.objects.all(), source="hall", write_only=True
    )
    slotId = serializers.PrimaryKeyRelatedField(
        queryset=TimeSlot.objects.all(), source="time_slot", write_only=True
    )

    class Meta:
        model = Booking
        fields = (
            "id",
            "user",
            "hall", "time_slot",     # read_only, красиво показываем названия
            "hallId", "slotId",      # write_only, принимаем ID в POST/PATCH
            "status",
            "comment",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("user", "status", "created_at", "updated_at")

    def validate(self, attrs):
        slot = attrs.get("time_slot")
        if slot and slot.status != "open":
            raise serializers.ValidationError("Слот заблокирован.")
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
