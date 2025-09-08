from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import APIException
from django.db import IntegrityError
from .models import Booking
from .serializers import BookingSerializer

class Conflict(APIException):
    status_code = 409
    default_detail = "Слот занят или заблокирован."

class BookingViewSet(ModelViewSet):
    queryset = Booking.objects.select_related("hall", "time_slot", "hall__facility")
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        try:
            serializer.save(user=self.request.user)
        except IntegrityError:
            # например, уникальное ограничение на time_slot
            raise Conflict()

    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise Conflict()
