from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='accounts/password_reset.html',
        email_template_name='accounts/emails/password_reset_email.txt',
        success_url='/accounts/password-reset/done/',
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/password_reset_done.html'), name='password_reset_done'),
    path('password-reset/confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
        success_url='/accounts/password-reset/complete/',
    ), name='password_reset_confirm'),
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/password_reset_complete.html'), name='password_reset_complete'),

    path('verify-email/<uidb64>/<token>/', views.verify_email_confirm, name='verify_email_confirm'),
    path('verify-email/resend/', views.resend_verification_email, name='resend_verification_email'),

    path('verify-phone/', views.request_phone_otp, name='request_phone_otp'),
    path('verify-phone/confirm/', views.verify_phone_otp, name='verify_phone_otp'),

    path('profile/', views.profile_edit, name='profile'),
    path('verify-identity/', views.submit_identity_verification, name='submit_identity_verification'),

    path('agents/', views.agents_directory, name='agents_directory'),
    path('agents/<slug:slug>/', views.agent_public_profile, name='agent_public_profile'),
]
