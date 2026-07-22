from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import IdentityVerificationRequest, Profile, User


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=[(User.Role.SEEKER, 'Property Seeker'), (User.Role.OWNER, 'Property Owner'),
                 (User.Role.AGENT, 'Agent / Developer')],
        widget=forms.RadioSelect,
        initial=User.Role.SEEKER,
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone_number', 'role', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'company_name', 'company_logo', 'public_slug', 'website', 'whatsapp_number']
        widgets = {'bio': forms.Textarea(attrs={'rows': 4})}


class PhoneNumberForm(forms.Form):
    phone_number = forms.CharField(max_length=32, help_text='Include country code, e.g. +15551234567')


class OTPVerifyForm(forms.Form):
    code = forms.CharField(max_length=6, label='Verification code')


class IdentityVerificationForm(forms.ModelForm):
    class Meta:
        model = IdentityVerificationRequest
        fields = ['id_document']
