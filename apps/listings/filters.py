import django_filters
from django import forms

from apps.locations.models import City, Country, Neighborhood, State

from .models import Amenity, Property, PropertyType


class PropertyFilter(django_filters.FilterSet):
    country = django_filters.ModelChoiceFilter(queryset=Country.objects.all())
    state = django_filters.ModelChoiceFilter(queryset=State.objects.all())
    city = django_filters.ModelChoiceFilter(queryset=City.objects.all())
    neighborhood = django_filters.ModelChoiceFilter(queryset=Neighborhood.objects.all())

    listing_type = django_filters.ChoiceFilter(choices=Property.ListingType.choices)
    property_type = django_filters.ModelChoiceFilter(queryset=PropertyType.objects.all())

    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')

    bedrooms = django_filters.NumberFilter(field_name='bedrooms', lookup_expr='gte')
    bathrooms = django_filters.NumberFilter(field_name='bathrooms', lookup_expr='gte')

    min_size = django_filters.NumberFilter(field_name='property_size', lookup_expr='gte')
    max_size = django_filters.NumberFilter(field_name='property_size', lookup_expr='lte')
    min_land_size = django_filters.NumberFilter(field_name='land_size', lookup_expr='gte')
    max_land_size = django_filters.NumberFilter(field_name='land_size', lookup_expr='lte')

    furnished = django_filters.ChoiceFilter(choices=Property.Furnished.choices)
    verified_only = django_filters.BooleanFilter(field_name='is_verified_property', widget=forms.CheckboxInput)

    amenities = django_filters.ModelMultipleChoiceFilter(queryset=Amenity.objects.all())

    class Meta:
        model = Property
        fields = ['country', 'state', 'city', 'neighborhood', 'listing_type', 'property_type',
                  'furnished', 'verified_only', 'amenities']
