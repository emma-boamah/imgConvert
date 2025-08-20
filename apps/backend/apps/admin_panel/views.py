
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import VisitorSession, PageView, ConversionEvent, AdminActivity, AdSenseSettings, SiteSettings, TipOfTheDay
import json
from .forms import BlogArticleForm, AdSenseSettingsForm, SiteSettingsForm
from ..converter.content_models import BlogArticle
from django.contrib import messages
import os
from django.conf import settings
from .analytics_utils import AnalyticsEngine
import csv

# --- Tip of the Day Widget Management ---
@staff_member_required
def tip_of_the_day_list(request):
    tips = TipOfTheDay.objects.all().order_by('-updated_at')
    return render(request, 'admin_panel/tip_of_the_day_list.html', {'tips': tips})

@staff_member_required
def tip_of_the_day_create(request):
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        is_active = request.POST.get('is_active', 'on') == 'on'
        if text:
            tip = TipOfTheDay.objects.create(text=text, is_active=is_active)
            messages.success(request, 'Tip created successfully!')
            return redirect('admin_panel:tip_of_the_day_list')
        else:
            messages.error(request, 'Tip text cannot be empty.')
    return render(request, 'admin_panel/tip_of_the_day_form.html')

@staff_member_required
def tip_of_the_day_edit(request, tip_id):
    tip = get_object_or_404(TipOfTheDay, id=tip_id)
    if request.method == 'POST':
        tip.text = request.POST.get('text', '').strip()
        tip.is_active = request.POST.get('is_active', 'on') == 'on'
        tip.save()
        messages.success(request, 'Tip updated successfully!')
        return redirect('admin_panel:tip_of_the_day_list')
    return render(request, 'admin_panel/tip_of_the_day_form.html', {'tip': tip})

@staff_member_required
def tip_of_the_day_delete(request, tip_id):
    tip = get_object_or_404(TipOfTheDay, id=tip_id)
    if request.method == 'POST':
        tip.delete()
        messages.success(request, 'Tip deleted successfully!')
        return redirect('admin_panel:tip_of_the_day_list')
    return render(request, 'admin_panel/tip_of_the_day_confirm_delete.html', {'tip': tip})

@staff_member_required
def admin_dashboard(request):
    # Get date range (default: last 30 days)
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)
    
    # Basic stats
    total_visitors = VisitorSession.objects.filter(first_visit__gte=start_date).count()
    total_page_views = PageView.objects.filter(timestamp__gte=start_date).count()
    total_conversions = ConversionEvent.objects.filter(timestamp__gte=start_date).count()
    
    # Top countries
    top_countries = VisitorSession.objects.filter(
        first_visit__gte=start_date
    ).values('country').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Popular pages
    popular_pages = PageView.objects.filter(
        timestamp__gte=start_date
    ).values('page_title').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Recent activity
    recent_visitors = VisitorSession.objects.filter(
        last_activity__gte=timezone.now() - timedelta(hours=24)
    ).order_by('-last_activity')[:20]
    
    context = {
        'total_visitors': total_visitors,
        'total_page_views': total_page_views,
        'total_conversions': total_conversions,
        'top_countries': top_countries,
        'popular_pages': popular_pages,
        'recent_visitors': recent_visitors,
        'days': days,
    }
    
    return render(request, 'admin/dashboard.html', context)

@staff_member_required
def analytics_api(request):
    """Enhanced API endpoint for analytics data"""
    days = int(request.GET.get('days', 30))
    data_type = request.GET.get('type', 'daily')
    
    if data_type == 'daily':
        daily_data = AnalyticsEngine.get_time_series_data(days)
        return JsonResponse({'daily_data': daily_data})
    
    elif data_type == 'realtime':
        realtime_data = AnalyticsEngine.get_real_time_data()
        return JsonResponse(realtime_data)
    
    elif data_type == 'geographic':
        geographic_data = AnalyticsEngine.get_geographic_data(days)
        return JsonResponse(geographic_data)
    
    return JsonResponse({'error': 'Invalid data type'})

@staff_member_required
def content_management(request):
    """Enhanced content management interface"""
    # Get all blog articles from database
    articles = BlogArticle.objects.all()
    if request.method == 'POST':
        # Log admin activity
        AdminActivity.objects.create(
            admin_user=request.user,
            action='content_update',
            description=f"Updated content: {request.POST.get('action', 'unknown')}",
            ip_address=request.META.get('REMOTE_ADDR', ''),
        )
    context = {
        'articles': articles,
        'total_articles': articles.count(),
    }
    
    return render(request, 'admin/content_management.html', context)

@staff_member_required
def create_article(request):
    """Create new blog article"""
    if request.method == 'POST':
        form = BlogArticleForm(request.POST)
        if form.is_valid():
            article = BlogArticle.objects.create(
                title=form.cleaned_data['title'],
                slug=form.cleaned_data['slug'],
                summary=form.cleaned_data['summary'],
                content=form.cleaned_data['content'],
                template_name=form.cleaned_data['template_name'],
                meta_description=form.cleaned_data['meta_description'],
                keywords=form.cleaned_data['keywords'],
                created_by=request.user
            )
            
            # Log activity
            AdminActivity.objects.create(
                admin_user=request.user,
                action='article_created',
                description=f"Created article: {article.title}",
                ip_address=request.META.get('REMOTE_ADDR', ''),
            )
            
            messages.success(request, f'Article "{article.title}" created successfully!')
            return redirect('admin_panel:content_management')
    else:
        form = BlogArticleForm()
    
    return render(request, 'admin_panel/create_article.html', {'form': form})

@staff_member_required
def edit_article(request, article_id):
    """Edit existing blog article"""
    article = get_object_or_404(BlogArticle, id=article_id)
    
    if request.method == 'POST':
        form = BlogArticleForm(request.POST)
        if form.is_valid():
            article.title = form.cleaned_data['title']
            article.slug = form.cleaned_data['slug']
            article.summary = form.cleaned_data['summary']
            article.content = form.cleaned_data['content']
            article.template_name = form.cleaned_data['template_name']
            article.meta_description = form.cleaned_data['meta_description']
            article.keywords = form.cleaned_data['keywords']
            article.save()
            
            # Log activity
            AdminActivity.objects.create(
                admin_user=request.user,
                action='article_updated',
                description=f"Updated article: {article.title}",
                ip_address=request.META.get('REMOTE_ADDR', ''),
            )
            
            messages.success(request, f'Article "{article.title}" updated successfully!')
            return redirect('admin_panel:content_management')
    else:
        form = BlogArticleForm(initial={
            'title': article.title,
            'slug': article.slug,
            'summary': article.summary,
            'content': article.content,
            'template_name': article.template_name,
            'meta_description': article.meta_description,
            'keywords': article.keywords,
        })
    
    return render(request, 'adminpanel/edit_article.html', {'form': form, 'article': article})

@staff_member_required
def delete_article(request, article_id):
    """Delete blog article"""
    article = get_object_or_404(BlogArticle, id=article_id)
    
    if request.method == 'POST':
        title = article.title
        article.delete()
        
        # Log activity
        AdminActivity.objects.create(
            admin_user=request.user,
            action='article_deleted',
            description=f"Deleted article: {title}",
            ip_address=request.META.get('REMOTE_ADDR', ''),
        )
        
        messages.success(request, f'Article "{title}" deleted successfully!')
        return redirect('admin_panel:content_management')
    
    return render(request, 'admin_panel/delete_article.html', {'article': article})

@staff_member_required
def adsense_settings(request):
    """Manage AdSense configuration"""
    config = AdSenseSettings.get_config()
    
    if request.method == 'POST':
        form = AdSenseSettingsForm(request.POST)
        if form.is_valid():
            config.publisher_id = form.cleaned_data['publisher_id']
            config.ad_unit_id = form.cleaned_data['ad_unit_id']
            config.auto_ads_enabled = form.cleaned_data['auto_ads_enabled']
            config.ads_txt_content = form.cleaned_data['ads_txt_content']
            config.updated_by = request.user
            config.save()
            
            # Generate ads.txt file
            if config.ads_txt_content:
                ads_txt_path = os.path.join(settings.STATIC_ROOT or 'static', 'ads.txt')
                os.makedirs(os.path.dirname(ads_txt_path), exist_ok=True)
                with open(ads_txt_path, 'w') as f:
                    f.write(config.ads_txt_content)
            
            # Log activity
            AdminActivity.objects.create(
                admin_user=request.user,
                action='adsense_updated',
                description="Updated AdSense configuration",
                ip_address=request.META.get('REMOTE_ADDR', ''),
            )
            
            messages.success(request, 'AdSense settings updated successfully!')
    else:
        form = AdSenseSettingsForm(initial={
            'publisher_id': config.publisher_id,
            'ad_unit_id': config.ad_unit_id,
            'auto_ads_enabled': config.auto_ads_enabled,
            'ads_txt_content': config.ads_txt_content,
        })
    
    return render(request, 'admin_panel/adsense_settings.html', {'form': form, 'config': config})

@staff_member_required
def site_settings(request):
    """Manage site-wide settings"""
    if request.method == 'POST':
        form = SiteSettingsForm(request.POST)
        if form.is_valid():
            for key, value in form.cleaned_data.items():
                SiteSettings.set_setting(key, value, request.user)
            
            # Log activity
            AdminActivity.objects.create(
                admin_user=request.user,
                action='site_settings_updated',
                description="Updated site settings",
                ip_address=request.META.get('REMOTE_ADDR', ''),
            )
            
            messages.success(request, 'Site settings updated successfully!')
    else:
        form = SiteSettingsForm(initial={
            'site_title': SiteSettings.get_setting('site_title', 'Image Converter'),
            'site_description': SiteSettings.get_setting('site_description', 'Convert images to any format'),
            'contact_email': SiteSettings.get_setting('contact_email', ''),
            'google_analytics_id': SiteSettings.get_setting('google_analytics_id', ''),
        })
    
    return render(request, 'admin_panel/site_settings.html', {'form': form})

@staff_member_required
def traffic_analytics(request):
    """Enhanced traffic analytics dashboard"""
    days = int(request.GET.get('days', 30))
    
    # Get comprehensive analytics data
    metrics = AnalyticsEngine.get_visitor_metrics(days)
    geographic_data = AnalyticsEngine.get_geographic_data(days)
    traffic_sources = AnalyticsEngine.get_traffic_sources(days)
    page_performance = AnalyticsEngine.get_page_performance(days)
    device_analytics = AnalyticsEngine.get_device_analytics(days)
    
    context = {
        'days': days,
        'metrics': metrics,
        'countries': geographic_data['countries'],
        'cities': geographic_data['cities'],
        'traffic_sources': traffic_sources,
        'page_performance': page_performance,
        'device_analytics': device_analytics,
    }
    
    return render(request, 'admin_panel/traffic_analytics.html', context)

@staff_member_required
def real_time_dashboard(request):
    """Real-time analytics dashboard"""
    realtime_data = AnalyticsEngine.get_real_time_data()
    
    context = {
        'active_visitors': realtime_data['active_visitors'],
        'recent_views': realtime_data['recent_views'],
        'active_pages': realtime_data['active_pages'],
    }
    
    return render(request, 'admin_panel/realtime_dashboard.html', context)

@staff_member_required
def export_analytics(request):
    """Export analytics data to CSV"""
    days = int(request.GET.get('days', 30))
    export_type = request.GET.get('type', 'visitors')
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="analytics_{export_type}_{days}days.csv"'
    
    writer = csv.writer(response)
    
    if export_type == 'visitors':
        # Export visitor data
        start_date = timezone.now() - timedelta(days=days)
        visitors = VisitorSession.objects.filter(first_visit__gte=start_date)
        
        writer.writerow(['Date', 'Country', 'City', 'Page Views', 'First Visit', 'Last Activity'])
        for visitor in visitors:
            writer.writerow([
                visitor.first_visit.strftime('%Y-%m-%d %H:%M'),
                visitor.country or 'Unknown',
                visitor.city or 'Unknown',
                visitor.page_views,
                visitor.first_visit.strftime('%Y-%m-%d %H:%M'),
                visitor.last_activity.strftime('%Y-%m-%d %H:%M'),
            ])
    
    elif export_type == 'pages':
        # Export page performance data
        page_data = AnalyticsEngine.get_page_performance(days)
        
        writer.writerow(['Page Title', 'Page URL', 'Views', 'Unique Visitors'])
        for page in page_data['popular_pages']:
            writer.writerow([
                page['page_title'],
                page['page_url'],
                page['views'],
                page['unique_visitors'],
            ])
    
    return response
