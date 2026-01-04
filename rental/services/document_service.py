from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from ..models import Document, Tenant
import os


class DocumentService:
    """
    Service class to handle document management
    """
    
    @staticmethod
    def upload_tenant_document(tenant_id, document_type, title, file, description=""):
        """
        Upload a document for a tenant
        """
        try:
            tenant = Tenant.objects.get(id=tenant_id)
            
            # Save the file
            file_path = default_storage.save(
                f'tenant_documents/{tenant.name}_{document_type}_{file.name}', 
                ContentFile(file.read())
            )
            
            # Create document record
            document = Document.objects.create(
                tenant=tenant,
                document_type=document_type,
                title=title,
                file=file_path,
                description=description
            )
            
            return {
                'status': 'success',
                'document_id': document.id,
                'message': 'Document uploaded successfully'
            }
            
        except Tenant.DoesNotExist:
            return {
                'status': 'error',
                'message': 'Tenant not found'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    @staticmethod
    def get_tenant_documents(tenant_id):
        """
        Get all documents for a tenant
        """
        try:
            tenant = Tenant.objects.get(id=tenant_id)
            documents = Document.objects.filter(tenant=tenant)
            
            document_list = []
            for doc in documents:
                document_list.append({
                    'id': doc.id,
                    'document_type': doc.document_type,
                    'title': doc.title,
                    'file_url': doc.file.url if doc.file else None,
                    'uploaded_at': doc.uploaded_at,
                    'description': doc.description
                })
            
            return {
                'status': 'success',
                'documents': document_list
            }
        except Tenant.DoesNotExist:
            return {
                'status': 'error',
                'message': 'Tenant not found'
            }
    
    @staticmethod
    def delete_document(document_id):
        """
        Delete a document and its file
        """
        try:
            document = Document.objects.get(id=document_id)
            
            # Delete the file from storage
            if document.file:
                if os.path.isfile(document.file.path):
                    os.remove(document.file.path)
            
            # Delete the document record
            document.delete()
            
            return {
                'status': 'success',
                'message': 'Document deleted successfully'
            }
        except Document.DoesNotExist:
            return {
                'status': 'error',
                'message': 'Document not found'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }


# Create a global instance
document_service = DocumentService()