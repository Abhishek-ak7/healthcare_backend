from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _

class Doctor(models.Model):
    class SpecializationChoices(models.TextChoices):
        CARDIOLOGY = 'CAR', _('Cardiology')
        DERMATOLOGY = 'DER', _('Dermatology')
        NEUROLOGY = 'NEU', _('Neurology')
        PEDIATRICS = 'PED', _('Pediatrics')
        ORTHOPEDICS = 'ORT', _('Orthopedics')
        GYNECOLOGY = 'GYN', _('Gynecology')
        ONCOLOGY = 'ONC', _('Oncology')
        PSYCHIATRY = 'PSY', _('Psychiatry')
        RADIOLOGY = 'RAD', _('Radiology')
        SURGERY = 'SUR', _('Surgery')
        INTERNAL_MEDICINE = 'INT', _('Internal Medicine')
        EMERGENCY_MEDICINE = 'EME', _('Emergency Medicine')
        OTHER = 'OTH', _('Other')
    
    class GenderChoices(models.TextChoices):
        MALE = 'M', _('Male')
        FEMALE = 'F', _('Female')
        OTHER = 'O', _('Other')
        UNSPECIFIED = 'U', _('Prefer not to say')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='doctors'
    )
    first_name = models.CharField(_('first name'), max_length=100)
    last_name = models.CharField(_('last name'), max_length=100)
    specialization = models.CharField(
        _('specialization'), 
        max_length=3, 
        choices=SpecializationChoices.choices
    )
    license_number = models.CharField(_('license number'), max_length=50, unique=True)
    hospital_affiliation = models.CharField(_('hospital affiliation'), max_length=200)
    years_of_experience = models.PositiveIntegerField(
        _('years of experience'),
        validators=[MinValueValidator(0), MaxValueValidator(60)]
    )
    contact_number = models.CharField(_('contact number'), max_length=15)
    email = models.EmailField(_('email'))
    address = models.TextField(_('address'), blank=True, null=True)
    gender = models.CharField(
        _('gender'), 
        max_length=1, 
        choices=GenderChoices.choices, 
        default=GenderChoices.UNSPECIFIED
    )
    date_of_birth = models.DateField(_('date of birth'), blank=True, null=True)
    is_available = models.BooleanField(_('available'), default=True)
    consultation_fee = models.DecimalField(
        _('consultation fee'), 
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    bio = models.TextField(_('bio'), blank=True, null=True)
    education = models.TextField(_('education'), blank=True, null=True)
    certifications = models.TextField(_('certifications'), blank=True, null=True)
    languages_spoken = models.CharField(_('languages spoken'), max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        db_table = 'doctors'
        verbose_name = _('doctor')
        verbose_name_plural = _('doctors')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['specialization', 'is_available']),
            models.Index(fields=['last_name', 'first_name']),
            models.Index(fields=['license_number']),
        ]
    
    def __str__(self):
        return f"Dr. {self.first_name} {self.last_name} ({self.get_specialization_display()})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def age(self):
        from datetime import date
        if self.date_of_birth:
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None
    
    def soft_delete(self):
        """Soft delete the doctor by marking as unavailable"""
        self.is_available = False
        self.save()