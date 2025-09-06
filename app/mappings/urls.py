from django.urls import path
from .views import (
    PatientDoctorMappingListCreateView,
    PatientDoctorMappingDetailView,
    PatientDoctorMappingByPatientView,
    CompleteMappingView,
    TreatmentHistoryListCreateView
)

urlpatterns = [
    path('', PatientDoctorMappingListCreateView.as_view(), name='mapping-list-create'),
    path('<int:pk>/', PatientDoctorMappingDetailView.as_view(), name='mapping-detail'),
    path('patient/<int:patient_id>/', PatientDoctorMappingByPatientView.as_view(), name='mapping-by-patient'),
    path('<int:pk>/complete/', CompleteMappingView.as_view(), name='mapping-complete'),
    path('<int:mapping_id>/treatment-history/', TreatmentHistoryListCreateView.as_view(), name='treatment-history'),
]