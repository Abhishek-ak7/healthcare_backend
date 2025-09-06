from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from app.patients.models import Patient
from app.doctors.models import Doctor

class PatientDoctorMapping(models.Model):
    class StatusChoices(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Active')
        COMPLETED = 'COMPLETED', _('Completed')
        CANCELLED = 'CANCELLED', _('Cancelled')
        PENDING = 'PENDING', _('Pending')
    
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE, 
        related_name='doctor_mappings'
    )
    doctor = models.ForeignKey(
        Doctor, 
        on_delete=models.CASCADE, 
        related_name='patient_mappings'
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='assigned_mappings'
    )
    status = models.CharField(
        _('status'), 
        max_length=10, 
        choices=StatusChoices.choices, 
        default=StatusChoices.ACTIVE
    )
    assignment_date = models.DateTimeField(_('assignment date'), auto_now_add=True)
    start_date = models.DateField(_('start date'), blank=True, null=True)
    end_date = models.DateField(_('end date'), blank=True, null=True)
    reason = models.TextField(_('reason for assignment'), blank=True, null=True)
    notes = models.TextField(_('additional notes'), blank=True, null=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        db_table = 'patient_doctor_mappings'
        verbose_name = _('patient-doctor mapping')
        verbose_name_plural = _('patient-doctor mappings')
        ordering = ['-created_at']
        unique_together = ['patient', 'doctor', 'is_active']
        indexes = [
            models.Index(fields=['patient', 'doctor', 'is_active']),
            models.Index(fields=['status', 'is_active']),
            models.Index(fields=['assignment_date']),
        ]
    
    def __str__(self):
        return f"{self.patient} - {self.doctor} ({self.status})"
    
    def clean(self):
        """Validate the mapping before saving"""
        # Check if patient and doctor are active
        if not self.patient.is_active:
            raise ValidationError(_("Cannot assign an inactive patient"))
        
        if not self.doctor.is_available:
            raise ValidationError(_("Cannot assign to an unavailable doctor"))
        
        # Check for active duplicate mapping
        if self.is_active:
            existing_active = PatientDoctorMapping.objects.filter(
                patient=self.patient,
                doctor=self.doctor,
                is_active=True
            ).exclude(pk=self.pk if self.pk else None)
            
            if existing_active.exists():
                raise ValidationError(_("An active mapping already exists for this patient and doctor"))
        
        # Validate date logic
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError(_("End date cannot be before start date"))
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    def soft_delete(self):
        """Soft delete the mapping by marking as inactive"""
        self.is_active = False
        self.status = self.StatusChoices.CANCELLED
        self.save()
    
    def complete_mapping(self):
        """Mark the mapping as completed"""
        self.status = self.StatusChoices.COMPLETED
        self.is_active = False
        self.save()
    
    @property
    def is_current(self):
        """Check if this is a current active mapping"""
        return self.is_active and self.status == self.StatusChoices.ACTIVE

class TreatmentHistory(models.Model):
    mapping = models.ForeignKey(
        PatientDoctorMapping,
        on_delete=models.CASCADE,
        related_name='treatment_history'
    )
    treatment_date = models.DateTimeField(_('treatment date'))
    diagnosis = models.TextField(_('diagnosis'))
    prescription = models.TextField(_('prescription'), blank=True, null=True)
    notes = models.TextField(_('notes'), blank=True, null=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_treatments'
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    class Meta:
        db_table = 'treatment_history'
        verbose_name = _('treatment history')
        verbose_name_plural = _('treatment histories')
        ordering = ['-treatment_date']
    
    def __str__(self):
        return f"{self.mapping} - {self.treatment_date}"