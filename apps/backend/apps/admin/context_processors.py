from ..converter.content_models import AdSenseSettings, SiteSettings

def adsense_context(request):
    """Add AdSense configuration to template context"""
    config = AdSenseSettings.get_config()
    
    return {
        'adsense_enabled': bool(config.publisher_id),
        'adsense_publisher_id': config.publisher_id,
        'adsense_auto_ads': config.auto_ads_enabled,
        'site_title': SiteSettings.get_setting('site_title', 'ImgConvert'),
        'site_description': SiteSettings.get_setting('site_description', 'Online Image Converter'),
    }

def analytics_context(request):
    """Add analytics configuration to template context"""
    return {
        'google_analytics_id': SiteSettings.get_setting('google_analytics_id', ''),
    }
