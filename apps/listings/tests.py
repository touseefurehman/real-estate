from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.locations.models import City, Country, State

from .models import Property, PropertyType


class ListingsTestMixin:
    def setUp(self):
        self.owner = User.objects.create_user(username='owner1', password='pw12345!', role=User.Role.OWNER)
        self.country = Country.objects.create(name='United States', slug='united-states')
        self.state = State.objects.create(country=self.country, name='Texas', slug='texas')
        self.city = City.objects.create(state=self.state, name='Austin', slug='austin')
        self.house_type = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        self.land_type = PropertyType.objects.create(name='Land', slug='land', group=PropertyType.Group.LAND)

    def make_property(self, **overrides):
        defaults = dict(
            owner=self.owner, title='Test House', description='A nice house',
            listing_type=Property.ListingType.SALE, property_type=self.house_type,
            price=100000, country=self.country, state=self.state, city=self.city,
            status=Property.Status.PUBLISHED,
        )
        defaults.update(overrides)
        return Property.objects.create(**defaults)


class PropertySlugTests(ListingsTestMixin, TestCase):
    def test_slug_is_generated_and_unique(self):
        p1 = self.make_property(title='Lovely Home')
        p2 = self.make_property(title='Lovely Home')
        self.assertEqual(p1.slug, 'lovely-home')
        self.assertEqual(p2.slug, 'lovely-home-2')


class SearchViewTests(ListingsTestMixin, TestCase):
    def test_buy_page_only_shows_published_residential_sale(self):
        published = self.make_property(title='Visible House')
        self.make_property(title='Hidden Draft', status=Property.Status.DRAFT)
        self.make_property(title='A Land Plot', property_type=self.land_type)

        response = self.client.get(reverse('listings:buy'))
        self.assertEqual(response.status_code, 200)
        titles = [p.title for p in response.context['page_obj']]
        self.assertIn('Visible House', titles)
        self.assertNotIn('Hidden Draft', titles)
        self.assertNotIn('A Land Plot', titles)

    def test_land_page_shows_only_land(self):
        self.make_property(title='Some Land', property_type=self.land_type)
        self.make_property(title='Some House')
        response = self.client.get(reverse('listings:land'))
        titles = [p.title for p in response.context['page_obj']]
        self.assertIn('Some Land', titles)
        self.assertNotIn('Some House', titles)


class PropertyDetailViewTests(ListingsTestMixin, TestCase):
    def test_detail_view_increments_views_count(self):
        prop = self.make_property()
        url = reverse('listings:detail', kwargs={'slug': prop.slug})
        self.client.get(url)
        self.client.get(url)
        prop.refresh_from_db()
        self.assertEqual(prop.views_count, 2)

    def test_unpublished_listing_hidden_from_anonymous(self):
        prop = self.make_property(status=Property.Status.PENDING)
        response = self.client.get(reverse('listings:detail', kwargs={'slug': prop.slug}))
        self.assertEqual(response.status_code, 404)

    def test_owner_can_preview_own_pending_listing(self):
        prop = self.make_property(status=Property.Status.PENDING)
        self.client.force_login(self.owner)
        response = self.client.get(reverse('listings:detail', kwargs={'slug': prop.slug}))
        self.assertEqual(response.status_code, 200)


class MyListingsViewTests(ListingsTestMixin, TestCase):
    def test_requires_login(self):
        response = self.client.get(reverse('listings:my_listings'))
        self.assertEqual(response.status_code, 302)

    def test_shows_only_own_listings(self):
        other_owner = User.objects.create_user(username='owner2', password='pw12345!')
        self.make_property(title='Mine')
        self.make_property(title='Not Mine', owner=other_owner)

        self.client.force_login(self.owner)
        response = self.client.get(reverse('listings:my_listings'))
        titles = [p.title for p in response.context['properties']]
        self.assertIn('Mine', titles)
        self.assertNotIn('Not Mine', titles)
