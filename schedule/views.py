from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.exceptions import APIException
from django.db import IntegrityError
from .models import TimeSlot
from .serializers import TimeSlotSerializer, AdminTimeSlotWriteSerializer
import datetime

class Conflict(APIException):
    status_code = 409
    default_detail = "Слот с таким временем уже существует (или пересекается по уникальному ограничению)."

class TimeSlotViewSet(ReadOnlyModelViewSet):
    authentication_classes = []              # публично
    permission_classes = [AllowAny]
    queryset = TimeSlot.objects.select_related("hall", "hall__facility")
    serializer_class = TimeSlotSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        # фильтр по залу
        hall_id = self.request.query_params.get(
            "hallId") or self.request.query_params.get("hall_id")
        if hall_id:
            qs = qs.filter(hall_id=hall_id)

        # фильтр по дате (локальная дата в формате YYYY-MM-DD)
        date_str = self.request.query_params.get("date")
        if date_str:
            try:
                day = datetime.date.fromisoformat(date_str)  # '2025-10-10'
                qs = qs.filter(start_at__date=day)
            except ValueError:
                # игнорируем кривой формат, отдаём все слоты (или можно вернуть 400)
                pass

        return qs.order_by("start_at")

class AdminTimeSlotViewSet(ModelViewSet):
    queryset = TimeSlot.objects.select_related("hall", "hall__facility")
    permission_classes = [IsAdminUser]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return AdminTimeSlotWriteSerializer
        return TimeSlotSerializer

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise Conflict()

    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError:
            raise Conflict()
