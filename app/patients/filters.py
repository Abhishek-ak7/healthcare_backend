import django_filters
from django.utils.translation import gettext_lazy as _
from .models import Patient

class PatientFilter(django_filters.FilterSet):
    first_name = django_filters.CharFilter(
        lookup_expr='icontains',
        label=_('First Name Contains')
    )
    last_name = django_filters.CharFilter(
        lookup_expr='icontains',
        label=_('Last Name Contains')
    )
    min_age = django_filters.NumberFilter(
        method='filter_min_age',
        label=_('Minimum Age')
    )
    max_age = django_filters.NumberFilter(
        method='filter_max_age',
        label=_('Maximum Age')
    )
    gender = django_filters.ChoiceFilter(
        choices=Patient.GenderChoices.choices,
        label=_('Gender')
    )
    blood_type = django_filters.ChoiceFilter(
        choices=Patient.BloodTypeChoices.choices,
        label=_('Blood Type')
    )
    
    class Meta:
        model = Patient
        fields = ['first_name', 'last_name', 'gender', 'blood_type']
    
    def filter_min_age(self, queryset, name, value):
        from datetime import date
        from dateutil.relativedelta import relativedelta
        
        max_birth_date = date.today() - relativedelta(years=value)
        return queryset.filter(date_of_birth__lte=max_birth_date)
    
    def filter_max_age(self, queryset, name, value):
        from datetime import date
        from dateutil.relativedelta import relativedelta
        
        min_birth_date = date.today() - relativedelta(years=value + 1)
        return queryset.filter(date_of_birth__gt=min_birth_date)