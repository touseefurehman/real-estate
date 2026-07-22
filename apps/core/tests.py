from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.listings.models import Property, PropertyType
from apps.locations.models import City, Country, State


class HomeViewTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user(username='owner', password='pw12345!')
        country = Country.objects.create(name='United States', slug='united-states')
        state = State.objects.create(country=country, name='Texas', slug='texas')
        self.city = City.objects.create(state=state, name='Austin', slug='austin')
        house = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        Property.objects.create(
            owner=owner, title='Featured Home', description='desc',
            listing_type=Property.ListingType.SALE, property_type=house,
            price=250000, country=country, state=state, city=self.city,
            status=Property.Status.PUBLISHED, is_featured=True,
        )

    def test_home_returns_200_with_expected_sections(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('Featured Home', [p.title for p in response.context['featured_properties']])
        self.assertIn(self.city, response.context['popular_cities'])
