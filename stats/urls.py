from django.urls import path

from . import views

app_name = 'stats'

urlpatterns = [
    path('', views.player_search, name='player_search'),
    path('player/<slug:nickname>/', views.player_profile, name='player_profile'),
    path('player/<slug:nickname>/json/', views.player_json, name='player_json'),
    path('player/<slug:nickname>/matches/json/', views.player_match_history_json, name='player_match_history_json'),
    path('player/<slug:nickname>/legacy/stats/json/', views.legacy_stats_json, name='legacy_stats_json'),
    path('match/<slug:match_id>/', views.match_details, name='match_details'),
    path('match/<slug:match_id>/json/', views.match_details, name='match_details_json'),
]
