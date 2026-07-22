from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils import timezone


class User(AbstractUser):
    class Role(models.TextChoices):
        SEEKER = 'seeker', 'Property Seeker'
        OWNER = 'owner', 'Property Owner'
        AGENT = 'agent', 'Agent / Developer'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.SEEKER)
    phone_number = models.CharField(max_length=32, blank=True)

    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    is_identity_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_verified_owner(self):
        return self.is_identity_verified

    @property
    def is_professional(self):
        return self.role == self.Role.AGENT

    def __str__(self):
        return self.get_full_name() or self.username


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)

    # Professional (agent/developer) fields
    company_name = models.CharField(max_length=255, blank=True)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    public_slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)
    website = models.URLField(blank=True)
    whatsapp_number = models.CharField(max_length=32, blank=True, help_text='Include country code, e.g. 15551234567')

    def get_absolute_url(self):
        if self.public_slug:
            return reverse('accounts:agent_public_profile', kwargs={'slug': self.public_slug})
        return reverse('core:home')

    def __str__(self):
        return f"Profile<{self.user.username}>"


class PhoneOTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='phone_otps')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        return (timezone.now() - self.created_at).total_seconds() > 600

    def __str__(self):
        return f"OTP({self.user.username})"


class IdentityVerificationRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_requests')
    id_document = models.FileField(upload_to='verification_docs/')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True, help_text='Reviewer notes, e.g. reason for rejection.')
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, blank=True, null=True, related_name='reviewed_verifications'
    )

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"Verification<{self.user.username}, {self.status}>"
