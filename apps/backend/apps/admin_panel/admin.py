from django.contrib import admin

from apps.converter.content_models import BlogArticle
from apps.admin_panel.models import TipOfTheDay

@admin.register(BlogArticle)
class BlogArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'created_by', 'created_at', 'is_published')
    search_fields = ('title', 'slug', 'summary', 'content')
    list_filter = ('is_published', 'created_at', 'created_by')
    prepopulated_fields = {"slug": ("title",)}
    ordering = ('-created_at',)


@admin.register(TipOfTheDay)
class TipOfTheDayAdmin(admin.ModelAdmin):
    list_display = ('text', 'is_active', 'created_at', 'updated_at')
    search_fields = ('text',)
    list_filter = ('is_active', 'created_at', 'updated_at')
    ordering = ('-updated_at',)
