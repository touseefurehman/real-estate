from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('apps.core.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('', include('apps.listings.urls')),
    path('', include('apps.inquiries.urls')),
    path('saved/', include('apps.favorites.urls')),
    path('', include('apps.payments.urls')),
    path('', include('apps.reports.urls')),
    path('blog/', include('apps.blog.urls')),
    path('', include('apps.pages.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
