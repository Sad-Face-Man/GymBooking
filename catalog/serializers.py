from rest_framework import serializers
from .models import Facility, Hall


class FacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = ("id", "name", "address", "description")


class HallSerializer(serializers.ModelSerializer):
    facility = FacilitySerializer(read_only=True)  # вложенный объект

    class Meta:
        model = Hall
        fields = ("id", "facility", "name", "category", "capacity", "active")
