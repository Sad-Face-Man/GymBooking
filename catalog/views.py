from rest_framework import viewsets, permissions, filters
from .models import Facility, Hall
from .serializers import FacilitySerializer, HallSerializer
from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet


class FacilityViewSet(viewsets.ReadOnlyModelViewSet):
    authentication_classes: list = []
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'address']


class HallViewSet(viewsets.ReadOnlyModelViewSet):
    authentication_classes: list = []
    queryset = Hall.objects.all()
    serializer_class = HallSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        facility_id = self.request.query_params.get('facilityId')
        category = self.request.query_params.get('category')
        active = self.request.query_params.get('active')
        if facility_id:
            qs = qs.filter(facility_id=facility_id)
        if category:
            qs = qs.filter(category=category)
        if active is not None:
            qs = qs.filter(active=active.lower() in ('true', '1'))
        return qs
