from rest_framework import permissions

class CanAccessMapping(permissions.BasePermission):
    """
    Custom permission to check if user can access a specific mapping.
    Users can access mappings they created or where they are the assigned doctor.
    """
    
    def has_object_permission(self, request, view, obj):
        # Check if user created the mapping or is the assigned doctor
        return obj.assigned_by == request.user or obj.doctor.created_by == request.user

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner.
        return obj.assigned_by == request.user

class CanCreateTreatmentHistory(permissions.BasePermission):
    """
    Custom permission to check if user can create treatment history.
    Only the assigned doctor or the user who created the mapping can add treatment history.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For creation, we need to check the mapping in the URL
        mapping_id = view.kwargs.get('mapping_id')
        if mapping_id:
            from .models import PatientDoctorMapping
            from django.shortcuts import get_object_or_404
            
            mapping = get_object_or_404(PatientDoctorMapping, id=mapping_id)
            return (mapping.assigned_by == request.user or 
                    mapping.doctor.created_by == request.user)
        
        return False