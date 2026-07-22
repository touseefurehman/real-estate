from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum
from django.shortcuts import render

from apps.accounts.models import User
from apps.inquiries.models import Inquiry
from apps.listings.models import Property
from apps.payments.models import Order
from apps.reports.models import ReportedListing


@staff_member_required
def stats(request):
    context = {
        'total_users': User.objects.count(),
        'total_seekers': User.objects.filter(role=User.Role.SEEKER).count(),
        'total_owners': User.objects.filter(role=User.Role.OWNER).count(),
        'total_agents': User.objects.filter(role=User.Role.AGENT).count(),

        'total_properties': Property.objects.count(),
        'pending_properties': Property.objects.filter(status=Property.Status.PENDING).count(),
        'published_properties': Property.objects.filter(status=Property.Status.PUBLISHED).count(),
        'featured_properties': Property.objects.filter(is_featured=True).count(),

        'total_inquiries': Inquiry.objects.count(),
        'open_reports': ReportedListing.objects.filter(status=ReportedListing.Status.OPEN).count(),

        'total_revenue': Order.objects.filter(status=Order.Status.PAID).aggregate(total=Sum('amount'))['total'] or 0,
        'recent_orders': Order.objects.filter(status=Order.Status.PAID).order_by('-paid_at')[:10],
    }
    return render(request, 'dashboard/stats.html', context)
