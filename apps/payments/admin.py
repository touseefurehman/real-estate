from django.contrib import admin

from apps.core.admin_csv import CsvImportExportMixin

from .models import DiscountCode, ListingPackage, Order, Subscription, SubscriptionPlan


@admin.register(ListingPackage)
class ListingPackageAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'tier', 'price', 'duration_days', 'is_featured_placement', 'is_active']
    list_filter = ['tier', 'is_active']


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'monthly_price', 'max_active_listings', 'is_active']


@admin.register(Subscription)
class SubscriptionAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['user', 'plan', 'is_active', 'started_at', 'current_period_end']
    list_filter = ['is_active', 'plan']


@admin.register(DiscountCode)
class DiscountCodeAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['code', 'percent_off', 'amount_off', 'valid_from', 'valid_until', 'times_used', 'is_active']
    list_filter = ['is_active']


@admin.register(Order)
class OrderAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['id', 'user', 'kind', 'amount', 'status', 'created_at', 'paid_at']
    list_filter = ['kind', 'status']
    search_fields = ['user__username', 'gateway_reference']
