from django import forms

from apps.locations.models import City, Country, Neighborhood, State

from .models import Amenity, Property, PropertyType


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return single_clean(data, initial)


class CategoryForm(forms.Form):
    listing_type = forms.ChoiceField(choices=Property.ListingType.choices, widget=forms.RadioSelect)
    property_type = forms.ModelChoiceField(queryset=PropertyType.objects.all())


class InfoForm(forms.Form):
    title = forms.CharField(max_length=255)
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 5}))
    price = forms.DecimalField(max_digits=14, decimal_places=2, min_value=0)
    bedrooms = forms.IntegerField(required=False, min_value=0)
    bathrooms = forms.IntegerField(required=False, min_value=0)
    property_size = forms.DecimalField(required=False, min_value=0, label='Property size (sq. m)')
    land_size = forms.DecimalField(required=False, min_value=0, label='Land size (sq. m)')
    furnished = forms.ChoiceField(choices=Property.Furnished.choices)
    amenities = forms.ModelMultipleChoiceField(queryset=Amenity.objects.all(), required=False,
                                                widget=forms.CheckboxSelectMultiple)


class MediaForm(forms.Form):
    photos = MultipleFileField(required=False)
    video_url = forms.URLField(required=False, label='Video link (YouTube, etc.)')


class LocationForm(forms.Form):
    country = forms.ModelChoiceField(queryset=Country.objects.all())
    state = forms.ModelChoiceField(queryset=State.objects.all())
    city = forms.ModelChoiceField(queryset=City.objects.all())
    neighborhood = forms.ModelChoiceField(queryset=Neighborhood.objects.all(), required=False)
    address = forms.CharField(max_length=255, required=False)
    latitude = forms.FloatField(required=False)
    longitude = forms.FloatField(required=False)


class PackageForm(forms.Form):
    package = forms.ModelChoiceField(queryset=None, empty_label=None, widget=forms.RadioSelect)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.payments.models import ListingPackage
        self.fields['package'].queryset = ListingPackage.objects.filter(is_active=True)
