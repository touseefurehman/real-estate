"""Swappable SMS backend for phone OTP delivery.

Default is 'console' (prints to the runserver log) so phone verification
works end-to-end in dev with zero external accounts. Switch SMS_BACKEND to
'twilio' and fill in the TWILIO_* settings to send real SMS later.
"""
import logging

from django.conf import settings

logger = logging.getLogger('accounts.sms')


class ConsoleSMSBackend:
    def send(self, to_number, message):
        logger.info("[SMS to %s] %s", to_number, message)
        print(f"[SMS to {to_number}] {message}")
        return True


class TwilioSMSBackend:
    def send(self, to_number, message):
        from twilio.rest import Client  # imported lazily; add 'twilio' to requirements to enable

        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(body=message, from_=settings.TWILIO_FROM_NUMBER, to=to_number)
        return True


def get_sms_backend():
    if settings.SMS_BACKEND == 'twilio':
        return TwilioSMSBackend()
    return ConsoleSMSBackend()
