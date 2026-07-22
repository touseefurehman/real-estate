from django.db.models import Count, Q
from django.shortcuts import render

from apps.listings.models import Property, PropertyType
from apps.locations.models import City


def home(request):
    published = Property.objects.filter(status=Property.Status.PUBLISHED)

    context = {
        'featured_properties': published.filter(is_featured=True)[:8],
        'featured_count': published.filter(is_featured=True).count(),
        'for_sale': published.filter(listing_type=Property.ListingType.SALE,
                                     property_type__group=PropertyType.Group.RESIDENTIAL)[:8],
        'for_rent': published.filter(listing_type=Property.ListingType.RENT,
                                      property_type__group=PropertyType.Group.RESIDENTIAL)[:8],
        'land': published.filter(property_type__group=PropertyType.Group.LAND)[:8],
        'commercial': published.filter(property_type__group=PropertyType.Group.COMMERCIAL)[:8],
        'recently_added': published.order_by('-published_at')[:8],
        'popular_cities': City.objects.annotate(
            property_count=Count('properties', filter=Q(properties__status=Property.Status.PUBLISHED))
        ).filter(property_count__gt=0).order_by('-property_count')[:8],
        'popular_city_count': City.objects.annotate(
            property_count=Count('properties', filter=Q(properties__status=Property.Status.PUBLISHED))
        ).filter(property_count__gt=0).count(),
        'property_types': PropertyType.objects.all(),
    }
    return render(request, 'core/home.html', context)
