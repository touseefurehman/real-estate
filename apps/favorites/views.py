from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.listings.models import Property

from .models import SavedProperty, SavedSearch


@login_required
def list_saved(request):
    saved = SavedProperty.objects.filter(user=request.user).select_related('property')
    saved_searches = SavedSearch.objects.filter(user=request.user)
    return render(request, 'favorites/list.html', {'saved': saved, 'saved_searches': saved_searches})


@login_required
def toggle_favorite(request, slug):
    property_obj = get_object_or_404(Property, slug=slug)
    obj, created = SavedProperty.objects.get_or_create(user=request.user, property=property_obj)
    if not created:
        obj.delete()
        messages.info(request, "Removed from saved properties.")
    else:
        messages.success(request, "Added to saved properties.")
    return redirect(property_obj.get_absolute_url())


@login_required
def save_search(request):
    if request.method == 'POST':
        name = request.POST.get('name') or 'My Search'
        query_string = request.POST.get('query_string', '')
        SavedSearch.objects.create(user=request.user, name=name, query_string=query_string)
        messages.success(request, "Search saved. We'll email you when new matches are published.")
    return redirect(request.POST.get('return_url') or 'favorites:list')


@login_required
def delete_saved_search(request, pk):
    SavedSearch.objects.filter(user=request.user, pk=pk).delete()
    messages.info(request, "Saved search removed.")
    return redirect('favorites:list')
