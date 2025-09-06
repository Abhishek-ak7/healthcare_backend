"""
Custom validators for healthcare_backend project.
"""
import re
import phonenumbers
from datetime import date
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.core.validators import BaseValidator
import logging

logger = logging.getLogger(__name__)

def validate_phone_number(value):
    """
    Validate phone number format using phonenumbers library.
    """
    if not value:
        return value
    
    try:
        # Parse the phone number
        parsed_number = phonenumbers.parse(value, None)
        
        # Check if it's a valid number
        if not phonenumbers.is_valid_number(parsed_number):
            raise ValidationError(_('Please enter a valid phone number.'))
        
        # Format the number in E.164 format
        formatted_number = phonenumbers.format_number(
            parsed_number, 
            phonenumbers.PhoneNumberFormat.E164
        )
        
        return formatted_number
        
    except phonenumbers.NumberParseException:
        raise ValidationError(_('Please enter a valid phone number.'))
    except Exception as e:
        logger.error(f"Phone number validation error: {e}")
        raise ValidationError(_('Error validating phone number.'))

def validate_email_domain(value):
    """
    Validate email domain to ensure it's from a reputable provider.
    This is a basic implementation - in production, you might want more checks.
    """
    if not value:
        return value
    
    # List of suspicious or disposable email domains
    suspicious_domains = [
        'tempmail.com', 'disposable.com', 'fake.com', 'example.com',
        'mailinator.com', 'guerrillamail.com', '10minutemail.com'
    ]
    
    domain = value.split('@')[-1].lower()
    
    if domain in suspicious_domains:
        raise ValidationError(_('Please use a valid email address from a reputable provider.'))
    
    return value

def validate_date_of_birth(value):
    """
    Validate date of birth to ensure it's reasonable.
    """
    if not value:
        return value
    
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    
    # Check if age is reasonable (between 0 and 120 years)
    if age < 0:
        raise ValidationError(_('Date of birth cannot be in the future.'))
    
    if age > 120:
        raise ValidationError(_('Please enter a valid date of birth.'))
    
    return value

def validate_medical_license(value):
    """
    Validate medical license number format.
    This is a basic implementation - real validation would depend on the country.
    """
    if not value:
        return value
    
    # Basic format check (alphanumeric, 6-15 characters)
    if not re.match(r'^[A-Za-z0-9]{6,15}$', value):
        raise ValidationError(_('Please enter a valid medical license number.'))
    
    return value

def validate_healthcare_id(value):
    """
    Validate healthcare ID format.
    """
    if not value:
        return value
    
    # Basic format check (alphanumeric with optional dashes)
    if not re.match(r'^[A-Za-z0-9\-]{8,20}$', value):
        raise ValidationError(_('Please enter a valid healthcare ID.'))
    
    return value

def validate_blood_type(value):
    """
    Validate blood type format.
    """
    valid_blood_types = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    
    if value and value not in valid_blood_types:
        raise ValidationError(_('Please enter a valid blood type.'))
    
    return value

def validate_height(value):
    """
    Validate height in centimeters.
    """
    if value is not None:
        if value <= 0:
            raise ValidationError(_('Height must be positive.'))
        if value > 300:  # 3 meters is unrealistic for humans
            raise ValidationError(_('Please enter a valid height.'))
    
    return value

def validate_weight(value):
    """
    Validate weight in kilograms.
    """
    if value is not None:
        if value <= 0:
            raise ValidationError(_('Weight must be positive.'))
        if value > 500:  # 500kg is unrealistic for humans
            raise ValidationError(_('Please enter a valid weight.'))
    
    return value

class AgeValidator(BaseValidator):
    """
    Validator for age range.
    """
    message = _('Age must be between %(limit_value)s years.')
    code = 'age_range'
    
    def compare(self, a, b):
        return not (b[0] <= a <= b[1])
    
    def clean(self, x):
        # Calculate age from date of birth
        today = date.today()
        age = today.year - x.year - ((today.month, today.day) < (x.month, x.day))
        return age

class FutureDateValidator(BaseValidator):
    """
    Validator to ensure date is not in the future.
    """
    message = _('Date cannot be in the future.')
    code = 'future_date'
    
    def compare(self, a, b):
        return a > b
    
    def clean(self, x):
        return x

class PastDateValidator(BaseValidator):
    """
    Validator to ensure date is not in the past.
    """
    message = _('Date cannot be in the past.')
    code = 'past_date'
    
    def compare(self, a, b):
        return a < b
    
    def clean(self, x):
        return x

def validate_emergency_contact(value):
    """
    Validate emergency contact information.
    """
    if value:
        # Should contain at least a name and phone number
        if len(value.strip()) < 10:
            raise ValidationError(_('Please provide complete emergency contact information.'))
    
    return value

def validate_medical_text(value):
    """
    Validate medical text fields for appropriate content.
    """
    if value:
        # Check for minimum length
        if len(value.strip()) < 5:
            raise ValidationError(_('Please provide more detailed information.'))
        
        # Check for suspicious content (very basic)
        suspicious_terms = ['script', 'javascript', 'http://', 'https://']
        lower_value = value.lower()
        
        for term in suspicious_terms:
            if term in lower_value:
                raise ValidationError(_('Please remove suspicious content from the text.'))
    
    return value