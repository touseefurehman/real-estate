from django.contrib import admin

from apps.core.admin_csv import CsvImportExportMixin

from .models import City, Country, Neighborhood, State


class StateInline(admin.TabularInline):
    model = State
    extra = 1
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Country)
class CountryAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [StateInline]


class CityInline(admin.TabularInline):
    model = City
    extra = 1
    prepopulated_fields = {'slug': ('name',)}


@admin.register(State)
class StateAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'country']
    list_filter = ['country']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [CityInline]


class NeighborhoodInline(admin.TabularInline):
    model = Neighborhood
    extra = 1
    prepopulated_fields = {'slug': ('name',)}


@admin.register(City)
class CityAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'state']
    list_filter = ['state__country', 'state']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [NeighborhoodInline]


@admin.register(Neighborhood)
class NeighborhoodAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['name', 'city']
    list_filter = ['city__state__country', 'city']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
