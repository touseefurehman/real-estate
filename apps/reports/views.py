from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect

from apps.listings.models import Property

from .forms import ReportListingForm


def report_listing(request, slug):
    property_obj = get_object_or_404(Property, slug=slug)
    if request.method == 'POST':
        form = ReportListingForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.property = property_obj
            if request.user.is_authenticated:
                report.reported_by = request.user
            report.save()
            messages.success(request, "Thanks for the report. Our team will review this listing.")
        else:
            messages.error(request, "Please select a reason for the report.")
    return redirect(property_obj.get_absolute_url())
