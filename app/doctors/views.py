from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from django.utils.translation import gettext_lazy as _
from django.shortcuts import get_object_or_404

from .models import Doctor
from .serializers import DoctorSerializer, DoctorListSerializer, DoctorAvailabilitySerializer
from .permissions import IsOwner
from .filters import DoctorFilter

class DoctorListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = DoctorFilter
    search_fields = ['first_name', 'last_name', 'email', 'contact_number', 'license_number', 'hospital_affiliation']
    ordering_fields = ['created_at', 'updated_at', 'last_name', 'first_name', 'years_of_experience', 'consultation_fee']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return DoctorListSerializer
        return DoctorSerializer
    
    def get_queryset(self):
        return Doctor.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'message': _('Doctors retrieved successfully'),
            'data': response.data,
            'count': len(response.data)
        })

class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    serializer_class = DoctorSerializer
    queryset = Doctor.objects.all()
    
    def get_queryset(self):
        return Doctor.objects.filter(created_by=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'message': _('Doctor retrieved successfully'),
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': _('Doctor updated successfully'),
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.soft_delete()
        return Response({
            'message': _('Doctor deleted successfully')
        }, status=status.HTTP_204_NO_CONTENT)

class DoctorAvailabilityView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated, IsOwner]
    serializer_class = DoctorAvailabilitySerializer
    queryset = Doctor.objects.all()
    
    def get_queryset(self):
        return Doctor.objects.filter(created_by=self.request.user)
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': _('Doctor availability updated successfully'),
            'data': serializer.data
        })

class PublicDoctorListView(generics.ListAPIView):
    """Public endpoint to view available doctors (no authentication required)"""
    permission_classes = []
    serializer_class = DoctorListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = DoctorFilter
    search_fields = ['first_name', 'last_name', 'specialization', 'hospital_affiliation']
    ordering_fields = ['last_name', 'first_name', 'years_of_experience', 'consultation_fee']
    ordering = ['last_name', 'first_name']
    
    def get_queryset(self):
        return Doctor.objects.filter(is_available=True)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'message': _('Available doctors retrieved successfully'),
            'data': response.data,
            'count': len(response.data)
        })