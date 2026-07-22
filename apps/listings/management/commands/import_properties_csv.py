import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.listings.csv_utils import import_properties_from_csv


class Command(BaseCommand):
    help = "Import properties from a CSV file."

    def add_arguments(self, parser):
        parser.add_argument('csv_path', help='Path to the CSV file to import.')
        parser.add_argument(
            '--default-owner',
            default='csv_demo_owner',
            help='Fallback username to use when owner_username is blank or missing.',
        )

    def handle(self, *args, **options):
        csv_path = options['csv_path']
        default_owner = options['default_owner']

        try:
            with open(csv_path, 'r', encoding='utf-8-sig', newline='') as csv_file:
                reader = csv.DictReader(csv_file)
                if not reader.fieldnames:
                    raise CommandError("CSV file is empty or missing a header row.")
                missing_columns = [column for column in ('title', 'listing_type', 'property_type_slug', 'price', 'country', 'state', 'city') if column not in reader.fieldnames]
                if missing_columns:
                    raise CommandError(f"Missing required CSV columns: {', '.join(missing_columns)}")

                with transaction.atomic():
                    result = import_properties_from_csv(reader, default_owner_username=default_owner)
        except FileNotFoundError as exc:
            raise CommandError(f"CSV file not found: {csv_path}") from exc

        self.stdout.write(self.style.SUCCESS(
            f"Imported {result['created']} new listing(s) and updated {result['updated']} existing listing(s)."
        ))
        self.stdout.write(f"Titles: {', '.join(result['titles'])}")
