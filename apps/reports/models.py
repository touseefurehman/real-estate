from django.conf import settings
from django.db import models


class ReportedListing(models.Model):
    class Reason(models.TextChoices):
        FRAUD = 'fraud', 'Suspected Fraud'
        WRONG_INFO = 'wrong_info', 'Incorrect Information'
        ALREADY_SOLD = 'already_sold', 'Already Sold / Rented'
        DUPLICATE = 'duplicate', 'Duplicate Listing'
        INAPPROPRIATE = 'inappropriate', 'Inappropriate Content'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        RESOLVED = 'resolved', 'Resolved'
        DISMISSED = 'dismissed', 'Dismissed'

    property = models.ForeignKey('listings.Property', on_delete=models.CASCADE, related_name='reports')
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    reason = models.CharField(max_length=20, choices=Reason.choices)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report<{self.property.title}, {self.reason}>"
