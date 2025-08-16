from django.urls import path, include
from django.contrib import admin
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("convert/", views.convert_image, name="convert"),
    path('test-heif/', views.test_heif_support, name='test_heif'),
    path('how-it-works/', views.how_it_works, name='how_it_works'),
    path('blog/', views.blog_index, name='blog_index'),
    path('blog/<slug:slug>/', views.blog_article, name='blog_article'),
    path('privacy/', views.privacy, name='privacy'),
    path('terms/', views.terms, name='terms'),
]