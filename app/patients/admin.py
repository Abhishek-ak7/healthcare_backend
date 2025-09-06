from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Patient

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        'first_name', 'last_name', 'date_of_birth', 'gender', 
        'blood_type', 'contact_number', 'email', 'created_by', 
        'is_active', 'created_at'
    )
    list_filter = ('gender', 'blood_type', 'is_active', 'created_at')
    search_fields = ('first_name', 'last_name', 'email', 'contact_number', 'created_by__email')
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    fieldsets = (
        (_('Personal Information'), {
            'fields': ('first_name', 'last_name', 'date_of_birth', 'gender')
        }),
        (_('Contact Information'), {
            'fields': ('contact_number', 'emergency_contact', 'email', 'address')
        }),
        (_('Medical Information'), {
            'fields': ('blood_type', 'height', 'weight', 'medical_history', 'allergies', 'current_medications')
        }),
        (_('Status'), {
            'fields': ('is_active',)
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