import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from apps.core.admin_csv import CsvImportExportMixin

from .csv_utils import write_properties_csv
from .models import Amenity, Property, PropertyImage, PropertyType, PropertyVideo


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


class PropertyVideoInline(admin.TabularInline):
    model = PropertyVideo
    extra = 0


@admin.register(Property)
class PropertyAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['title', 'owner', 'listing_type', 'property_type', 'status', 'price',
                     'is_featured', 'is_verified_property', 'views_count', 'created_at']
    list_filter = ['status', 'listing_type', 'property_type__group', 'is_featured', 'is_verified_property']
    search_fields = ['title', 'description', 'owner__username', 'owner__email']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [PropertyImageInline, PropertyVideoInline]
    actions = [
        'approve_listings',
        'reject_listings',
        'mark_verified_property',
        'feature_listings',
        'unfeature_listings',
        'export_selected_as_csv',
    ]
    autocomplete_fields = ['owner', 'country', 'state', 'city', 'neighborhood']

    @admin.action(description='Approve & publish selected listings')
    def approve_listings(self, request, queryset):
        queryset.update(status=Property.Status.PUBLISHED, published_at=timezone.now())
        self.message_user(request, f"{queryset.count()} listing(s) published.")

    @admin.action(description='Reject selected listings')
    def reject_listings(self, request, queryset):
        queryset.update(status=Property.Status.REJECTED)
        self.message_user(request, f"{queryset.count()} listing(s) rejected.")

    @admin.action(description='Mark as Verified Property')
    def mark_verified_property(self, request, queryset):
        queryset.update(is_verified_property=True)

    @admin.action(description='Feature selected listings')
    def feature_listings(self, request, queryset):
        queryset.update(is_featured=True)

    @admin.action(description='Remove featured status')
    def unfeature_listings(self, request, queryset):
        queryset.update(is_featured=False, featured_until=None)

    @admin.action(description='Export selected listings as CSV')
    def export_selected_as_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=properties.csv'
        writer = csv.writer(response)
        write_properties_csv(
            queryset.select_related('owner', 'property_type', 'country', 'state', 'city', 'neighborhood')
            .prefetch_related('amenities'),
            writer,
        )
        return response


@admin.register(PropertyType)
class PropertyTypeAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'group', 'slug']
    list_filter = ['group']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Amenity)
class AmenityAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'icon']
