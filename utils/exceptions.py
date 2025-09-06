"""
Custom exceptions for healthcare_backend project.
"""
from rest_framework import status
from rest_framework.exceptions import APIException
from django.utils.translation import gettext_lazy as _
import logging

logger = logging.getLogger(__name__)

class HealthcareException(APIException):
    """Base exception for all healthcare-related errors"""
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = _('An unexpected error occurred in the healthcare system.')
    default_code = 'healthcare_error'

    def __init__(self, detail=None, code=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code
        if detail is not None:
            self.detail = detail
        if code is not None:
            self.code = code
        
        # Log the exception
        logger.error(f"HealthcareException: {self.detail} (Status: {self.status_code})")
        super().__init__(detail, code)

class ValidationException(HealthcareException):
    """Exception for validation errors"""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = _('Validation error occurred.')
    default_code = 'validation_error'

    def __init__(self, detail=None, field_errors=None):
        if field_errors:
            self.field_errors = field_errors
            detail = detail or _('Please check the provided data.')
        
        super().__init__(detail=detail)

class NotFoundException(HealthcareException):
    """Exception for resource not found errors"""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = _('The requested resource was not found.')
    default_code = 'not_found'

    def __init__(self, resource_name=None, resource_id=None):
        if resource_name and resource_id:
            detail = _(f'{resource_name} with ID {resource_id} was not found.')
        elif resource_name:
            detail = _(f'{resource_name} was not found.')
        else:
            detail = self.default_detail
        
        super().__init__(detail=detail)

class PermissionDeniedException(HealthcareException):
    """Exception for permission denied errors"""
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = _('You do not have permission to perform this action.')
    default_code = 'permission_denied'

    def __init__(self, detail=None, required_permissions=None):
        if required_permissions:
            detail = detail or _(f'Required permissions: {", ".join(required_permissions)}')
        
        super().__init__(detail=detail)

class DatabaseException(HealthcareException):
    """Exception for database-related errors"""
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = _('A database error occurred.')
    default_code = 'database_error'

class RateLimitException(HealthcareException):
    """Exception for rate limiting"""
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = _('Too many requests. Please try again later.')
    default_code = 'rate_limit_exceeded'

    def __init__(self, retry_after=None):
        self.retry_after = retry_after
        if retry_after:
            self.detail = _(f'Too many requests. Please try again in {retry_after} seconds.')
        
        super().__init__(detail=self.detail)

def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF that uses our custom exceptions.
    """
    from rest_framework.views import exception_handler
    
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Add custom error format
        if hasattr(exc, 'field_errors'):
            response.data = {
                'error': {
                    'code': getattr(exc, 'code', 'error'),
                    'message': str(exc.detail),
                    'details': exc.field_errors
                }
            }
        else:
            response.data = {
                'error': {
                    'code': getattr(exc, 'code', 'error'),
                    'message': str(exc.detail)
                }
            }
    
    return response