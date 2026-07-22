from django.contrib import admin

from apps.core.admin_csv import CsvImportExportMixin

from .models import ContactMessage, FAQItem


@admin.register(FAQItem)
class FAQItemAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['question', 'order']
    list_editable = ['order']


@admin.register(ContactMessage)
class ContactMessageAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'created_at', 'is_resolved']
    list_filter = ['is_resolved']
    search_fields = ['name', 'email', 'message']
