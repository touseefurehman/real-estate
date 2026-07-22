from django.urls import path

from . import views

app_name = 'favorites'

urlpatterns = [
    path('', views.list_saved, name='list'),
    path('toggle/<slug:slug>/', views.toggle_favorite, name='toggle'),
    path('save-search/', views.save_search, name='save_search'),
    path('saved-search/<int:pk>/delete/', views.delete_saved_search, name='delete_saved_search'),
]
