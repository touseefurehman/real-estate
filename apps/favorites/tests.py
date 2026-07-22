from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.listings.models import Property, PropertyType
from apps.locations.models import City, Country, State

from .models import SavedProperty, SavedSearch


class FavoritesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='seeker', password='pw12345!')
        owner = User.objects.create_user(username='owner', password='pw12345!')
        country = Country.objects.create(name='United States', slug='united-states')
        state = State.objects.create(country=country, name='Texas', slug='texas')
        city = City.objects.create(state=state, name='Austin', slug='austin')
        house = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        self.property = Property.objects.create(
            owner=owner, title='Nice House', description='desc',
            listing_type=Property.ListingType.SALE, property_type=house,
            price=100000, country=country, state=state, city=city,
            status=Property.Status.PUBLISHED,
        )
        self.client.force_login(self.user)

    def test_toggle_adds_then_removes_favorite(self):
        url = reverse('favorites:toggle', kwargs={'slug': self.property.slug})
        self.client.get(url)
        self.assertTrue(SavedProperty.objects.filter(user=self.user, property=self.property).exists())

        self.client.get(url)
        self.assertFalse(SavedProperty.objects.filter(user=self.user, property=self.property).exists())

    def test_save_search_creates_record(self):
        response = self.client.post(reverse('favorites:save_search'), {
            'name': 'Austin Houses Under 200k',
            'query_string': 'city=1&max_price=200000',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SavedSearch.objects.filter(user=self.user, name='Austin Houses Under 200k').exists())
