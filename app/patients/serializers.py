from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from .models import Patient

class PatientSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source='created_by.email')
    age = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'created_by', 'age')
    
    def validate_date_of_birth(self, value):
        from datetime import date
        if value > date.today():
            raise serializers.ValidationError(_("Date of birth cannot be in the future"))
        return value
    
    def validate_contact_number(self, value):
        # Basic phone number validation
        if not value.replace('+', '').replace(' ', '').replace('-', '').isdigit():
            raise serializers.ValidationError(_("Contact number must contain only digits and valid symbols"))
        return value
    
    def validate(self, data):
        # Additional validation that requires multiple fields
        height = data.get('height')
        weight = data.get('weight')
        
        if height and height <= 0:
            raise serializers.ValidationError({"height": _("Height must be positive")})
        
        if weight and weight <= 0:
            raise serializers.ValidationError({"weight": _("Weight must be positive")})
        
        return data

class PatientListSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()
    created_by_email = serializers.ReadOnlyField(source='created_by.email')
    
    class Meta:
        model = Patient
        fields = (
            'id', 'first_name', 'last_name', 'date_of_birth', 'age', 
            'gender', 'contact_number', 'email', 'blood_type',
            'is_active', 'created_at', 'created_by_email'
        )