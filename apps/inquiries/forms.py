from django import forms

from .models import Inquiry


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ['name', 'email', 'phone', 'inquiry_type', 'message', 'preferred_visit_date']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
            'inquiry_type': forms.HiddenInput(),
            'preferred_visit_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
