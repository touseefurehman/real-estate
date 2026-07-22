from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.listings.models import Property


class Command(BaseCommand):
    help = "Expires published listings past their expires_at date and clears stale featured flags."

    def handle(self, *args, **options):
        now = timezone.now()

        expired = Property.objects.filter(status=Property.Status.PUBLISHED, expires_at__lt=now)
        count = expired.update(status=Property.Status.EXPIRED)

        unfeatured = Property.objects.filter(is_featured=True, featured_until__lt=now).update(
            is_featured=False, featured_until=None
        )

        self.stdout.write(self.style.SUCCESS(f"Expired {count} listing(s), unfeatured {unfeatured} listing(s)."))
