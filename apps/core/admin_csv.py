import csv
import json
from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

from django.db import models, transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path, reverse
from django.utils.dateparse import parse_date, parse_datetime, parse_time


def _clean(value):
    if value is None:
        return ''
    return str(value).strip()


def _parse_bool(value):
    return _clean(value).lower() in {'1', 'true', 'yes', 'y', 'on'}


def _serialize_value(field, value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    return str(value)


def _parse_scalar(field, raw):
    raw = _clean(raw)
    if raw == '':
        if field.null:
            return None
        if isinstance(field, (models.CharField, models.TextField, models.SlugField, models.EmailField, models.URLField)):
            return ''
        return None

    if isinstance(field, models.BooleanField):
        return _parse_bool(raw)
    if isinstance(field, models.IntegerField):
        return int(raw)
    if isinstance(field, models.FloatField):
        return float(raw)
    if isinstance(field, models.DecimalField):
        return Decimal(raw)
    if isinstance(field, models.DateTimeField):
        return parse_datetime(raw) or datetime.fromisoformat(raw.replace('Z', '+00:00'))
    if isinstance(field, models.DateField):
        return parse_date(raw)
    if isinstance(field, models.TimeField):
        return parse_time(raw)
    if isinstance(field, models.JSONField):
        return json.loads(raw)
    if isinstance(field, models.UUIDField):
        return UUID(raw)
    return raw


def _field_headers(model):
    headers = []
    for field in model._meta.get_fields():
        if field.many_to_many or field.one_to_many or not getattr(field, 'concrete', False):
            continue
        headers.append(field.attname)
    for field in model._meta.get_fields():
        if field.many_to_many and not field.auto_created:
            headers.append(field.name)
    return headers


def _instance_to_row(instance):
    row = {}
    model = instance.__class__
    for field in model._meta.get_fields():
        if field.many_to_many or field.one_to_many or not getattr(field, 'concrete', False):
            continue
        row[field.attname] = _serialize_value(field, getattr(instance, field.attname))
    for field in model._meta.get_fields():
        if field.many_to_many and not field.auto_created:
            value = getattr(instance, field.name).values_list('pk', flat=True)
            row[field.name] = ', '.join(str(item) for item in value)
    return row


def _candidate_filters(model, row):
    filters = {}
    pk_field = model._meta.pk
    pk_value = _clean(row.get(pk_field.attname) or row.get(pk_field.name))
    if pk_value:
        filters[pk_field.attname] = pk_value
        return filters

    for field in model._meta.fields:
        if field.unique:
            value = _clean(row.get(field.attname) or row.get(field.name))
            if value:
                filters[field.attname] = value
                return filters

    for constraint in model._meta.constraints:
        if getattr(constraint, 'unique', False) and constraint.fields:
            values = {}
            for field_name in constraint.fields:
                value = _clean(row.get(field_name) or row.get(f'{field_name}_id'))
                if not value:
                    break
                values[field_name] = value
            if len(values) == len(constraint.fields):
                return values

    return {}


def export_queryset_to_csv(queryset, writer):
    model = queryset.model
    headers = _field_headers(model)
    writer.writerow(headers)
    for instance in queryset:
        row = _instance_to_row(instance)
        writer.writerow([row.get(field_name, '') for field_name in headers])


def import_csv_rows(model, rows):
    created = 0
    updated = 0

    for row in rows:
        if not any(_clean(value) for value in row.values()):
            continue

        lookup = _candidate_filters(model, row)
        instance = model._default_manager.filter(**lookup).first() if lookup else None
        is_new = instance is None
        instance = instance or model()

        m2m_data = {}
        deferred_updates = {}

        pk_field = model._meta.pk
        pk_value = _clean(row.get(pk_field.attname) or row.get(pk_field.name))
        if pk_value and is_new:
            setattr(instance, pk_field.attname, _parse_scalar(pk_field, pk_value))

        for field in model._meta.get_fields():
            if field.one_to_many or not getattr(field, 'concrete', False):
                continue
            if field.primary_key:
                continue
            raw_value = row.get(field.attname) if field.attname in row else row.get(field.name)
            if field.many_to_one:
                parsed_value = _parse_scalar(field.target_field, raw_value)
                setattr(instance, field.attname, parsed_value)
                continue
            if isinstance(field, (models.AutoField, models.BigAutoField)):
                continue
            parsed_value = _parse_scalar(field, raw_value)
            if getattr(field, 'auto_now', False) or getattr(field, 'auto_now_add', False):
                deferred_updates[field.attname] = parsed_value
            else:
                setattr(instance, field.attname, parsed_value)

        instance.save()

        if deferred_updates:
            model._default_manager.filter(pk=instance.pk).update(**deferred_updates)
            for field_name, value in deferred_updates.items():
                setattr(instance, field_name, value)

        for field in model._meta.get_fields():
            if field.many_to_many and not field.auto_created:
                raw_value = row.get(field.name, '')
                ids = [item.strip() for item in _clean(raw_value).split(',') if item.strip()]
                if ids:
                    getattr(instance, field.name).set(ids)
                else:
                    getattr(instance, field.name).clear()

        if is_new:
            created += 1
        else:
            updated += 1

    return created, updated


class CsvImportExportMixin:
    csv_import_template = 'admin/csv_import.html'
    change_list_template = 'admin/csv_change_list.html'

    def get_csv_filename(self):
        return f"{self.model._meta.app_label}_{self.model._meta.model_name}.csv"

    def get_urls(self):
        urls = super().get_urls()
        info = self.model._meta.app_label, self.model._meta.model_name
        custom_urls = [
            path('import-csv/', self.admin_site.admin_view(self.csv_import_view), name=f'{info[0]}_{info[1]}_csv_import'),
            path('export-csv/', self.admin_site.admin_view(self.csv_export_view), name=f'{info[0]}_{info[1]}_csv_export'),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        info = self.model._meta.app_label, self.model._meta.model_name
        extra_context['csv_import_url'] = reverse(f'admin:{info[0]}_{info[1]}_csv_import')
        extra_context['csv_export_url'] = reverse(f'admin:{info[0]}_{info[1]}_csv_export')
        return super().changelist_view(request, extra_context=extra_context)

    def csv_export_view(self, request):
        try:
            queryset = self.get_changelist_instance(request).queryset
        except Exception:  # noqa: BLE001
            queryset = self.get_queryset(request)
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{self.get_csv_filename()}"'
        writer = csv.writer(response)
        export_queryset_to_csv(queryset, writer)
        return response

    def csv_import_view(self, request):
        context = {
            **self.admin_site.each_context(request),
            'opts': self.model._meta,
            'title': f'Import {self.model._meta.verbose_name_plural}',
            'csv_import_url': reverse(f'admin:{self.model._meta.app_label}_{self.model._meta.model_name}_csv_import'),
            'csv_export_url': reverse(f'admin:{self.model._meta.app_label}_{self.model._meta.model_name}_csv_export'),
            'changelist_url': reverse(f'admin:{self.model._meta.app_label}_{self.model._meta.model_name}_changelist'),
            'csv_headers': _field_headers(self.model),
        }

        if request.method == 'POST':
            upload = request.FILES.get('csv_file')
            if not upload:
                context['error'] = 'Please choose a CSV file to upload.'
                return render(request, self.csv_import_template, context)

            try:
                decoded = upload.read().decode('utf-8-sig').splitlines()
                reader = csv.DictReader(decoded)
                if not reader.fieldnames:
                    raise ValueError('CSV file is empty or missing a header row.')
                with transaction.atomic():
                    created, updated = import_csv_rows(self.model, reader)
                self.message_user(
                    request,
                    f'Imported {created} new row(s) and updated {updated} existing row(s).'
                )
                return redirect('admin:%s_%s_changelist' % (self.model._meta.app_label, self.model._meta.model_name))
            except Exception as exc:  # noqa: BLE001
                context['error'] = str(exc)

        return render(request, self.csv_import_template, context)
