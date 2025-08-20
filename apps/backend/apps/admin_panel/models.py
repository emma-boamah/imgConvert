
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

# --- TipOfTheDay model for fun facts/tips ---
class TipOfTheDay(models.Model):
    text = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'tip_of_the_day'
        verbose_name = 'Tip of the Day'
        verbose_name_plural = 'Tips of the Day'

    def __str__(self):
        return self.text[:60] + ('...' if len(self.text) > 60 else '')

    @classmethod
    def get_tip(cls):
        # Get today's tip (random active tip)
        tips = cls.objects.filter(is_active=True)
        if not tips.exists():
            return "Did you know? You can convert images to WebP for smaller file sizes!"
        # Optionally rotate daily by date
        import datetime
        today = datetime.date.today().toordinal()
        tip = tips[today % tips.count()]
        return tip.text

# --- SiteSettings model for site-wide configuration ---
class SiteSettings(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'site_settings'
        verbose_name = 'Site Setting'
        verbose_name_plural = 'Site Settings'

    @classmethod
    def get_setting(cls, key, default=None):
        obj = cls.objects.filter(key=key).first()
        return obj.value if obj else default

    @classmethod
    def set_setting(cls, key, value, user=None, description=None):
        obj, created = cls.objects.get_or_create(key=key, defaults={'value': value, 'updated_by': user})
        if not created:
            obj.value = value
            obj.updated_by = user
            obj.save()
        return obj

class VisitorSession(models.Model):
    session_id = models.UUIDField(default=uuid.uuid4, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    first_visit = models.DateTimeField(default=timezone.now)
    last_activity = models.DateTimeField(default=timezone.now)
    page_views = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'visitor_sessions'

class PageView(models.Model):
    session = models.ForeignKey(VisitorSession, on_delete=models.CASCADE)
    page_url = models.URLField()
    page_title = models.CharField(max_length=200, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    referrer = models.URLField(blank=True)
    time_on_page = models.IntegerField(default=0)  # seconds
    
    class Meta:
        db_table = 'page_views'

class ConversionEvent(models.Model):
    session = models.ForeignKey(VisitorSession, on_delete=models.CASCADE)
    event_type = models.CharField(max_length=50)  # 'image_conversion', 'download', etc.
    file_format = models.CharField(max_length=20, blank=True)
    file_size_kb = models.IntegerField(blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'conversion_events'

class AdminActivity(models.Model):
    admin_user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=100)
    description = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField()

    class Meta:
        db_table = 'admin_activities'

# --- AdSenseSettings model for AdSense integration ---
class AdSenseSettings(models.Model):
    publisher_id = models.CharField(max_length=50, blank=True)
    ad_unit_id = models.CharField(max_length=50, blank=True)
    auto_ads_enabled = models.BooleanField(default=True)
    ads_txt_content = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'adsense_config'
        verbose_name = 'AdSense Settings'
        verbose_name_plural = 'AdSense Settings'

    @classmethod
    def get_config(cls):
        # Return the first config or a default instance
        return cls.objects.first() or cls()
