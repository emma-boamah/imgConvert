from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='dashboard'),
    path('analytics-api/', views.analytics_api, name='analytics_api'),
    path('content/', views.content_management, name='content_management'),
    path('traffic/', views.traffic_analytics, name='traffic_analytics'),
    path('content/create/', views.create_article, name='create_article'),
    path('content/edit/<int:article_id>/', views.edit_article, name='edit_article'),
    path('content/delete/<int:article_id>/', views.delete_article, name='delete_article'),
    path('adsense/', views.adsense_settings, name='adsense_settings'),
    path('settings/', views.site_settings, name='site_settings'),
    path('realtime/', views.real_time_dashboard, name='realtime_dashboard'),
    path('export/', views.export_analytics, name='export_analytics'),

    # Tip of the Day widget management
    path('tips/', views.tip_of_the_day_list, name='tip_of_the_day_list'),
    path('tips/create/', views.tip_of_the_day_create, name='tip_of_the_day_create'),
    path('tips/edit/<int:tip_id>/', views.tip_of_the_day_edit, name='tip_of_the_day_edit'),
    path('tips/delete/<int:tip_id>/', views.tip_of_the_day_delete, name='tip_of_the_day_delete'),
]
