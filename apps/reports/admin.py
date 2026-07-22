from django.contrib import admin
from django.utils import timezone

from apps.core.admin_csv import CsvImportExportMixin

from .models import ReportedListing


@admin.register(ReportedListing)
class ReportedListingAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['property', 'reason', 'status', 'reported_by', 'created_at']
    list_filter = ['reason', 'status']
    search_fields = ['property__title']
    actions = ['mark_resolved', 'mark_dismissed']

    @admin.action(description='Mark selected reports resolved')
    def mark_resolved(self, request, queryset):
        queryset.update(status=ReportedListing.Status.RESOLVED, resolved_at=timezone.now())

    @admin.action(description='Dismiss selected reports')
    def mark_dismissed(self, request, queryset):
        queryset.update(status=ReportedListing.Status.DISMISSED, resolved_at=timezone.now())
