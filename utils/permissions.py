"""
Custom permissions for healthcare_backend project.
"""
from rest_framework import permissions
from django.utils.translation import gettext_lazy as _

class IsHealthcareProvider(permissions.BasePermission):
    """
    Permission to check if user is a healthcare provider.
    This could be based on user role, group membership, or other criteria.
    """
    message = _('Only healthcare providers can perform this action.')
    
    def has_permission(self, request, view):
        # In a real implementation, you might check user roles or groups
        # For now, we'll assume all authenticated users are providers
        return request.user and request.user.is_authenticated

class IsPatientOwner(permissions.BasePermission):
    """
    Permission to check if user owns the patient record.
    """
    message = _('You can only access your own patient records.')
    
    def has_object_permission(self, request, view, obj):
        # Check if the patient was created by the current user
        return obj.created_by == request.user

class IsDoctorOwner(permissions.BasePermission):
    """
    Permission to check if user owns the doctor record.
    """
    message = _('You can only access your own doctor records.')
    
    def has_object_permission(self, request, view, obj):
        # Check if the doctor was created by the current user
        return obj.created_by == request.user

class CanAccessMedicalRecords(permissions.BasePermission):
    """
    Permission to check if user can access medical records.
    This could be based on user role, relationship to the patient, etc.
    """
    message = _('You do not have permission to access these medical records.')
    
    def has_permission(self, request, view):
        # Basic authentication check
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # In a real implementation, you might check:
        # - If user is the patient
        # - If user is a doctor assigned to the patient
        # - If user has administrative privileges
        
        # For now, we'll use a simple ownership check
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        
        # If object doesn't have created_by, allow access
        return True

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permission that allows read-only access to all users,
    but only allows write access to admin users.
    """
    message = _('Only administrators can perform this action.')
    
    def has_permission(self, request, view):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to admin users
        return request.user and request.user.is_staff

class IsOwnerOrHealthcareProvider(permissions.BasePermission):
    """
    Permission that allows access to owners or healthcare providers.
    """
    message = _('You do not have permission to access this resource.')
    
    def has_object_permission(self, request, view, obj):
        # Check if user is the owner
        if hasattr(obj, 'created_by') and obj.created_by == request.user:
            return True
        
        # Check if user is a healthcare provider (simplified)
        # In real implementation, you'd check user roles/groups
        return request.user and request.user.is_authenticated

class HasHealthcareAPIAccess(permissions.BasePermission):
    """
    Permission that checks for specific API access rights.
    Could be used for rate limiting or feature access control.
    """
    message = _('Your account does not have access to this healthcare API.')
    
    def has_permission(self, request, view):
        # Check if user has API access (simplified)
        # In real implementation, you might check subscription status, etc.
        return request.user and request.user.is_authenticated

def healthcare_permission_factory(required_permissions):
    """
    Factory function to create dynamic permissions based on required permissions.
    """
    class DynamicHealthcarePermission(permissions.BasePermission):
        message = _(f'Required permissions: {", ".join(required_permissions)}')
        
        def has_permission(self, request, view):
            # Check if user has all required permissions
            # This is a simplified implementation
            user = request.user
            if not user or not user.is_authenticated:
                return False
            
            # In real implementation, you'd check user permissions
            # For now, we'll assume all authenticated users have permissions
            return True
    
    return DynamicHealthcarePermission