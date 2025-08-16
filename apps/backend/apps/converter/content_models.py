from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class BlogArticle(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    summary = models.TextField()
    content = models.TextField(blank=True)
    template_name = models.CharField(max_length=200, default='blog/article_detail.html')
    meta_description = models.CharField(max_length=160, blank=True)
    keywords = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    is_published = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'blog_articles'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title

class SiteSettings(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'site_settings'
    
    @classmethod
    def get_setting(cls, key, default=''):
        try:
            return cls.objects.get(key=key).value
        except cls.DoesNotExist:
            return default
    
    @classmethod
    def set_setting(cls, key, value, user, description=''):
        setting, created = cls.objects.get_or_create(
            key=key,
            defaults={'value': value, 'updated_by': user, 'description': description}
        )
        if not created:
            setting.value = value
            setting.updated_by = user
            if description:
                setting.description = description
            setting.save()
        return setting

class AdSenseSettings(models.Model):
    publisher_id = models.CharField(max_length=50, blank=True)
    ad_unit_id = models.CharField(max_length=50, blank=True)
    auto_ads_enabled = models.BooleanField(default=False)
    ads_txt_content = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'adsense_config'
    
    @classmethod
    def get_config(cls):
        # Avoid creating record during template rendering if table/migration not ready
        return cls.objects.first() or cls()
