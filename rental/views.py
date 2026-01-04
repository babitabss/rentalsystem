from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum, Q
from datetime import date
from rental.models import Property, Room, Tenant, Payment, Document, SMSLog, Expense
from .serializers import PropertySerializer, RoomSerializer, TenantSerializer, PaymentSerializer, DocumentSerializer, SMSLogSerializer, ExpenseSerializer
from .services.sms_service import sms_service
from .services.financial_service import financial_service
from .services.payment_reminder_service import payment_reminder_service

class PropertyViewSet(viewsets.ModelViewSet):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer
    permission_classes = [permissions.IsAuthenticated]
    

    def get_queryset(self):   
        # Owners only see their own properties
        return Property.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
        
class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Rooms only for properties owned by the current user
        return Room.objects.filter(property__owner=self.request.user)        
    
class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Tenants only in rooms of properties owned by the user
        return Tenant.objects.filter(room__property__owner=self.request.user)    
   
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Payments only for tenants in properties owned by the user
        return Payment.objects.filter(tenant__room__property__owner=self.request.user)
    
    def perform_create(self, serializer):
        payment = serializer.save()
        # Send payment confirmation SMS if payment is marked as paid
        if payment.status == 'paid':
            sms_service.send_payment_confirmation(payment.tenant, payment)
    
    @action(detail=True, methods=['post'])
    def mark_as_paid(self, request, pk=None):
        """
        Mark a payment as paid and send confirmation SMS
        """
        payment = self.get_object()
        payment.status = 'paid'
        payment.payment_date = date.today()
        payment.save()
        
        # Send payment confirmation SMS
        result = sms_service.send_payment_confirmation(payment.tenant, payment)
        
        serializer = self.get_serializer(payment)
        return Response({
            'payment': serializer.data,
            'sms_result': result
        })
    
    
    @action(detail=True, methods=['post'])
    def send_payment_confirmation(self, request, pk=None):
        """
        Send payment confirmation SMS to tenant
        """
        payment = self.get_object()
        result = sms_service.send_payment_confirmation(payment.tenant, payment)
        return Response(result, status=status.HTTP_200_OK if result['status'] == 'success' else status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def send_rent_reminders(self, request):
        """
        Send rent reminders to all tenants who need them
        """
        days_before_due = int(request.data.get('days_before_due', 3))
        results = payment_reminder_service.send_rent_reminders(days_before_due)
        return Response({'message': f'Reminders sent', 'details': results})
    
    @action(detail=False, methods=['post'])
    def send_overdue_reminders(self, request):
        """
        Send overdue payment reminders
        """
        results = payment_reminder_service.send_overdue_reminders()
        return Response({'message': f'Overdue reminders sent', 'details': results})
    
    @action(detail=False, methods=['post'])
    def create_monthly_obligations(self, request):
        """
        Create payment obligations for the current month
        """
        results = payment_reminder_service.create_monthly_payment_obligations()
        return Response({'message': f'Monthly obligations created', 'results': results})


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Documents only for tenants in properties owned by the user
        return Document.objects.filter(tenant__room__property__owner=self.request.user)


class SMSLogViewSet(viewsets.ModelViewSet):
    queryset = SMSLog.objects.all()
    serializer_class = SMSLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # SMS logs only for tenants in properties owned by the user
        return SMSLog.objects.filter(tenant__room__property__owner=self.request.user)


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Expenses only for properties owned by the user
        return Expense.objects.filter(property__owner=self.request.user)


class FinancialDashboardViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def property_summary(self, request):
        """
        Get financial summary for all properties
        """
        year = request.query_params.get('year', date.today().year)
        month = request.query_params.get('month', date.today().month)
        
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return Response({'error': 'Year and month must be valid integers'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        summary = financial_service.get_all_properties_summary(year, month)
        return Response(summary)
    
    @action(detail=True, methods=['get'])
    def property_detail_summary(self, request, pk=None):
        """
        Get financial summary for a specific property
        """
        year = request.query_params.get('year', date.today().year)
        month = request.query_params.get('month', date.today().month)
        
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return Response({'error': 'Year and month must be valid integers'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            summary = financial_service.get_property_financial_summary(pk, year, month)
            return Response(summary)
        except Property.DoesNotExist:
            return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def tenant_status(self, request, pk=None):
        """
        Get tenant payment status for a property
        """
        year = request.query_params.get('year', date.today().year)
        month = request.query_params.get('month', date.today().month)
        
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            return Response({'error': 'Year and month must be valid integers'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            tenant_statuses = financial_service.get_tenant_payment_status(pk, year, month)
            return Response(tenant_statuses)
        except Property.DoesNotExist:
            return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def monthly_trend(self, request, pk=None):
        """
        Get monthly collection trend for a property
        """
        year = request.query_params.get('year', date.today().year)
        
        try:
            year = int(year)
        except ValueError:
            return Response({'error': 'Year must be a valid integer'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            monthly_data = financial_service.get_monthly_trend(pk, year)
            return Response(monthly_data)
        except Property.DoesNotExist:
            return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def overdue_payments(self, request, pk=None):
        """
        Get overdue payments for a property
        """
        days_past_due = request.query_params.get('days_past_due', 0)
        
        try:
            days_past_due = int(days_past_due)
        except ValueError:
            return Response({'error': 'days_past_due must be a valid integer'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            overdue_payments = financial_service.get_overdue_payments(pk, days_past_due)
            return Response(overdue_payments)
        except Property.DoesNotExist:
            return Response({'error': 'Property not found'}, status=status.HTTP_404_NOT_FOUND)    
    