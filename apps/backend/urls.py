from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.converter.urls')),
    path('admin-panel/', include('apps.admin_panel.urls')),  # Updated admin panel URL include
]
