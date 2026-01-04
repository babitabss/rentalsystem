from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.http import HttpResponse
from datetime import date
from io import BytesIO
from ..models import Property, Payment, Expense, Tenant
from .financial_service import financial_service


class PDFReportService:
    """
    Service class to generate PDF reports
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        self.header_style = ParagraphStyle(
            'CustomHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=10
        )
    
    def generate_property_summary_report(self, property_id, year=None, month=None):
        """
        Generate a property summary report in PDF format
        """
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Title
        title = Paragraph(f"Property Financial Summary Report", self.title_style)
        elements.append(title)
        
        # Property details
        try:
            property_obj = Property.objects.get(id=property_id)
            property_details = Paragraph(f"Property: {property_obj.name}", self.header_style)
            elements.append(property_details)
            
            elements.append(Spacer(1, 12))
            
            # Get financial summary
            summary = financial_service.get_property_financial_summary(property_id, year, month)
            
            # Summary table
            summary_data = [
                ['Summary', 'Amount (Rs.)'],
                ['Total Collected', f"{summary['collected']:.2f}"],
                ['Total Pending', f"{summary['pending']:.2f}"],
                ['Total Expected', f"{summary['total_expected']:.2f}"],
                ['Expenses', f"{summary['expenses']:.2f}"],
                ['Net Income', f"{summary['net_income']:.2f}"],
                ['Collection Rate', f"{summary['collection_rate']:.2f}%"]
            ]
            
            summary_table = Table(summary_data)
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(summary_table)
            elements.append(Spacer(1, 20))
            
            # Tenant payment status
            tenant_statuses = financial_service.get_tenant_payment_status(property_id, year, month)
            
            if tenant_statuses:
                tenant_header = Paragraph("Tenant Payment Status", self.header_style)
                elements.append(tenant_header)
                
                tenant_data = [['Tenant Name', 'Room', 'Phone', 'Status', 'Amount']]
                for tenant in tenant_statuses:
                    tenant_data.append([
                        tenant['tenant_name'],
                        tenant['room_number'],
                        tenant['phone'] or 'N/A',
                        tenant['payment_status'],
                        f"{tenant['amount']:.2f}"
                    ])
                
                tenant_table = Table(tenant_data)
                tenant_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('WORDWRAP', (0, 0), (-1, -1), 'CJK')
                ]))
                
                elements.append(tenant_table)
            
            # Build PDF
            doc.build(elements)
            buffer.seek(0)
            
            return buffer
            
        except Property.DoesNotExist:
            raise Exception("Property not found")
    
    def generate_all_properties_summary_report(self, year=None, month=None):
        """
        Generate a summary report for all properties
        """
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Title
        title = Paragraph(f"All Properties Financial Summary Report", self.title_style)
        elements.append(title)
        
        # Get all properties summary
        summary = financial_service.get_all_properties_summary(year, month)
        
        # Overall summary
        overall_data = [
            ['Summary', 'Amount (Rs.)'],
            ['Total Collected', f"{summary['total_collected']:.2f}"],
            ['Total Pending', f"{summary['total_pending']:.2f}"],
            ['Total Expected', f"{summary['total_expected']:.2f}"],
            ['Total Expenses', f"{summary['total_expenses']:.2f}"],
            ['Net Income', f"{summary['net_income']:.2f}"],
            ['Overall Collection Rate', f"{summary['overall_collection_rate']:.2f}%"]
        ]
        
        overall_table = Table(overall_data)
        overall_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(overall_table)
        elements.append(Spacer(1, 20))
        
        # Individual property summaries
        for prop_summary in summary['properties']:
            prop_header = Paragraph(f"Property: {prop_summary['property_name']}", self.header_style)
            elements.append(prop_header)
            
            prop_data = [
                ['Collected', 'Pending', 'Expected', 'Expenses', 'Net Income', 'Rate'],
                [f"{prop_summary['collected']:.2f}", 
                 f"{prop_summary['pending']:.2f}", 
                 f"{prop_summary['total_expected']:.2f}",
                 f"{prop_summary['expenses']:.2f}",
                 f"{prop_summary['net_income']:.2f}",
                 f"{prop_summary['collection_rate']:.2f}%"]
            ]
            
            prop_table = Table(prop_data)
            prop_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(prop_table)
            elements.append(Spacer(1, 20))
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        return buffer
    
    def generate_tenant_payment_history_report(self, tenant_id, start_date=None, end_date=None):
        """
        Generate a payment history report for a specific tenant
        """
        if start_date is None:
            from datetime import timedelta
            start_date = date.today() - timedelta(days=365)  # Last year
        if end_date is None:
            end_date = date.today()
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        
        # Title
        title = Paragraph(f"Tenant Payment History Report", self.title_style)
        elements.append(title)
        
        try:
            tenant = Tenant.objects.get(id=tenant_id)
            tenant_details = Paragraph(f"Tenant: {tenant.name}", self.header_style)
            elements.append(tenant_details)
            
            property_details = Paragraph(f"Property: {tenant.room.property.name}", self.header_style)
            elements.append(property_details)
            
            elements.append(Spacer(1, 12))
            
            # Get payments for the tenant in the date range
            payments = Payment.objects.filter(
                tenant=tenant,
                payment_date__range=[start_date, end_date]
            ).order_by('-payment_date')
            
            if payments.exists():
                payment_data = [['Date', 'Month/Year', 'Amount', 'Method', 'Status']]
                for payment in payments:
                    payment_data.append([
                        str(payment.payment_date),
                        f"{payment.rent_month}/{payment.rent_year}",
                        f"{payment.amount:.2f}",
                        payment.payment_method,
                        payment.status
                    ])
                
                payment_table = Table(payment_data)
                payment_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('WORDWRAP', (0, 0), (-1, -1), 'CJK')
                ]))
                
                elements.append(payment_table)
            else:
                elements.append(Paragraph("No payment records found for the selected date range.", self.styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            buffer.seek(0)
            
            return buffer
            
        except Tenant.DoesNotExist:
            raise Exception("Tenant not found")


# Create a global instance
pdf_report_service = PDFReportService()