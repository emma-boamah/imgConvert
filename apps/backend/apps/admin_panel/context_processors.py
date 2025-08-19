from .models import AdSenseSettings

from .models import VisitorSession, PageView

def adsense_context(request):
    """Add AdSense configuration to template context"""
    config = AdSenseSettings.get_config()
    
    return {
        'adsense_enabled': bool(config.publisher_id),
        'adsense_publisher_id': config.publisher_id,
        'adsense_auto_ads': config.auto_ads_enabled,
    }


def analytics_context(request):
    """Add Analytics configuration to template context (real tracking)"""
    session_id = request.session.get('visitor_session_id')
    page_url = request.path
    page_title = ''  # You can set this from view/template if needed
    tracking_info = {}

    if session_id:
        try:
            session = VisitorSession.objects.get(session_id=session_id)
            page_views = PageView.objects.filter(session=session).count()
            tracking_info = {
                'analytics_enabled': True,
                'visitor_ip': session.ip_address,
                'visitor_country': session.country,
                'visitor_city': session.city,
                'page_views': page_views,
                'current_page_url': page_url,
                'current_page_title': page_title,
            }
        except VisitorSession.DoesNotExist:
            tracking_info = {
                'analytics_enabled': True,
                'visitor_ip': request.META.get('REMOTE_ADDR', ''),
                'visitor_country': '',
                'visitor_city': '',
                'page_views': 0,
                'current_page_url': page_url,
                'current_page_title': page_title,
            }
    else:
        tracking_info = {
            'analytics_enabled': True,
            'visitor_ip': request.META.get('REMOTE_ADDR', ''),
            'visitor_country': '',
            'visitor_city': '',
            'page_views': 0,
            'current_page_url': page_url,
            'current_page_title': page_title,
        }
    return tracking_info


