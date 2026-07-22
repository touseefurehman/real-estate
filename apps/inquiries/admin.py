from django.contrib import admin

from apps.core.admin_csv import CsvImportExportMixin

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['property', 'name', 'email', 'inquiry_type', 'created_at']
    list_filter = ['inquiry_type', 'created_at']
    search_fields = ['name', 'email', 'property__title']
