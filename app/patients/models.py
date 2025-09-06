from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _

class Patient(models.Model):
    class GenderChoices(models.TextChoices):
        MALE = 'M', _('Male')
        FEMALE = 'F', _('Female')
        OTHER = 'O', _('Other')
        UNSPECIFIED = 'U', _('Prefer not to say')
    
    class BloodTypeChoices(models.TextChoices):
        A_POSITIVE = 'A+', _('A+')
        A_NEGATIVE = 'A-', _('A-')
        B_POSITIVE = 'B+', _('B+')
        B_NEGATIVE = 'B-', _('B-')
        AB_POSITIVE = 'AB+', _('AB+')
        AB_NEGATIVE = 'AB-', _('AB-')
        O_POSITIVE = 'O+', _('O+')
        O_NEGATIVE = 'O-', _('O-')
        UNKNOWN = 'UN', _('Unknown')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='patients'
    )
    first_name = models.CharField(_('first name'), max_length=100)
    last_name = models.CharField(_('last name'), max_length=100)
    date_of_birth = models.DateField(_('date of birth'))
    gender = models.CharField(
        _('gender'), 
        max_length=1, 
        choices=GenderChoices.choices, 
        default=GenderChoices.UNSPECIFIED
    )
    contact_number = models.CharField(_('contact number'), max_length=15)
    emergency_contact = models.CharField(_('emergency contact'), max_length=15, blank=True, null=True)
    email = models.EmailField(_('email'), blank=True, null=True)
    address = models.TextField(_('address'), blank=True, null=True)
    blood_type = models.CharField(
        _('blood type'), 
        max_length=3, 
        choices=BloodTypeChoices.choices, 
        default=BloodTypeChoices.UNKNOWN
    )
    height = models.DecimalField(
        _('height (cm)'), 
        max_digits=5, 
        decimal_places=2, 
        blank=True, 
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(300)]
    )
    weight = models.DecimalField(
        _('weight (kg)'), 
        max_digits=5, 
        decimal_places=2, 
        blank=True, 
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(500)]
    )
    medical_history = models.TextField(_('medical history'), blank=True, null=True)
    allergies = models.TextField(_('allergies'), blank=True, null=True)
    current_medications = models.TextField(_('current medications'), blank=True, null=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        db_table = 'patients'
        verbose_name = _('patient')
        verbose_name_plural = _('patients')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_by', 'is_active']),
            models.Index(fields=['last_name', 'first_name']),
        ]
    
    def __str__(self):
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
        """Soft delete the patient by marking as inactive"""
        self.is_active = False
        self.save()