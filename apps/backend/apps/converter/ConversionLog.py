from django.db import models
from django.conf import settings

class ConversionLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL
    )
    session_id = models.CharField(max_length=100, blank=True)
    num_files = models.PositiveIntegerField()
    total_size = models.BigIntegerField()  # in bytes
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)