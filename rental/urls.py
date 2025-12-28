from rest_framework import routers
from django.urls import path, include
from .views import PropertyViewSet, RoomViewSet, TenantViewSet, PaymentViewSet, dashboard_summary
from .views import vacant_rooms_summary, overdue_tenants_summary, property_rent_summary,full_dashboard, send_overdue_emails


router = routers.DefaultRouter()
router.register(r'properties', PropertyViewSet)
router.register(r'room', RoomViewSet)
router.register(r'tenants', TenantViewSet)
router.register(r'payment', PaymentViewSet)


urlpatterns = [
    path('', include(router.urls)),
    path('dashboard/summary/', dashboard_summary),
    path('dashboard/vacant-rooms/', vacant_rooms_summary),
    path('dashboard/overdue-tenants/', overdue_tenants_summary),
    path('dashboard/property_finance/', property_rent_summary),
    path('dashboard/', full_dashboard),
    path('send-emails/', send_overdue_emails),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework'))
]