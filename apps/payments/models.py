from django.conf import settings
from django.db import models


class ListingPackage(models.Model):
    class Tier(models.TextChoices):
        FREE = 'free', 'Free Listing'
        FEATURED = 'featured', 'Featured Listing'
        PREMIUM = 'premium', 'Premium Listing'

    name = models.CharField(max_length=100)
    tier = models.CharField(max_length=10, choices=Tier.choices, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    duration_days = models.PositiveIntegerField(default=30)
    max_photos = models.PositiveIntegerField(default=5)
    is_featured_placement = models.BooleanField(default=False)
    homepage_promotion = models.BooleanField(default=False)
    priority_search_placement = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['price']

    def __str__(self):
        return self.name


class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=100)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_active_listings = models.PositiveIntegerField(default=10)
    includes_lead_dashboard = models.BooleanField(default=True)
    includes_listing_analytics = models.BooleanField(default=True)
    discounted_featured_pct = models.PositiveIntegerField(default=0, help_text='% discount on Featured upgrades')
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Subscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name='subscriptions')
    is_active = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    current_period_end = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.plan}"


class DiscountCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    percent_off = models.PositiveIntegerField(default=0)
    amount_off = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    max_uses = models.PositiveIntegerField(default=0, help_text='0 = unlimited')
    times_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code

    def apply(self, amount):
        if self.percent_off:
            amount -= amount * self.percent_off / 100
        if self.amount_off:
            amount -= self.amount_off
        return max(amount, 0)


class Order(models.Model):
    class Kind(models.TextChoices):
        LISTING_PACKAGE = 'listing_package', 'Listing Package'
        SUBSCRIPTION = 'subscription', 'Subscription'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'
        FAILED = 'failed', 'Failed'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    kind = models.CharField(max_length=20, choices=Kind.choices)
    property = models.ForeignKey('listings.Property', on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name='orders')
    listing_package = models.ForeignKey(ListingPackage, on_delete=models.SET_NULL, null=True, blank=True)
    subscription_plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True, blank=True)
    discount_code = models.ForeignKey(DiscountCode, on_delete=models.SET_NULL, null=True, blank=True)

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    gateway_reference = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order#{self.pk} - {self.user} - {self.amount}"
