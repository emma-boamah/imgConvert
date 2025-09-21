from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("convert/", views.convert_image, name="convert"),
    path("preview/", views.preview_image, name="preview_image"),
    path("download/", views.download_converted_image, name="download_converted_image"),
    path("clear-converted/", views.clear_converted_images, name="clear_converted_images"),


    # New ZIP download routes
    path("download-zip/tempfile/", views.download_zip_tempfile, name="download_zip_tempfile"),
    path("download-zip/stream/", views.download_zip_stream, name="download_zip_stream"),

    path("test-heif/", views.test_heif_support, name="test_heif"),
    path("how-it-works/", views.how_it_works, name="how_it_works"),
    path("blog/", views.blog_index, name="blog_index"),
    path("blog/<slug:slug>/", views.blog_article, name="blog_article"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
]
