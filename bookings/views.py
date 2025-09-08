from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.db import transaction
from .models import Booking
from .serializers import BookingSerializer
from .permissions import IsOwnerOrAdmin


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Booking.objects.select_related('user', 'hall', 'time_slot')
        # admin видит все, пользователь — только свои
        if self.request.user.is_staff:
            pass
        else:
            qs = qs.filter(user=self.request.user)
        # фильтры
        date = self.request.query_params.get('date')
        status_q = self.request.query_params.get('status')
        hall_id = self.request.query_params.get('hallId')
        if date:
            qs = qs.filter(time_slot__start_at__date=date)
        if status_q:
            qs = qs.filter(status=status_q)
        if hall_id:
            qs = qs.filter(hall_id=hall_id)
        return qs

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'retrieve']:
            return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]
        return super().get_permissions()


    @transaction.atomic
    def create(self, request, *args, **kwargs):
        # транзакционно: проверка доступности слота
        return super().create(request, *args, **kwargs)


    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        # перенос слота (PATCH), проверка доступности будет в UniqueConstraint + validate
        return super().partial_update(request, *args, **kwargs)
