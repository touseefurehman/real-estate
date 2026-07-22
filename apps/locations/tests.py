from django.test import TestCase

from .models import City, Country, Neighborhood, State


class LocationHierarchyTests(TestCase):
    def setUp(self):
        self.country = Country.objects.create(name='United States', slug='united-states')
        self.state = State.objects.create(country=self.country, name='Texas', slug='texas')
        self.city = City.objects.create(state=self.state, name='Austin', slug='austin')
        self.neighborhood = Neighborhood.objects.create(city=self.city, name='Downtown', slug='downtown')

    def test_str_representations(self):
        self.assertEqual(str(self.country), 'United States')
        self.assertIn('Texas', str(self.state))
        self.assertIn('Austin', str(self.city))
        self.assertIn('Downtown', str(self.neighborhood))

    def test_unique_together_allows_same_slug_in_different_parents(self):
        other_state = State.objects.create(country=self.country, name='California', slug='california')
        # Same city slug 'austin' should be allowed under a different state.
        City.objects.create(state=other_state, name='Austin Heights', slug='austin')
        self.assertEqual(City.objects.filter(slug='austin').count(), 2)
