import django_filters
from django.utils.translation import gettext_lazy as _
from .models import PatientDoctorMapping

class PatientDoctorMappingFilter(django_filters.FilterSet):
    patient = django_filters.NumberFilter(field_name='patient__id')
    doctor = django_filters.NumberFilter(field_name='doctor__id')
    status = django_filters.ChoiceFilter(choices=PatientDoctorMapping.StatusChoices.choices)
    is_active = django_filters.BooleanFilter()
    start_date = django_filters.DateFilter(field_name='start_date', lookup_expr='gte')
    end_date = django_filters.DateFilter(field_name='end_date', lookup_expr='lte')
    assignment_date = django_filters.DateFromToRangeFilter()
    
    class Meta:
        model = PatientDoctorMapping
        fields = ['patient', 'doctor', 'status', 'is_active']