from django.urls import path

from . import views

app_name = 'pages'

urlpatterns = [
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('faq/', views.faq, name='faq'),
    path('terms/', views.terms, name='terms'),
    path('privacy/', views.privacy, name='privacy'),
    path('listing-policy/', views.listing_policy, name='listing_policy'),
    path('refund-policy/', views.refund_policy, name='refund_policy'),
    path('fraud-safety/', views.fraud_safety, name='fraud_safety'),
]
