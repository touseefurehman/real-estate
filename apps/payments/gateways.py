"""Swappable payment gateway interface.

Default gateway is 'fake': it always succeeds and generates a fake reference,
so the full checkout flow (order -> payment -> feature activation) works
end-to-end with zero external accounts. Switch PAYMENT_GATEWAY to 'stripe'
and fill in the STRIPE_* settings to charge real cards later.
"""
import uuid

from django.conf import settings


class PaymentResult:
    def __init__(self, success, reference=''):
        self.success = success
        self.reference = reference


class FakeGateway:
    def charge(self, order, card_details=None):
        return PaymentResult(success=True, reference=f"FAKE-{uuid.uuid4().hex[:12].upper()}")


class StripeGateway:
    def charge(self, order, card_details=None):
        import stripe  # add 'stripe' to requirements to enable

        stripe.api_key = settings.STRIPE_SECRET_KEY
        intent = stripe.PaymentIntent.create(
            amount=int(order.amount * 100),
            currency='usd',
            payment_method=card_details.get('payment_method_id') if card_details else None,
            confirm=True,
        )
        return PaymentResult(success=intent.status == 'succeeded', reference=intent.id)


def get_gateway():
    if settings.PAYMENT_GATEWAY == 'stripe':
        return StripeGateway()
    return FakeGateway()
