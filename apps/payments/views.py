from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.listings.models import Property

from .gateways import get_gateway
from .models import DiscountCode, ListingPackage, Order, Subscription, SubscriptionPlan


def pricing(request):
    packages = ListingPackage.objects.filter(is_active=True)
    plans = SubscriptionPlan.objects.filter(is_active=True)
    return render(request, 'payments/pricing.html', {'packages': packages, 'plans': plans})


def _apply_discount(request, amount):
    code = request.POST.get('discount_code', '').strip()
    if not code:
        return amount, None
    now = timezone.now()
    discount = DiscountCode.objects.filter(code__iexact=code, is_active=True,
                                            valid_from__lte=now, valid_until__gte=now).first()
    if not discount or (discount.max_uses and discount.times_used >= discount.max_uses):
        messages.warning(request, "That discount code is invalid or expired.")
        return amount, None
    return discount.apply(amount), discount


@login_required
def checkout_listing(request, property_id):
    property_obj = get_object_or_404(Property, pk=property_id, owner=request.user)
    package = property_obj.package or ListingPackage.objects.filter(tier=ListingPackage.Tier.FREE).first()

    if request.method == 'POST':
        amount, discount = _apply_discount(request, package.price)
        order = Order.objects.create(
            user=request.user, kind=Order.Kind.LISTING_PACKAGE, property=property_obj,
            listing_package=package, discount_code=discount, amount=amount,
        )
        result = get_gateway().charge(order)
        if result.success:
            order.status = Order.Status.PAID
            order.gateway_reference = result.reference
            order.paid_at = timezone.now()
            order.save()
            if discount:
                discount.times_used += 1
                discount.save(update_fields=['times_used'])

            property_obj.is_featured = package.is_featured_placement
            if property_obj.is_featured:
                property_obj.featured_until = timezone.now() + timedelta(days=package.duration_days)
            property_obj.expires_at = timezone.now() + timedelta(days=package.duration_days)
            property_obj.save()

            messages.success(request, "Payment successful! Your listing has been submitted for admin review.")
            return redirect('listings:my_listings')
        else:
            order.status = Order.Status.FAILED
            order.save()
            messages.error(request, "Payment failed. Please try again.")

    return render(request, 'payments/checkout.html', {'package': package, 'property': property_obj})


@login_required
def checkout_subscription(request, plan_id):
    plan = get_object_or_404(SubscriptionPlan, pk=plan_id, is_active=True)

    if request.method == 'POST':
        amount, discount = _apply_discount(request, plan.monthly_price)
        order = Order.objects.create(
            user=request.user, kind=Order.Kind.SUBSCRIPTION, subscription_plan=plan,
            discount_code=discount, amount=amount,
        )
        result = get_gateway().charge(order)
        if result.success:
            order.status = Order.Status.PAID
            order.gateway_reference = result.reference
            order.paid_at = timezone.now()
            order.save()
            if discount:
                discount.times_used += 1
                discount.save(update_fields=['times_used'])

            Subscription.objects.create(
                user=request.user, plan=plan,
                current_period_end=timezone.now() + timedelta(days=30),
            )
            messages.success(request, f"Subscribed to {plan.name}!")
            return redirect('accounts:profile')
        else:
            order.status = Order.Status.FAILED
            order.save()
            messages.error(request, "Payment failed. Please try again.")

    return render(request, 'payments/checkout_subscription.html', {'plan': plan})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'payments/my_orders.html', {'orders': orders})
