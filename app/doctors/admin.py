from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Doctor

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        'first_name', 'last_name', 'specialization', 'license_number',
        'hospital_affiliation', 'years_of_experience', 'contact_number',
        'email', 'is_available', 'consultation_fee', 'created_by', 'created_at'
    )
    list_filter = ('specialization', 'is_available', 'gender', 'created_at')
    search_fields = (
        'first_name', 'last_name', 'email', 'contact_number', 
        'license_number', 'hospital_affiliation', 'created_by__email'
    )
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    fieldsets = (
        (_('Personal Information'), {
            'fields': ('first_name', 'last_name', 'gender', 'date_of_birth')
        }),
        (_('Professional Information'), {
            'fields': ('specialization', 'license_number', 'hospital_affiliation', 'years_of_experience')
        }),
        (_('Contact Information'), {
            'fields': ('contact_number', 'email', 'address')
        }),
        (_('Professional Details'), {
            'fields': ('consultation_fee', 'bio', 'education', 'certifications', 'languages_spoken')
        }),
        (_('Status'), {
            'fields': ('is_available',)
        }),
        (_('Metadata'), {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)