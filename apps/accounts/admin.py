from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone

from apps.core.admin_csv import CsvImportExportMixin

from .models import IdentityVerificationRequest, PhoneOTP, Profile, User


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


@admin.register(User)
class CustomUserAdmin(CsvImportExportMixin, UserAdmin):
    inlines = [ProfileInline]
    list_display = ['username', 'email', 'role', 'is_email_verified', 'is_phone_verified',
                     'is_identity_verified', 'is_staff', 'created_at']
    list_filter = ['role', 'is_email_verified', 'is_phone_verified', 'is_identity_verified', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Marketplace', {'fields': ('role', 'phone_number', 'is_email_verified', 'is_phone_verified',
                                     'is_identity_verified')}),
    )


@admin.register(IdentityVerificationRequest)
class IdentityVerificationRequestAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['user', 'status', 'submitted_at', 'reviewed_at', 'reviewed_by']
    list_filter = ['status']
    actions = ['approve_requests', 'reject_requests']

    @admin.action(description='Approve selected verification requests')
    def approve_requests(self, request, queryset):
        for req in queryset:
            req.status = IdentityVerificationRequest.Status.APPROVED
            req.reviewed_at = timezone.now()
            req.reviewed_by = request.user
            req.save()
            req.user.is_identity_verified = True
            req.user.save(update_fields=['is_identity_verified'])
        self.message_user(request, f"{queryset.count()} request(s) approved.")

    @admin.action(description='Reject selected verification requests')
    def reject_requests(self, request, queryset):
        queryset.update(status=IdentityVerificationRequest.Status.REJECTED,
                         reviewed_at=timezone.now(), reviewed_by=request.user)
        self.message_user(request, f"{queryset.count()} request(s) rejected.")


@admin.register(PhoneOTP)
class PhoneOTPAdmin(CsvImportExportMixin, admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at', 'is_used']
    list_filter = ['is_used']
