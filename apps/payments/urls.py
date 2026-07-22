from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('pricing/', views.pricing, name='pricing'),
    path('checkout/listing/<int:property_id>/', views.checkout_listing, name='checkout_listing'),
    path('checkout/subscription/<int:plan_id>/', views.checkout_subscription, name='checkout_subscription'),
    path('orders/', views.my_orders, name='my_orders'),
]
