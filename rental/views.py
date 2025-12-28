from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rental.services.dashboard import monthly_summary
from rest_framework.permissions import IsAuthenticated
from rental.services.dashboard_combined import dashboard_data
from rental.services.overdue import overdue_tenants
from rental.services.property_finance import rent_summary_per_property
from .models import Payment, Property, Room, Tenant
from rest_framework.permissions import AllowAny
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from .serializers import PaymentSerializer, PropertySerializer, RoomSerializer, TenantSerializer
from rental.services.overdue_email import send_overdue_notifications
from rental.services.room_status import vacant_rooms_per_property

# Create your views here.
class PropertyViewSet(viewsets.ModelViewSet):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    
class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    
class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all().order_by('-payment_date')
    serializer_class = PaymentSerializer
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [IsAuthenticated]     
    
@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def dashboard_summary(request):
    data = monthly_summary()
    return Response(data)    
         

@api_view(['GET'])
def vacant_rooms_summary(request):
    data = vacant_rooms_per_property()
    return Response(data)

@api_view(['GET'])
def overdue_tenants_summary(request):
    data = overdue_tenants()
    return Response(data)

@api_view(['GET'])
def property_rent_summary(request):
    data = rent_summary_per_property()
    return Response(data)

@api_view(['GET'])
def full_dashboard(request):
    data = dashboard_data()
    return Response(data)

@api_view(['GET'])
@permission_classes([AllowAny])
def send_overdue_emails(request):
    send_overdue_notifications()  # This runs your email function
    return Response({"status": "success", "message": "Overdue emails sent!"})