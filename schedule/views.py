from rest_framework import viewsets, mixins, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import TimeSlot
from .serializers import TimeSlotSerializer
from catalog.models import Hall


class IsAdmin(permissions.IsAdminUser):
    pass


class TimeSlotViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TimeSlot.objects.select_related('hall')
    serializer_class = TimeSlotSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        hall_id = self.request.query_params.get('hallId')
        date = self.request.query_params.get('date')
        if hall_id:
            qs = qs.filter(hall_id=hall_id)
        if date:
            qs = qs.filter(start_at__date=date)
        return qs


class AdminTimeSlotViewSet(viewsets.GenericViewSet,
                           mixins.CreateModelMixin,
                           mixins.UpdateModelMixin,
                           mixins.DestroyModelMixin):
    queryset = TimeSlot.objects.all()
    serializer_class = TimeSlotSerializer
    permission_classes = [IsAdmin]
