from django.contrib import admin

from apps.core.admin_csv import CsvImportExportMixin

from .models import SavedProperty, SavedSearch


@admin.register(SavedProperty)
class SavedPropertyAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['user', 'property', 'created_at']


@admin.register(SavedSearch)
class SavedSearchAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['user', 'name', 'created_at', 'last_notified_at']
