from django.urls import path
from .views import PatientListCreateView, PatientDetailView, PatientBulkDeleteView

urlpatterns = [
    path('', PatientListCreateView.as_view(), name='patient-list-create'),
    path('<int:pk>/', PatientDetailView.as_view(), name='patient-detail'),
    path('bulk-delete/', PatientBulkDeleteView.as_view(), name='patient-bulk-delete'),
]