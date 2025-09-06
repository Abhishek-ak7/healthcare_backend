from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django_filters.rest_framework import DjangoFilterBackend
from django.utils.translation import gettext_lazy as _
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import PatientDoctorMapping, TreatmentHistory
from .serializers import (
    PatientDoctorMappingSerializer, 
    PatientDoctorMappingCreateSerializer,
    PatientDoctorMappingListSerializer,
    TreatmentHistorySerializer
)
from .permissions import IsOwnerOrReadOnly, CanAccessMapping
from .filters import PatientDoctorMappingFilter

class PatientDoctorMappingListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PatientDoctorMappingFilter
    search_fields = [
        'patient__first_name', 'patient__last_name', 
        'doctor__first_name', 'doctor__last_name',
        'reason', 'notes'
    ]
    ordering_fields = ['assignment_date', 'created_at', 'start_date', 'end_date']
    ordering = ['-assignment_date']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PatientDoctorMappingCreateSerializer
        return PatientDoctorMappingListSerializer
    
    def get_queryset(self):
        # Users can see mappings they created or where they are the assigned doctor
        return PatientDoctorMapping.objects.filter(
            Q(assigned_by=self.request.user) | Q(doctor__created_by=self.request.user)
        ).select_related('patient', 'doctor', 'assigned_by')
    
    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'message': _('Patient-Doctor mappings retrieved successfully'),
            'data': response.data,
            'count': len(response.data)
        })

class PatientDoctorMappingDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, CanAccessMapping]
    serializer_class = PatientDoctorMappingSerializer
    queryset = PatientDoctorMapping.objects.all()
    
    def get_queryset(self):
        return PatientDoctorMapping.objects.select_related('patient', 'doctor', 'assigned_by')
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'message': _('Mapping retrieved successfully'),
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': _('Mapping updated successfully'),
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.soft_delete()
        return Response({
            'message': _('Mapping deleted successfully')
        }, status=status.HTTP_204_NO_CONTENT)

class PatientDoctorMappingByPatientView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PatientDoctorMappingListSerializer
    
    def get_queryset(self):
        patient_id = self.kwargs['patient_id']
        return PatientDoctorMapping.objects.filter(
            patient_id=patient_id,
            is_active=True
        ).select_related('patient', 'doctor', 'assigned_by')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'message': _('Doctors assigned to patient retrieved successfully'),
            'data': serializer.data,
            'count': len(serializer.data)
        })

class CompleteMappingView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated, CanAccessMapping]
    serializer_class = PatientDoctorMappingSerializer
    queryset = PatientDoctorMapping.objects.all()
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.complete_mapping()
        serializer = self.get_serializer(instance)
        
        return Response({
            'message': _('Mapping completed successfully'),
            'data': serializer.data
        })

class TreatmentHistoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TreatmentHistorySerializer
    
    def get_queryset(self):
        mapping_id = self.kwargs['mapping_id']
        return TreatmentHistory.objects.filter(
            mapping_id=mapping_id
        ).select_related('created_by')
    
    def perform_create(self, serializer):
        mapping_id = self.kwargs['mapping_id']
        mapping = get_object_or_404(PatientDoctorMapping, id=mapping_id)
        serializer.save(mapping=mapping, created_by=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'message': _('Treatment history retrieved successfully'),
            'data': response.data,
            'count': len(response.data)
        })