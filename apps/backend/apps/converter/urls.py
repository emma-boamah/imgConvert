from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("convert/", views.convert_image, name="convert"),
    path('test-heif/', views.test_heif_support, name='test_heif'),
]