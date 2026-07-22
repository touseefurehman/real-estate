from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage, FAQItem


class StaticPageTests(TestCase):
    def test_static_pages_return_200(self):
        for name in ['pages:about', 'pages:faq', 'pages:terms', 'pages:privacy',
                     'pages:listing_policy', 'pages:refund_policy', 'pages:fraud_safety']:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200, f"{name} did not return 200")


class ContactFormTests(TestCase):
    def test_contact_form_saves_message(self):
        response = self.client.post(reverse('pages:contact'), {
            'name': 'John Doe', 'email': 'john@example.com', 'subject': 'Question',
            'message': 'How does verification work?',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(ContactMessage.objects.filter(email='john@example.com').exists())


class FAQTests(TestCase):
    def test_faq_items_render_in_order(self):
        FAQItem.objects.create(question='Second?', answer='B', order=2)
        FAQItem.objects.create(question='First?', answer='A', order=1)
        response = self.client.get(reverse('pages:faq'))
        questions = [item.question for item in response.context['items']]
        self.assertEqual(questions, ['First?', 'Second?'])
