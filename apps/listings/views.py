from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.core.paginator import Paginator
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import DetailView
from formtools.wizard.views import SessionWizardView

from apps.favorites.models import SavedProperty
from apps.inquiries.models import Inquiry

from .filters import PropertyFilter
from .forms import CategoryForm, InfoForm, LocationForm, MediaForm, PackageForm
from .models import Property, PropertyImage, PropertyType, PropertyVideo


def _base_queryset():
    return Property.objects.filter(status=Property.Status.PUBLISHED).select_related(
        'property_type', 'city', 'state', 'country', 'owner'
    ).prefetch_related('images')


def search(request, group=None, listing_type=None, title='Search Properties'):
    qs = _base_queryset()
    if group:
        qs = qs.filter(property_type__group=group)
    if listing_type:
        qs = qs.filter(listing_type=listing_type)

    property_filter = PropertyFilter(request.GET, queryset=qs)
    view_mode = request.GET.get('view', 'grid')
    if view_mode not in ('grid', 'list', 'map'):
        view_mode = 'grid'

    paginator = Paginator(property_filter.qs, settings.LISTINGS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))

    map_properties = property_filter.qs.exclude(latitude__isnull=True).exclude(longitude__isnull=True)[:200]

    return render(request, 'listings/search.html', {
        'filter': property_filter,
        'page_obj': page_obj,
        'map_properties': map_properties,
        'view_mode': view_mode,
        'title': title,
        'querystring': request.GET.urlencode(),
    })


def buy(request):
    return search(request, group=PropertyType.Group.RESIDENTIAL, listing_type=Property.ListingType.SALE, title='Buy')


def rent(request):
    return search(request, group=PropertyType.Group.RESIDENTIAL, listing_type=Property.ListingType.RENT, title='Rent')


def land(request):
    return search(request, group=PropertyType.Group.LAND, title='Land for Sale')


def commercial(request):
    return search(request, group=PropertyType.Group.COMMERCIAL, title='Commercial Properties')


def new_developments(request):
    return search(request, group=PropertyType.Group.DEVELOPMENT, title='New Developments')


class PropertyDetailView(DetailView):
    model = Property
    template_name = 'listings/detail.html'
    context_object_name = 'property'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        qs = Property.objects.select_related('owner', 'owner__profile', 'property_type', 'city', 'state', 'country')
        if self.request.user.is_authenticated:
            from django.db.models import Q
            return qs.filter(Q(status=Property.Status.PUBLISHED) | Q(owner=self.request.user))
        return qs.filter(status=Property.Status.PUBLISHED)

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        Property.objects.filter(pk=self.object.pk).update(views_count=F('views_count') + 1)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop = self.object
        if self.request.user.is_authenticated:
            context['is_saved'] = SavedProperty.objects.filter(user=self.request.user, property=prop).exists()
        context['whatsapp_number'] = getattr(prop.owner.profile, 'whatsapp_number', '') or prop.owner.phone_number
        return context


@login_required
def my_listings(request):
    properties = request.user.properties.all().order_by('-created_at')
    return render(request, 'listings/my_listings.html', {'properties': properties})


@login_required
def listing_performance(request, slug):
    property_obj = get_object_or_404(Property, slug=slug, owner=request.user)
    inquiries = Inquiry.objects.filter(property=property_obj).order_by('-created_at')
    return render(request, 'listings/listing_performance.html', {
        'property': property_obj, 'inquiries': inquiries,
    })


PROPERTY_SUBMISSION_FORMS = [
    ('category', CategoryForm),
    ('info', InfoForm),
    ('media', MediaForm),
    ('location', LocationForm),
    ('package', PackageForm),
]


class PropertySubmissionWizard(SessionWizardView):
    form_list = PROPERTY_SUBMISSION_FORMS
    template_name = 'listings/submit_wizard.html'
    file_storage = FileSystemStorage(location=str(settings.MEDIA_ROOT / 'tmp_wizard'))

    def get_form_kwargs(self, step=None):
        return {}

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please log in or create an account first to list a property.")
            return redirect(f"{reverse('accounts:login')}?next={reverse('listings:submit_start')}")
        return super().dispatch(request, *args, **kwargs)

    def done(self, form_list, **kwargs):
        data = {}
        for form in form_list:
            data.update(form.cleaned_data)

        prop = Property.objects.create(
            owner=self.request.user,
            title=data['title'],
            description=data['description'],
            listing_type=data['listing_type'],
            property_type=data['property_type'],
            price=data['price'],
            bedrooms=data.get('bedrooms'),
            bathrooms=data.get('bathrooms'),
            property_size=data.get('property_size'),
            land_size=data.get('land_size'),
            furnished=data['furnished'],
            country=data['country'],
            state=data['state'],
            city=data['city'],
            neighborhood=data.get('neighborhood'),
            address=data.get('address', ''),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            status=Property.Status.PENDING,
            package=data['package'],
        )
        prop.amenities.set(data.get('amenities', []))

        for i, photo in enumerate(data.get('photos') or []):
            PropertyImage.objects.create(property=prop, image=photo, is_primary=(i == 0), order=i)

        if data.get('video_url'):
            PropertyVideo.objects.create(property=prop, video_url=data['video_url'])

        package = data['package']
        if package.price and package.price > 0:
            return redirect('payments:checkout_listing', property_id=prop.pk)

        messages.success(self.request, "Your property has been submitted and is pending admin approval.")
        return redirect('listings:my_listings')
