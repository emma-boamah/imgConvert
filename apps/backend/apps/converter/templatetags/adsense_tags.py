from django import template
from django.utils.safestring import mark_safe
from ..content_models import AdSenseSettings, SiteSettings

register = template.Library()

@register.simple_tag
def adsense_head_code():
    """Insert AdSense head code for auto ads"""
    config = AdSenseSettings.get_config()
    
    if not config.publisher_id:
        return ""
    
    if config.auto_ads_enabled:
        return mark_safe(f'''
        <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={config.publisher_id}"
                crossorigin="anonymous"></script>
        <script>
            (adsbygoogle = window.adsbygoogle || []).push({{
                google_ad_client: "{config.publisher_id}",
                enable_page_level_ads: true
            }});
        </script>
        ''')
    else:
        return mark_safe(f'''
        <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={config.publisher_id}"
                crossorigin="anonymous"></script>
        ''')

@register.inclusion_tag('adsense/display_ad.html')
def adsense_display_ad(slot_id, width=320, height=100, responsive=True, ad_format="auto"):
    """Display an AdSense ad unit"""
    config = AdSenseSettings.get_config()
    
    return {
        'publisher_id': config.publisher_id,
        'slot_id': slot_id or config.ad_unit_id,
        'width': width,
        'height': height,
        'responsive': responsive,
        'ad_format': ad_format,
        'show_ad': bool(config.publisher_id),
    }

@register.inclusion_tag('adsense/in_article_ad.html')
def adsense_in_article_ad(slot_id=None):
    """Display an in-article AdSense ad"""
    config = AdSenseSettings.get_config()
    
    return {
        'publisher_id': config.publisher_id,
        'slot_id': slot_id or config.ad_unit_id,
        'show_ad': bool(config.publisher_id),
    }

@register.inclusion_tag('adsense/sidebar_ad.html')
def adsense_sidebar_ad(slot_id=None):
    """Display a sidebar AdSense ad"""
    config = AdSenseSettings.get_config()
    
    return {
        'publisher_id': config.publisher_id,
        'slot_id': slot_id or config.ad_unit_id,
        'show_ad': bool(config.publisher_id),
    }

@register.simple_tag
def google_analytics_code():
    """Insert Google Analytics tracking code"""
    ga_id = SiteSettings.get_setting('google_analytics_id')
    
    if not ga_id:
        return ""
    
    return mark_safe(f'''
    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', '{ga_id}');
    </script>
    ''')

@register.simple_tag
def adsense_compliance_notice():
    """Display AdSense compliance notice"""
    return mark_safe('''
    <div class="adsense-notice" style="font-size: 12px; color: #666; margin: 10px 0;">
        <p>This site uses cookies from Google to deliver its services and to analyze traffic. 
        <a href="/privacy/" style="color: #1a73e8;">Learn more</a></p>
    </div>
    ''')
