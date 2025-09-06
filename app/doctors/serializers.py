from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Doctor

class DoctorSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source='created_by.email')
    age = serializers.ReadOnlyField()
    specialization_display = serializers.ReadOnlyField(source='get_specialization_display')
    gender_display = serializers.ReadOnlyField(source='get_gender_display')
    
    class Meta:
        model = Doctor
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'created_by', 'age')
    
    def validate_license_number(self, value):
        # Check if license number is unique (excluding current instance for updates)
        instance = self.instance
        if instance:
            if Doctor.objects.exclude(id=instance.id).filter(license_number=value).exists():
                raise serializers.ValidationError(_("A doctor with this license number already exists"))
        else:
            if Doctor.objects.filter(license_number=value).exists():
                raise serializers.ValidationError(_("A doctor with this license number already exists"))
        return value
    
    def validate_years_of_experience(self, value):
        if value > 60:
            raise serializers.ValidationError(_("Years of experience cannot exceed 60"))
        return value
    
    def validate_consultation_fee(self, value):
        if value < 0:
            raise serializers.ValidationError(_("Consultation fee cannot be negative"))
        return value
    
    def validate_date_of_birth(self, value):
        from datetime import date
        if value and value > date.today():
            raise serializers.ValidationError(_("Date of birth cannot be in the future"))
        return value

class DoctorListSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()
    created_by_email = serializers.ReadOnlyField(source='created_by.email')
    specialization_display = serializers.ReadOnlyField(source='get_specialization_display')
    
    class Meta:
        model = Doctor
        fields = (
            'id', 'first_name', 'last_name', 'specialization', 'specialization_display',
            'license_number', 'hospital_affiliation', 'years_of_experience',
            'contact_number', 'email', 'is_available', 'consultation_fee',
            'created_at', 'created_by_email', 'age'
        )

class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ('id', 'is_available')