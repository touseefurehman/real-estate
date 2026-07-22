from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.listings.models import Property, PropertyType
from apps.locations.models import City, Country, State

from .gateways import FakeGateway
from .models import ListingPackage, Order


class FakeGatewayTests(TestCase):
    def test_charge_always_succeeds_with_reference(self):
        gateway = FakeGateway()
        order = Order(amount=29)
        result = gateway.charge(order)
        self.assertTrue(result.success)
        self.assertTrue(result.reference.startswith('FAKE-'))


class CheckoutTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='pw12345!')
        country = Country.objects.create(name='United States', slug='united-states')
        state = State.objects.create(country=country, name='Texas', slug='texas')
        city = City.objects.create(state=state, name='Austin', slug='austin')
        house = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        self.featured_package = ListingPackage.objects.create(
            name='Featured', tier=ListingPackage.Tier.FEATURED, price=29, duration_days=45,
            is_featured_placement=True,
        )
        self.property = Property.objects.create(
            owner=self.owner, title='Nice House', description='desc',
            listing_type=Property.ListingType.SALE, property_type=house,
            price=100000, country=country, state=state, city=city,
            status=Property.Status.PENDING, package=self.featured_package,
        )
        self.client.force_login(self.owner)

    def test_successful_checkout_marks_order_paid_and_features_property(self):
        response = self.client.post(reverse('payments:checkout_listing', kwargs={'property_id': self.property.pk}),
                                     {'discount_code': ''})
        self.assertEqual(response.status_code, 302)

        self.property.refresh_from_db()
        self.assertTrue(self.property.is_featured)
        self.assertIsNotNone(self.property.featured_until)

        order = Order.objects.get(property=self.property)
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertEqual(order.amount, 29)

    def test_checkout_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('payments:checkout_listing', kwargs={'property_id': self.property.pk}))
        self.assertEqual(response.status_code, 302)
