from django.conf import settings
from django.db import models


class Inquiry(models.Model):
    class Type(models.TextChoices):
        CALL = 'call', 'Call'
        WHATSAPP = 'whatsapp', 'WhatsApp'
        MESSAGE = 'message', 'Message'
        INFO_REQUEST = 'info_request', 'Request More Information'
        SCHEDULE_VISIT = 'schedule_visit', 'Schedule a Visit'

    property = models.ForeignKey('listings.Property', on_delete=models.CASCADE, related_name='inquiries')
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='inquiries_sent')

    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=32, blank=True)

    inquiry_type = models.CharField(max_length=20, choices=Type.choices, default=Type.MESSAGE)
    message = models.TextField(blank=True)
    preferred_visit_date = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Inquiries'

    def __str__(self):
        return f"{self.get_inquiry_type_display()} - {self.property.title} - {self.name}"
