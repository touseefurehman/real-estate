from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class PropertyType(models.Model):
    class Group(models.TextChoices):
        RESIDENTIAL = 'residential', 'Residential'
        LAND = 'land', 'Land'
        COMMERCIAL = 'commercial', 'Commercial'
        DEVELOPMENT = 'development', 'New Development'

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    group = models.CharField(max_length=20, choices=Group.choices)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Bootstrap icon class, e.g. bi-wifi')

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Amenities'

    def __str__(self):
        return self.name


class Property(models.Model):
    class ListingType(models.TextChoices):
        SALE = 'sale', 'For Sale'
        RENT = 'rent', 'For Rent'

    class Furnished(models.TextChoices):
        FURNISHED = 'furnished', 'Furnished'
        UNFURNISHED = 'unfurnished', 'Unfurnished'
        NA = 'na', 'Not Applicable'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING = 'pending', 'Pending Review'
        PUBLISHED = 'published', 'Published'
        REJECTED = 'rejected', 'Rejected'
        EXPIRED = 'expired', 'Expired'

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='properties')

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField()

    listing_type = models.CharField(max_length=10, choices=ListingType.choices)
    property_type = models.ForeignKey(PropertyType, on_delete=models.PROTECT, related_name='properties')

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    rejection_reason = models.TextField(blank=True)

    price = models.DecimalField(max_digits=14, decimal_places=2)

    country = models.ForeignKey('locations.Country', on_delete=models.PROTECT, related_name='properties')
    state = models.ForeignKey('locations.State', on_delete=models.PROTECT, related_name='properties')
    city = models.ForeignKey('locations.City', on_delete=models.PROTECT, related_name='properties')
    neighborhood = models.ForeignKey('locations.Neighborhood', on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='properties')
    address = models.CharField(max_length=255, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    bedrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    bathrooms = models.PositiveSmallIntegerField(null=True, blank=True)
    property_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                         help_text='In square meters')
    land_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                     help_text='In square meters')
    furnished = models.CharField(max_length=12, choices=Furnished.choices, default=Furnished.NA)

    amenities = models.ManyToManyField(Amenity, blank=True, related_name='properties')

    is_verified_property = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    featured_until = models.DateTimeField(null=True, blank=True)
    package = models.ForeignKey('payments.ListingPackage', on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='properties')

    views_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-is_featured', '-published_at', '-created_at']
        verbose_name_plural = 'Properties'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)[:250]
            slug = base_slug
            i = 1
            while Property.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base_slug}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('listings:detail', kwargs={'slug': self.slug})

    @property
    def is_active_featured(self):
        return self.is_featured and (self.featured_until is None or self.featured_until > timezone.now())

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first() or self.images.first()

    @property
    def is_expired(self):
        return bool(self.expires_at and self.expires_at < timezone.now())


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='properties/images/')
    is_primary = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Image<{self.property_id}>"


class PropertyVideo(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='videos')
    video_file = models.FileField(upload_to='properties/videos/', blank=True, null=True)
    video_url = models.URLField(blank=True, help_text='External video link (e.g. YouTube)')
    caption = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Video<{self.property_id}>"
