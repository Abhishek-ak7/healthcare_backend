from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # Admin panel
    path('admin/', admin.site.urls),
    
    # Authentication endpoints
    path('api/auth/', include('app.authentication.urls')),
    
    # Patient management endpoints
    path('api/patients/', include('app.patients.urls')),
    
    # Doctor management endpoints
    path('api/doctors/', include('app.doctors.urls')),
    
    # Patient-Doctor mapping endpoints
    path('api/mappings/', include('app.mappings.urls')),
    
    # JWT token endpoints
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# Add this for development debug toolbar (optional)
if False:  # Set to True for development
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns
