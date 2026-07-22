from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('property/<slug:slug>/report/', views.report_listing, name='report_listing'),
]
