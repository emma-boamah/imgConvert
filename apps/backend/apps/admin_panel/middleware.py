import requests
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from .models import VisitorSession, PageView
import uuid

class AnalyticsMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Skip admin and static files
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return None
            
        # Get or create session
        session_id = request.session.get('analytics_session_id')
        if not session_id:
            session_id = str(uuid.uuid4())
            request.session['analytics_session_id'] = session_id
            
        # Get IP address
        ip_address = self.get_client_ip(request)
        
        # Get or create visitor session
        visitor_session, created = VisitorSession.objects.get_or_create(
            session_id=session_id,
            defaults={
                'ip_address': ip_address,
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            }
        )
        
        # Update location info if new session
        if created:
            self.update_location_info(visitor_session, ip_address)
            
        # Update last activity
        visitor_session.last_activity = timezone.now()
        visitor_session.page_views += 1
        visitor_session.save()
        
        # Create page view record
        PageView.objects.create(
            session=visitor_session,
            page_url=request.build_absolute_uri(),
            page_title=self.get_page_title(request.path),
            referrer=request.META.get('HTTP_REFERER', ''),
        )
        
        # Store session for use in views
        request.analytics_session = visitor_session
        
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
        
    def update_location_info(self, visitor_session, ip_address):
        try:
            # Use ipapi.co for geolocation (free tier available)
            response = requests.get(f'https://ipapi.co/{ip_address}/json/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                visitor_session.country = data.get('country_name', '')
                visitor_session.city = data.get('city', '')
                visitor_session.save()
        except:
            pass  # Fail silently if geolocation service is unavailable
            
    def get_page_title(self, path):
        titles = {
            '/': 'Image Converter - Home',
            '/blog/': 'Blog - Image Conversion Tips',
            '/how-it-works/': 'How It Works',
            '/privacy/': 'Privacy Policy',
            '/terms/': 'Terms of Service',
        }
        return titles.get(path, 'Image Converter')
