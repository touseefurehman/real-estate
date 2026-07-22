from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.listings.models import Property, PropertyType
from apps.locations.models import City, Country, State

from .models import Inquiry


class InquiryTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='pw12345!', email='owner@example.com')
        country = Country.objects.create(name='United States', slug='united-states')
        state = State.objects.create(country=country, name='Texas', slug='texas')
        city = City.objects.create(state=state, name='Austin', slug='austin')
        house = PropertyType.objects.create(name='House', slug='house', group=PropertyType.Group.RESIDENTIAL)
        self.property = Property.objects.create(
            owner=self.owner, title='Nice House', description='desc',
            listing_type=Property.ListingType.SALE, property_type=house,
            price=100000, country=country, state=state, city=city,
            status=Property.Status.PUBLISHED,
        )

    def test_create_inquiry_saves_and_redirects(self):
        url = reverse('inquiries:create', kwargs={'slug': self.property.slug})
        response = self.client.post(url, {
            'name': 'Jane Buyer', 'email': 'jane@example.com', 'phone': '',
            'inquiry_type': 'message', 'message': 'Interested!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Inquiry.objects.count(), 1)
        inquiry = Inquiry.objects.first()
        self.assertEqual(inquiry.property, self.property)
        self.assertEqual(inquiry.name, 'Jane Buyer')

    def test_owner_inbox_requires_login(self):
        response = self.client.get(reverse('inquiries:owner_inbox'))
        self.assertEqual(response.status_code, 302)

    def test_owner_inbox_shows_inquiries_for_own_properties(self):
        Inquiry.objects.create(property=self.property, name='Jane', email='jane@example.com',
                                inquiry_type='message', message='Hi')
        self.client.force_login(self.owner)
        response = self.client.get(reverse('inquiries:owner_inbox'))
        self.assertEqual(len(response.context['inquiries']), 1)
