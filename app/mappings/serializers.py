from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import PatientDoctorMapping, TreatmentHistory
from app.patients.serializers import PatientListSerializer
from app.doctors.serializers import DoctorListSerializer

class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    patient_details = PatientListSerializer(source='patient', read_only=True)
    doctor_details = DoctorListSerializer(source='doctor', read_only=True)
    assigned_by_email = serializers.ReadOnlyField(source='assigned_by.email')
    is_current = serializers.ReadOnlyField()
    
    class Meta:
        model = PatientDoctorMapping
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'assigned_by', 'assignment_date')
    
    def validate(self, data):
        # Check if patient and doctor are active/available
        patient = data.get('patient') or self.instance.patient if self.instance else None
        doctor = data.get('doctor') or self.instance.doctor if self.instance else None
        
        if patient and not patient.is_active:
            raise serializers.ValidationError({"patient": _("Cannot assign an inactive patient")})
        
        if doctor and not doctor.is_available:
            raise serializers.ValidationError({"doctor": _("Cannot assign to an unavailable doctor")})
        
        # Validate date logic
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({"end_date": _("End date cannot be before start date")})
        
        return data

class PatientDoctorMappingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientDoctorMapping
        fields = ('patient', 'doctor', 'status', 'start_date', 'end_date', 'reason', 'notes')
    
    def validate(self, data):
        patient = data.get('patient')
        doctor = data.get('doctor')
        
        if patient and doctor:
            # Check for existing active mapping
            existing_mapping = PatientDoctorMapping.objects.filter(
                patient=patient,
                doctor=doctor,
                is_active=True
            ).exists()
            
            if existing_mapping:
                raise serializers.ValidationError(
                    _("An active mapping already exists for this patient and doctor")
                )
        
        return data

class TreatmentHistorySerializer(serializers.ModelSerializer):
    created_by_email = serializers.ReadOnlyField(source='created_by.email')
    
    class Meta:
        model = TreatmentHistory
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'created_by')

class PatientDoctorMappingListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.full_name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.get_specialization_display', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)
    is_current = serializers.ReadOnlyField()
    
    class Meta:
        model = PatientDoctorMapping
        fields = (
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name', 
            'doctor_specialization', 'status', 'assignment_date',
            'start_date', 'end_date', 'is_active', 'is_current',
            'assigned_by', 'assigned_by_name', 'created_at'
        )