from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User


class DashboardAccessTests(TestCase):
    def setUp(self):
        self.regular_user = User.objects.create_user(username='regular', password='pw12345!')
        self.staff_user = User.objects.create_user(username='staffer', password='pw12345!', is_staff=True)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse('dashboard:stats'))
        self.assertEqual(response.status_code, 302)

    def test_non_staff_redirected(self):
        self.client.force_login(self.regular_user)
        response = self.client.get(reverse('dashboard:stats'))
        self.assertEqual(response.status_code, 302)

    def test_staff_can_access(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse('dashboard:stats'))
        self.assertEqual(response.status_code, 200)
