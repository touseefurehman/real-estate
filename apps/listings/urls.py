from django.urls import path

from . import views

app_name = 'listings'

urlpatterns = [
    path('search/', views.search, name='search'),
    path('buy/', views.buy, name='buy'),
    path('rent/', views.rent, name='rent'),
    path('land/', views.land, name='land'),
    path('commercial/', views.commercial, name='commercial'),
    path('new-developments/', views.new_developments, name='new_developments'),

    path('list-property/', views.PropertySubmissionWizard.as_view(views.PROPERTY_SUBMISSION_FORMS),
         name='submit_start'),

    path('my-listings/', views.my_listings, name='my_listings'),
    path('my-listings/<slug:slug>/performance/', views.listing_performance, name='listing_performance'),

    path('property/<slug:slug>/', views.PropertyDetailView.as_view(), name='detail'),
]
