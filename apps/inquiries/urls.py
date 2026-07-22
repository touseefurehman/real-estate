from django.urls import path

from . import views

app_name = 'inquiries'

urlpatterns = [
    path('property/<slug:slug>/inquire/', views.create_inquiry, name='create'),
    path('inbox/', views.owner_inbox, name='owner_inbox'),
]
