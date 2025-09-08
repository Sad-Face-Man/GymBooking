from rest_framework import serializers
from .models import Booking
from schedule.models import TimeSlot


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ('id', 'user', 'hall', 'time_slot', 'status', 'comment', 'created_at', 'updated_at')
        read_only_fields = ('user', 'status', 'created_at', 'updated_at')

    def validate(self, attrs):
        # запрет брони, если слот заблокирован
        slot = attrs.get('time_slot')
        if slot and slot.status != 'open':
            raise serializers.ValidationError('Слот заблокирован.')
        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
