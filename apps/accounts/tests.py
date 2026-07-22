from django.test import TestCase
from django.urls import reverse

from .models import PhoneOTP, Profile, User
from .tokens import email_verification_token


class SignupTests(TestCase):
    def test_signup_creates_user_and_profile(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'phone_number': '',
            'role': User.Role.OWNER,
            'password1': 'SuperSecret123!',
            'password2': 'SuperSecret123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='newuser')
        self.assertEqual(user.role, User.Role.OWNER)
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertFalse(user.is_email_verified)


class EmailVerificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='verifyme', email='verifyme@example.com', password='pw12345!')

    def test_valid_token_verifies_email(self):
        from django.utils.encoding import force_bytes
        from django.utils.http import urlsafe_base64_encode

        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = email_verification_token.make_token(self.user)
        url = reverse('accounts:verify_email_confirm', kwargs={'uidb64': uid, 'token': token})
        self.client.get(url)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_email_verified)

    def test_invalid_token_does_not_verify(self):
        from django.utils.encoding import force_bytes
        from django.utils.http import urlsafe_base64_encode

        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        url = reverse('accounts:verify_email_confirm', kwargs={'uidb64': uid, 'token': 'bad-token'})
        self.client.get(url)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_email_verified)


class PhoneOTPTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='phoneuser', password='pw12345!')
        self.client.force_login(self.user)

    def test_request_and_verify_otp(self):
        self.client.post(reverse('accounts:request_phone_otp'), {'phone_number': '+15551234567'})
        otp = PhoneOTP.objects.filter(user=self.user).first()
        self.assertIsNotNone(otp)

        self.client.post(reverse('accounts:verify_phone_otp'), {'code': otp.code})
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_phone_verified)

    def test_wrong_code_does_not_verify(self):
        self.client.post(reverse('accounts:request_phone_otp'), {'phone_number': '+15551234567'})
        self.client.post(reverse('accounts:verify_phone_otp'), {'code': '000000'})
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_phone_verified)
