from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from apps.listings.models import Property

from .forms import InquiryForm
from .models import Inquiry


def create_inquiry(request, slug):
    property_obj = get_object_or_404(Property, slug=slug, status=Property.Status.PUBLISHED)
    if request.method == 'POST':
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.property = property_obj
            if request.user.is_authenticated:
                inquiry.requester = request.user
            inquiry.save()
            if property_obj.owner.email:
                send_mail(
                    f"New inquiry on '{property_obj.title}'",
                    f"{inquiry.name} ({inquiry.email}) sent a {inquiry.get_inquiry_type_display()} inquiry:\n\n"
                    f"{inquiry.message}",
                    settings.DEFAULT_FROM_EMAIL,
                    [property_obj.owner.email],
                    fail_silently=True,
                )
            messages.success(request, "Your message has been sent to the owner/agent.")
        else:
            messages.error(request, "Please correct the errors in your message.")
    return redirect(property_obj.get_absolute_url())


@login_required
def owner_inbox(request):
    inquiries = Inquiry.objects.filter(property__owner=request.user).select_related('property').order_by('-created_at')
    return render(request, 'inquiries/owner_inbox.html', {'inquiries': inquiries})
