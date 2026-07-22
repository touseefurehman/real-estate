from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.listings.models import Property, PropertyType
from apps.locations.models import City, Country, State

from .models import ReportedListing


class ReportListingTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user(username='owner', password='pw12345!')
        country = Country.objects.create(name='United States', slug='united-states')
        state = State.objects.create(country=country, name='Texas', slug='texas')
        city = City.objects.create(state=state, name='Austin', slug='austin')
        house = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        self.property = Property.objects.create(
            owner=owner, title='Suspicious Listing', description='desc',
            listing_type=Property.ListingType.SALE, property_type=house,
            price=1, country=country, state=state, city=city,
            status=Property.Status.PUBLISHED,
        )

    def test_anonymous_user_can_report_listing(self):
        url = reverse('reports:report_listing', kwargs={'slug': self.property.slug})
        response = self.client.post(url, {'reason': 'fraud', 'details': 'Price is unrealistic.'})
        self.assertEqual(response.status_code, 302)
        report = ReportedListing.objects.get(property=self.property)
        self.assertEqual(report.reason, 'fraud')
        self.assertEqual(report.status, ReportedListing.Status.OPEN)
        self.assertIsNone(report.reported_by)
