from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter
from django.views.generic import TemplateView

from catalog.views import FacilityViewSet, HallViewSet
from schedule.views import TimeSlotViewSet, AdminTimeSlotViewSet
from bookings.views import BookingViewSet
from users.views import me, RegisterView

router = DefaultRouter()
# Catalog
router.register(r'facilities', FacilityViewSet, basename='facility')
router.register(r'halls', HallViewSet, basename='hall')
# Schedule
router.register(r'slots', TimeSlotViewSet, basename='slot')
router.register(r'admin/slots', AdminTimeSlotViewSet, basename='admin-slot')
# Booking
router.register(r'bookings', BookingViewSet, basename='booking')

urlpatterns = [
    path('admin/', admin.site.urls),

    # фронтовая страница
    path('', TemplateView.as_view(template_name='index.html'), name='home'),

    # JWT
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Users
path('api/auth/register/', RegisterView.as_view(), name='auth_register'),
    path('api/users/me/', me, name='users-me'),   # ⬅️ ВАЖНО: внутри urlpatterns и со слешем

    # API
    path('api/', include(router.urls)),

    # OpenAPI / Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
