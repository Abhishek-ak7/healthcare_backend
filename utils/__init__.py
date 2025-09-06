"""
Utilities package for healthcare_backend project.
This package contains common utilities used across the application.
"""

# Import key utilities for easier access
from .exceptions import (
    HealthcareException,
    ValidationException,
    NotFoundException,
    PermissionDeniedException,
    DatabaseException
)

from .permissions import (
    IsHealthcareProvider,
    IsPatientOwner,
    IsDoctorOwner,
    CanAccessMedicalRecords
)

from .validators import (
    validate_phone_number,
    validate_email_domain,
    validate_date_of_birth,
    validate_medical_license
)

__all__ = [
    'HealthcareException',
    'ValidationException',
    'NotFoundException',
    'PermissionDeniedException',
    'DatabaseException',
    'IsHealthcareProvider',
    'IsPatientOwner',
    'IsDoctorOwner',
    'CanAccessMedicalRecords',
    'validate_phone_number',
    'validate_email_domain',
    'validate_date_of_birth',
    'validate_medical_license'
]