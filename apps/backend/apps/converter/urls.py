from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("convert/", views.convert_image, name="convert"),
    path('test-heic/', views.test_heic_support, name='test_heic'),
]