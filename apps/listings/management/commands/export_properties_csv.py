import csv

from django.core.management.base import BaseCommand

from apps.listings.csv_utils import write_properties_csv
from apps.listings.models import Property


class Command(BaseCommand):
    help = "Export properties to a CSV file."

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            nargs='?',
            default='exports/properties_export.csv',
            help='Where to write the CSV file.',
        )
        parser.add_argument(
            '--published-only',
            action='store_true',
            help='Export only published properties.',
        )

    def handle(self, *args, **options):
        csv_path = options['csv_path']
        queryset = Property.objects.select_related(
            'owner', 'property_type', 'country', 'state', 'city', 'neighborhood'
        ).prefetch_related('amenities').order_by('created_at')
        if options['published_only']:
            queryset = queryset.filter(status=Property.Status.PUBLISHED)

        with open(csv_path, 'w', encoding='utf-8', newline='') as csv_file:
            writer = csv.writer(csv_file)
            write_properties_csv(queryset, writer)

        self.stdout.write(self.style.SUCCESS(f"Exported {queryset.count()} listing(s) to {csv_path}."))
