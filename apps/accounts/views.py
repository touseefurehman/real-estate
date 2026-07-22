import random

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .forms import IdentityVerificationForm, OTPVerifyForm, PhoneNumberForm, ProfileForm, SignupForm
from .models import PhoneOTP, Profile, User
from .sms import get_sms_backend
from .tokens import email_verification_token


def _send_verification_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_verification_token.make_token(user)
    verify_url = request.build_absolute_uri(
        reverse('accounts:verify_email_confirm', kwargs={'uidb64': uid, 'token': token})
    )
    subject = f"Verify your email for {settings.SITE_NAME}"
    body = render_to_string('accounts/emails/verify_email.txt',
                             {'user': user, 'verify_url': verify_url, 'SITE_NAME': settings.SITE_NAME})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email])


def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _send_verification_email(request, user)
            messages.success(request, "Account created! We've sent a verification link to your email.")
            return redirect('core:home')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


def verify_email_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and email_verification_token.check_token(user, token):
        user.is_email_verified = True
        user.save(update_fields=['is_email_verified'])
        messages.success(request, "Your email has been verified.")
    else:
        messages.error(request, "This verification link is invalid or has expired.")
    return redirect('core:home')


@login_required
def resend_verification_email(request):
    if not request.user.is_email_verified:
        _send_verification_email(request, request.user)
        messages.success(request, "Verification email sent.")
    return redirect('accounts:profile')


@login_required
def request_phone_otp(request):
    if request.method == 'POST':
        form = PhoneNumberForm(request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['phone_number']
            request.user.phone_number = phone_number
            request.user.save(update_fields=['phone_number'])
            code = f"{random.randint(0, 999999):06d}"
            PhoneOTP.objects.create(user=request.user, code=code)
            get_sms_backend().send(phone_number, f"Your {settings.SITE_NAME} verification code is {code}")
            messages.success(request, f"A verification code was sent to {phone_number}.")
            return redirect('accounts:verify_phone_otp')
    else:
        form = PhoneNumberForm(initial={'phone_number': request.user.phone_number})
    return render(request, 'accounts/phone_otp_request.html', {'form': form})


@login_required
def verify_phone_otp(request):
    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            otp = PhoneOTP.objects.filter(user=request.user, code=code, is_used=False).order_by('-created_at').first()
            if otp and not otp.is_expired():
                otp.is_used = True
                otp.save(update_fields=['is_used'])
                request.user.is_phone_verified = True
                request.user.save(update_fields=['is_phone_verified'])
                messages.success(request, "Phone number verified.")
                return redirect('accounts:profile')
            messages.error(request, "That code is invalid or has expired.")
    else:
        form = OTPVerifyForm()
    return render(request, 'accounts/phone_otp_verify.html', {'form': form})


@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})


@login_required
def submit_identity_verification(request):
    if request.method == 'POST':
        form = IdentityVerificationForm(request.POST, request.FILES)
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.save()
            messages.success(request, "Verification document submitted for review.")
            return redirect('accounts:profile')
    else:
        form = IdentityVerificationForm()
    return render(request, 'accounts/identity_verification.html', {'form': form})


def agent_public_profile(request, slug):
    profile = get_object_or_404(Profile, public_slug=slug, user__role=User.Role.AGENT)
    from apps.listings.models import Property
    listings = Property.objects.filter(owner=profile.user, status=Property.Status.PUBLISHED)
    return render(request, 'accounts/agent_public_profile.html', {'profile': profile, 'listings': listings})


def agents_directory(request):
    profiles = Profile.objects.filter(
        user__role=User.Role.AGENT
    ).exclude(public_slug__isnull=True).exclude(public_slug='')
    return render(request, 'accounts/agents_directory.html', {'profiles': profiles})
