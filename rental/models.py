from django.db import models
from django.contrib.auth.models import User
from django.forms import ValidationError


class Property(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='properties')
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    total_rooms = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.total_rooms < 1:
            raise ValidationError("Total rooms must be at least 1.")

    def __str__(self):
        return f"{self.name} ({self.owner.username})"
    
class Room(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=50)
    rent_amount = models.PositiveBigIntegerField()
    is_occupied = models.BooleanField(default=False)

    class Meta:
        unique_together = ('property', 'room_number')

    def __str__(self):
        return f"{self.property.name} - Room {self.room_number}"    
    
    
class Tenant(models.Model):
    room = models.OneToOneField(Room, on_delete=models.CASCADE, related_name='tenant')
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    lease_start = models.DateField(blank=True, null=True)
    lease_end = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.lease_start and self.lease_end:
            if self.lease_end < self.lease_start:
                raise ValidationError("Lease end date cannot be before lease start date.")

    def __str__(self):
        return f"{self.name} ({self.room.property.name})"
    

class Payment(models.Model):
    STATUS_CHOICES = (
        ('paid', 'Paid'),
        ('pending', 'Pending'),
        ('overdue', 'Overdue')
    )
    PAYMENT_METHODS = (
        ('cash', 'Cash'),
        ('online', 'Online'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque')
    )

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    payment_date = models.DateField(auto_now_add=True)
    rent_month = models.PositiveSmallIntegerField()
    rent_year = models.PositiveSmallIntegerField()
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('tenant', 'rent_month', 'rent_year')
        ordering = ['-rent_year', '-rent_month']

    def __str__(self):
        return f"{self.tenant.name} - {self.rent_month}/{self.rent_year}"

    def save(self, *args, **kwargs):
        # Set status to paid if payment_date is set
        if self.payment_date and self.status == 'pending':
            self.status = 'paid'
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        from django.utils import timezone
        from datetime import date
        if self.status == 'paid':
            return False
        if self.due_date:
            return self.due_date < date.today()
        return False


class Document(models.Model):
    DOCUMENT_TYPES = (
        ('lease_agreement', 'Lease Agreement'),
        ('id_proof', 'ID Proof'),
        ('payment_receipt', 'Payment Receipt'),
        ('other', 'Other')
    )
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='tenant_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.tenant.name} - {self.title}"
    
    class Meta:
        ordering = ['-uploaded_at']


class SMSLog(models.Model):
    STATUS_CHOICES = (
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('pending', 'Pending')
    )
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='sms_logs')
    message = models.TextField()
    phone_number = models.CharField(max_length=15)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    sent_at = models.DateTimeField(auto_now_add=True)
    response = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"SMS to {self.tenant.name} - {self.status}"
    
    class Meta:
        ordering = ['-sent_at']


class Expense(models.Model):
    EXPENSE_TYPES = (
        ('maintenance', 'Maintenance'),
        ('utilities', 'Utilities'),
        ('property_tax', 'Property Tax'),
        ('insurance', 'Insurance'),
        ('other', 'Other')
    )
    
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='expenses')
    expense_type = models.CharField(max_length=20, choices=EXPENSE_TYPES)
    description = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_incurred = models.DateField()
    receipt = models.FileField(upload_to='expense_receipts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.property.name} - {self.expense_type} - {self.amount}"
    
    class Meta:
        ordering = ['-date_incurred']