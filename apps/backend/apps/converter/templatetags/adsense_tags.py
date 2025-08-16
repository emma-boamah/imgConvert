from django import template
from django.utils.safestring import mark_safe
from ..content_models import AdSenseSettings, SiteSettings
from django.db.utils import OperationalError, ProgrammingError

register = template.Library()

@register.simple_tag
def adsense_head_code():
    """Insert AdSense head code for auto ads"""
    try:
        config = AdSenseSettings.get_config()
    except (OperationalError, ProgrammingError):
        return ""
    
    if not getattr(config, 'publisher_id', ''):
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
    try:
        config = AdSenseSettings.get_config()
        publisher_id = getattr(config, 'publisher_id', '')
        default_slot = getattr(config, 'ad_unit_id', '')
    except (OperationalError, ProgrammingError):
        publisher_id = ''
        default_slot = ''
    
    return {
        'publisher_id': publisher_id,
        'slot_id': slot_id or default_slot,
        'width': width,
        'height': height,
        'responsive': responsive,
        'ad_format': ad_format,
        'show_ad': bool(publisher_id),
    }

@register.inclusion_tag('adsense/in_article_ad.html')
def adsense_in_article_ad(slot_id=None):
    """Display an in-article AdSense ad"""
    try:
        config = AdSenseSettings.get_config()
        publisher_id = getattr(config, 'publisher_id', '')
        default_slot = getattr(config, 'ad_unit_id', '')
    except (OperationalError, ProgrammingError):
        publisher_id = ''
        default_slot = ''
    
    return {
        'publisher_id': publisher_id,
        'slot_id': slot_id or default_slot,
        'show_ad': bool(publisher_id),
    }

@register.inclusion_tag('adsense/sidebar_ad.html')
def adsense_sidebar_ad(slot_id=None):
    """Display a sidebar AdSense ad"""
    try:
        config = AdSenseSettings.get_config()
        publisher_id = getattr(config, 'publisher_id', '')
        default_slot = getattr(config, 'ad_unit_id', '')
    except (OperationalError, ProgrammingError):
        publisher_id = ''
        default_slot = ''
    
    return {
        'publisher_id': publisher_id,
        'slot_id': slot_id or default_slot,
        'show_ad': bool(publisher_id),
    }

@register.simple_tag
def google_analytics_code():
    """Insert Google Analytics tracking code"""
    try:
        ga_id = SiteSettings.get_setting('google_analytics_id')
    except (OperationalError, ProgrammingError):
        ga_id = ''
    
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
