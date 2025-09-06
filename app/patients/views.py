from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils.translation import gettext_lazy as _
from django.shortcuts import get_object_or_404

from .models import Patient
from .serializers import PatientSerializer, PatientListSerializer
from .permissions import IsOwner
from .filters import PatientFilter

class PatientListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PatientFilter
    search_fields = ['first_name', 'last_name', 'email', 'contact_number']
    ordering_fields = ['created_at', 'updated_at', 'last_name', 'first_name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PatientListSerializer
        return PatientSerializer
    
    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user, is_active=True)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'message': _('Patients retrieved successfully'),
            'data': response.data,
            'count': len(response.data)
        })

class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    serializer_class = PatientSerializer
    queryset = Patient.objects.all()
    
    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'message': _('Patient retrieved successfully'),
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': _('Patient updated successfully'),
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.soft_delete()
        return Response({
            'message': _('Patient deleted successfully')
        }, status=status.HTTP_204_NO_CONTENT)

class PatientBulkDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    
    def delete(self, request, *args, **kwargs):
        patient_ids = request.data.get('patient_ids', [])
        
        if not patient_ids:
            return Response({
                'message': _('No patient IDs provided')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify all patients belong to the current user
        patients = Patient.objects.filter(
            id__in=patient_ids, 
            created_by=request.user,
            is_active=True
        )
        
        if patients.count() != len(patient_ids):
            return Response({
                'message': _('Some patients not found or you do not have permission to delete them')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Soft delete all patients
        patients.update(is_active=False)
        
        return Response({
            'message': _('Patients deleted successfully'),
            'deleted_count': len(patient_ids)
        }, status=status.HTTP_204_NO_CONTENT)