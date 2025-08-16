from django.db.models import Count, Q, Avg, Sum
from django.utils import timezone
from datetime import timedelta, datetime
from .models import VisitorSession, PageView, ConversionEvent
import json
from collections import defaultdict

class AnalyticsEngine:
    """Advanced analytics processing engine"""
    
    @staticmethod
    def get_visitor_metrics(days=30):
        """Get comprehensive visitor metrics"""
        start_date = timezone.now() - timedelta(days=days)
        
        # Basic metrics
        total_visitors = VisitorSession.objects.filter(first_visit__gte=start_date).count()
        total_page_views = PageView.objects.filter(timestamp__gte=start_date).count()
        total_conversions = ConversionEvent.objects.filter(timestamp__gte=start_date).count()
        
        # Calculate averages
        avg_pages_per_session = PageView.objects.filter(
            timestamp__gte=start_date
        ).count() / max(total_visitors, 1)
        
        # Bounce rate (sessions with only 1 page view)
        single_page_sessions = VisitorSession.objects.filter(
            first_visit__gte=start_date,
            page_views=1
        ).count()
        bounce_rate = (single_page_sessions / max(total_visitors, 1)) * 100
        
        # Conversion rate
        conversion_rate = (total_conversions / max(total_visitors, 1)) * 100
        
        return {
            'total_visitors': total_visitors,
            'total_page_views': total_page_views,
            'total_conversions': total_conversions,
            'avg_pages_per_session': round(avg_pages_per_session, 2),
            'bounce_rate': round(bounce_rate, 2),
            'conversion_rate': round(conversion_rate, 2),
        }
    
    @staticmethod
    def get_geographic_data(days=30):
        """Get detailed geographic breakdown"""
        start_date = timezone.now() - timedelta(days=days)
        
        # Country breakdown
        countries = VisitorSession.objects.filter(
            first_visit__gte=start_date
        ).exclude(country='').values('country').annotate(
            visitors=Count('id'),
            page_views=Sum('page_views')
        ).order_by('-visitors')[:20]
        
        # City breakdown for top countries
        cities = VisitorSession.objects.filter(
            first_visit__gte=start_date
        ).exclude(city='').values('country', 'city').annotate(
            visitors=Count('id')
        ).order_by('-visitors')[:15]
        
        return {
            'countries': list(countries),
            'cities': list(cities),
        }
    
    @staticmethod
    def get_time_series_data(days=30):
        """Get time series data for charts"""
        start_date = timezone.now() - timedelta(days=days)
        daily_data = []
        
        for i in range(days):
            date = start_date + timedelta(days=i)
            next_date = date + timedelta(days=1)
            
            visitors = VisitorSession.objects.filter(
                first_visit__gte=date,
                first_visit__lt=next_date
            ).count()
            
            page_views = PageView.objects.filter(
                timestamp__gte=date,
                timestamp__lt=next_date
            ).count()
            
            conversions = ConversionEvent.objects.filter(
                timestamp__gte=date,
                timestamp__lt=next_date
            ).count()
            
            daily_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'visitors': visitors,
                'page_views': page_views,
                'conversions': conversions,
            })
        
        return daily_data
    
    @staticmethod
    def get_traffic_sources(days=30):
        """Analyze traffic sources and referrers"""
        start_date = timezone.now() - timedelta(days=days)
        
        # Referrer analysis
        referrers = PageView.objects.filter(
            timestamp__gte=start_date
        ).exclude(referrer='').values('referrer').annotate(
            count=Count('id')
        ).order_by('-count')[:20]
        
        # Categorize traffic sources
        traffic_sources = defaultdict(int)
        search_engines = ['google', 'bing', 'yahoo', 'duckduckgo']
        social_media = ['facebook', 'twitter', 'linkedin', 'instagram', 'tiktok']
        
        for ref in referrers:
            referrer = ref['referrer'].lower()
            count = ref['count']
            
            if any(engine in referrer for engine in search_engines):
                traffic_sources['Search Engines'] += count
            elif any(social in referrer for social in social_media):
                traffic_sources['Social Media'] += count
            else:
                traffic_sources['Other Websites'] += count
        
        # Direct traffic
        direct_traffic = PageView.objects.filter(
            timestamp__gte=start_date,
            referrer=''
        ).count()
        traffic_sources['Direct Traffic'] = direct_traffic
        
        return {
            'referrers': list(referrers),
            'traffic_sources': dict(traffic_sources),
        }
    
    @staticmethod
    def get_page_performance(days=30):
        """Analyze page performance metrics"""
        start_date = timezone.now() - timedelta(days=days)
        
        # Most popular pages
        popular_pages = PageView.objects.filter(
            timestamp__gte=start_date
        ).values('page_url', 'page_title').annotate(
            views=Count('id'),
            unique_visitors=Count('session', distinct=True)
        ).order_by('-views')[:15]
        
        # Entry pages (first page in session)
        entry_pages = PageView.objects.filter(
            timestamp__gte=start_date,
            session__in=VisitorSession.objects.filter(first_visit__gte=start_date)
        ).values('page_title').annotate(
            entries=Count('session', distinct=True)
        ).order_by('-entries')[:10]
        
        # Exit pages (last page in session)
        exit_pages = PageView.objects.filter(
            timestamp__gte=start_date
        ).values('page_title').annotate(
            exits=Count('session', distinct=True)
        ).order_by('-exits')[:10]
        
        return {
            'popular_pages': list(popular_pages),
            'entry_pages': list(entry_pages),
            'exit_pages': list(exit_pages),
        }
    
    @staticmethod
    def get_device_analytics(days=30):
        """Analyze device and browser usage"""
        start_date = timezone.now() - timedelta(days=days)
        
        user_agents = VisitorSession.objects.filter(
            first_visit__gte=start_date
        ).values_list('user_agent', flat=True)
        
        # Browser analysis
        browsers = defaultdict(int)
        devices = defaultdict(int)
        os_systems = defaultdict(int)
        
        for ua in user_agents:
            ua_lower = ua.lower()
            
            # Browser detection
            if 'chrome' in ua_lower and 'edge' not in ua_lower:
                browsers['Chrome'] += 1
            elif 'firefox' in ua_lower:
                browsers['Firefox'] += 1
            elif 'safari' in ua_lower and 'chrome' not in ua_lower:
                browsers['Safari'] += 1
            elif 'edge' in ua_lower:
                browsers['Edge'] += 1
            else:
                browsers['Other'] += 1
            
            # Device detection
            if 'mobile' in ua_lower or 'android' in ua_lower or 'iphone' in ua_lower:
                devices['Mobile'] += 1
            elif 'tablet' in ua_lower or 'ipad' in ua_lower:
                devices['Tablet'] += 1
            else:
                devices['Desktop'] += 1
            
            # OS detection
            if 'windows' in ua_lower:
                os_systems['Windows'] += 1
            elif 'mac' in ua_lower:
                os_systems['macOS'] += 1
            elif 'linux' in ua_lower:
                os_systems['Linux'] += 1
            elif 'android' in ua_lower:
                os_systems['Android'] += 1
            elif 'ios' in ua_lower or 'iphone' in ua_lower or 'ipad' in ua_lower:
                os_systems['iOS'] += 1
            else:
                os_systems['Other'] += 1
        
        return {
            'browsers': dict(browsers),
            'devices': dict(devices),
            'operating_systems': dict(os_systems),
        }
    
    @staticmethod
    def get_real_time_data():
        """Get real-time visitor data"""
        # Visitors in last 30 minutes
        thirty_min_ago = timezone.now() - timedelta(minutes=30)
        active_visitors = VisitorSession.objects.filter(
            last_activity__gte=thirty_min_ago
        ).count()
        
        # Recent page views
        recent_views = PageView.objects.filter(
            timestamp__gte=thirty_min_ago
        ).select_related('session').order_by('-timestamp')[:20]
        
        # Active pages
        active_pages = PageView.objects.filter(
            timestamp__gte=thirty_min_ago
        ).values('page_title').annotate(
            active_users=Count('session', distinct=True)
        ).order_by('-active_users')[:10]
        
        return {
            'active_visitors': active_visitors,
            'recent_views': recent_views,
            'active_pages': list(active_pages),
        }
