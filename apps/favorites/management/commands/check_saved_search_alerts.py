from urllib.parse import parse_qs

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.template.loader import render_to_string
from django.utils import timezone

from apps.favorites.models import SavedSearch
from apps.listings.filters import PropertyFilter
from apps.listings.models import Property


class Command(BaseCommand):
    help = "Emails users about newly published properties matching their saved searches."

    def handle(self, *args, **options):
        base_qs = Property.objects.filter(status=Property.Status.PUBLISHED)
        sent = 0
        for saved_search in SavedSearch.objects.select_related('user').all():
            query_dict = {k: v[0] for k, v in parse_qs(saved_search.query_string).items()}
            filtered = PropertyFilter(query_dict, queryset=base_qs).qs
            since = saved_search.last_notified_at or saved_search.created_at
            new_matches = filtered.filter(published_at__gt=since)

            if new_matches.exists():
                body = render_to_string('favorites/emails/saved_search_alert.txt', {
                    'user': saved_search.user,
                    'saved_search': saved_search,
                    'properties': new_matches,
                    'SITE_NAME': settings.SITE_NAME,
                })
                send_mail(
                    f"New properties matching '{saved_search.name}'",
                    body,
                    settings.DEFAULT_FROM_EMAIL,
                    [saved_search.user.email],
                    fail_silently=True,
                )
                saved_search.last_notified_at = timezone.now()
                saved_search.save(update_fields=['last_notified_at'])
                sent += 1

        self.stdout.write(self.style.SUCCESS(f"Sent {sent} saved search alert email(s)."))
