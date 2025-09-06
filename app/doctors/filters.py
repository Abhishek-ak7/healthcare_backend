import django_filters
from django.utils.translation import gettext_lazy as _
from .models import Doctor

class DoctorFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(
        lookup_expr='icontains',
        label=_('First Name Contains')
    )
    last_name = django_filters.CharFilter(
        lookup_expr='icontains',
        label=_('Last Name Contains')
    )
    specialization = django_filters.ChoiceFilter(
        choices=Doctor.SpecializationChoices.choices,
        label=_('Specialization')
    )
    min_experience = django_filters.NumberFilter(
        field_name='years_of_experience',
        lookup_expr='gte',
        label=_('Minimum Experience (years)')
    )
    max_experience = django_filters.NumberFilter(
        field_name='years_of_experience',
        lookup_expr='lte',
        label=_('Maximum Experience (years)')
    )
    min_fee = django_filters.NumberFilter(
        field_name='consultation_fee',
        lookup_expr='gte',
        label=_('Minimum Consultation Fee')
    )
    max_fee = django_filters.NumberFilter(
        field_name='consultation_fee',
        lookup_expr='lte',
        label=_('Maximum Consultation Fee')
    )
    hospital = django_filters.CharFilter(
        field_name='hospital_affiliation',
        lookup_expr='icontains',
        label=_('Hospital Affiliation Contains')
    )
    is_available = django_filters.BooleanFilter(
        field_name='is_available',
        label=_('Is Available')
    )
    
    class Meta:
        model = Doctor
        fields = ['specialization', 'is_available']