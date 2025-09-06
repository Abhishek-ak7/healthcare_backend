from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import PatientDoctorMapping, TreatmentHistory

@admin.register(PatientDoctorMapping)
class PatientDoctorMappingAdmin(admin.ModelAdmin):
    list_display = (
        'patient', 'doctor', 'status', 'is_active', 
        'assignment_date', 'assigned_by', 'created_at'
    )
    list_filter = ('status', 'is_active', 'assignment_date', 'created_at')
    search_fields = (
        'patient__first_name', 'patient__last_name',
        'doctor__first_name', 'doctor__last_name',
        'assigned_by__email', 'reason'
    )
    readonly_fields = ('assignment_date', 'created_at', 'updated_at', 'assigned_by')
    fieldsets = (
        (_('Mapping Details'), {
            'fields': ('patient', 'doctor', 'status', 'is_active')
        }),
        (_('Date Information'), {
            'fields': ('assignment_date', 'start_date', 'end_date')
        }),
        (_('Additional Information'), {
            'fields': ('reason', 'notes'),
            'classes': ('collapse',)
        }),
        (_('Metadata'), {
            'fields': ('assigned_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new object
            obj.assigned_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(TreatmentHistory)
class TreatmentHistoryAdmin(admin.ModelAdmin):
    list_display = ('mapping', 'treatment_date', 'created_by', 'created_at')
    list_filter = ('treatment_date', 'created_at')
    search_fields = (
        'mapping__patient__first_name', 'mapping__patient__last_name',
        'mapping__doctor__first_name', 'mapping__doctor__last_name',
        'diagnosis', 'prescription'
    )
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)