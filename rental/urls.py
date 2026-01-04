from rest_framework import routers
from django.urls import path, include
from .views import PropertyViewSet, RoomViewSet, TenantViewSet, PaymentViewSet, DocumentViewSet, SMSLogViewSet, ExpenseViewSet, FinancialDashboardViewSet



router = routers.DefaultRouter()
router.register(r'properties', PropertyViewSet,  basename='property')
router.register(r'room', RoomViewSet, basename='room')
router.register(r'tenants', TenantViewSet,  basename='tenant')
router.register(r'payment', PaymentViewSet, basename='payment')
router.register(r'documents', DocumentViewSet, basename='document')
router.register(r'smslogs', SMSLogViewSet, basename='smslog')
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'dashboard', FinancialDashboardViewSet, basename='financial-dashboard')


urlpatterns = [
    path('', include(router.urls)),
    
]