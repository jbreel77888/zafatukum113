# dashboard/urls.py - محدث مع مسارات الإصدارات
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='dashboard_home'),
    path('add-release/', views.add_release_view, name='add_release'),
    path('release/<int:release_id>/', views.release_detail_view, name='release_detail'),
    path('api/secondary-artists/', views.get_artist_secondary_artists, name='api_secondary_artists'),
]