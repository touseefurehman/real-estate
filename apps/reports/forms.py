from django import forms

from .models import ReportedListing


class ReportListingForm(forms.ModelForm):
    class Meta:
        model = ReportedListing
        fields = ['reason', 'details']
        widgets = {'details': forms.Textarea(attrs={'rows': 3})}
