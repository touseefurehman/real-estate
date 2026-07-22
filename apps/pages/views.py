from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import ContactForm
from .models import FAQItem


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            send_mail(
                f"Contact form: {form.cleaned_data.get('subject') or 'New message'}",
                form.cleaned_data['message'],
                settings.DEFAULT_FROM_EMAIL,
                [settings.DEFAULT_FROM_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Thanks for reaching out! We'll get back to you soon.")
            return redirect('pages:contact')
    else:
        form = ContactForm()
    return render(request, 'pages/contact.html', {'form': form})


def faq(request):
    items = FAQItem.objects.all()
    return render(request, 'pages/faq.html', {'items': items})


def terms(request):
    return render(request, 'pages/terms.html')


def privacy(request):
    return render(request, 'pages/privacy.html')


def listing_policy(request):
    return render(request, 'pages/listing_policy.html')


def refund_policy(request):
    return render(request, 'pages/refund_policy.html')


def fraud_safety(request):
    return render(request, 'pages/fraud_safety.html')
