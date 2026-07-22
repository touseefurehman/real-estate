"""
Django settings for the Real Estate Marketplace project.
"""

import environ
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / '.env')

SECRET_KEY = env('SECRET_KEY', default='django-insecure-temporary-key-for-local-development-only-12345')
DEBUG = env.bool('DEBUG', default=False)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1', '.up.railway.app'])
CSRF_TRUSTED_ORIGINS = env.list(
    'CSRF_TRUSTED_ORIGINS',
    default=[
        f'https://{host.lstrip(".")}'
        for host in ALLOWED_HOSTS
        if host not in {'localhost', '127.0.0.1', '*'}
    ] + ['https://*.up.railway.app'],
)
DATABASES = {
    'default': env.db('DATABASE_URL', default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
}
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    'django.contrib.sitemaps',

    # Third-party
    'crispy_forms',
    'crispy_bootstrap5',
    'django_filters',
    'formtools',

    # Local apps
    'apps.accounts',
    'apps.locations',
    'apps.listings',
    'apps.inquiries',
    'apps.favorites',
    'apps.payments',
    'apps.reports',
    'apps.blog',
    'apps.pages',
    'apps.core',
    'apps.dashboard',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.site_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

AUTH_USER_MODEL = 'accounts.User'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

MEDIA_URL = 'media/'
MEDIA_ROOT = Path(env('MEDIA_ROOT', default=str(BASE_DIR / 'media')))

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = env.bool('SECURE_SSL_REDIRECT', default=not DEBUG)
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

# Auth redirects
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'core:home'
LOGOUT_REDIRECT_URL = 'core:home'

# Crispy forms
CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

# Email
EMAIL_BACKEND = env('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL', default='no-reply@realestate.local')

# Site
SITE_NAME = env('SITE_NAME', default='RealEstate Marketplace')
SITE_DOMAIN = env('SITE_DOMAIN', default='localhost:8000')

# Payments (swappable gateway — see apps/payments/gateways.py)
PAYMENT_GATEWAY = env('PAYMENT_GATEWAY', default='fake')
STRIPE_PUBLIC_KEY = env('STRIPE_PUBLIC_KEY', default='')
STRIPE_SECRET_KEY = env('STRIPE_SECRET_KEY', default='')

# SMS / phone OTP (swappable backend — see apps/accounts/sms.py)
SMS_BACKEND = env('SMS_BACKEND', default='console')
TWILIO_ACCOUNT_SID = env('TWILIO_ACCOUNT_SID', default='')
TWILIO_AUTH_TOKEN = env('TWILIO_AUTH_TOKEN', default='')
TWILIO_FROM_NUMBER = env('TWILIO_FROM_NUMBER', default='')

# Pagination
LISTINGS_PER_PAGE = 12

# Session-based wizard file storage for the property submission wizard
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

JAZZMIN_SETTINGS = {
    'site_title': 'Bel-Afe Admin',
    'site_header': 'Bel-Afe Admin',
    'site_brand': 'Bel-Afe',
    'site_logo': 'images/bel-afe-logo.png',
    'site_logo_classes': 'img-circle elevation-3',
    'welcome_sign': 'Welcome to Bel-Afe Admin',
    'copyright': 'Bel-Afe',
    'search_model': ['accounts.User', 'listings.Property', 'locations.City', 'payments.Order'],
    'topmenu_links': [
        {'name': 'Dashboard', 'url': 'admin:index', 'permissions': ['accounts.view_user']},
        {'name': 'Site Home', 'url': 'core:home', 'new_window': True},
    ],
    'usermenu_links': [
        {'name': 'My Profile', 'url': 'admin:accounts_user_changelist'},
    ],
    'show_sidebar': True,
    'navigation_expanded': True,
    'icons': {
        'accounts.user': 'fas fa-user',
        'accounts.identityverificationrequest': 'fas fa-id-card',
        'accounts.phoneotp': 'fas fa-mobile-alt',
        'listings.property': 'fas fa-house',
        'listings.propertytype': 'fas fa-tags',
        'listings.amenity': 'fas fa-circle-check',
        'locations.country': 'fas fa-globe',
        'locations.state': 'fas fa-map',
        'locations.city': 'fas fa-location-dot',
        'locations.neighborhood': 'fas fa-map-pin',
        'payments.listingpackage': 'fas fa-box-open',
        'payments.subscriptionplan': 'fas fa-credit-card',
        'payments.subscription': 'fas fa-receipt',
        'payments.discountcode': 'fas fa-ticket',
        'payments.order': 'fas fa-bag-shopping',
        'inquiries.inquiry': 'fas fa-comments',
        'favorites.savedproperty': 'fas fa-heart',
        'favorites.savedsearch': 'fas fa-search',
        'reports.reportedlisting': 'fas fa-flag',
        'blog.blogpost': 'fas fa-newspaper',
        'pages.faqitem': 'fas fa-circle-question',
        'pages.contactmessage': 'fas fa-envelope',
    },
    'order_with_respect_to': [
        'accounts',
        'listings',
        'locations',
        'payments',
        'inquiries',
        'favorites',
        'reports',
        'blog',
        'pages',
    ],
}

JAZZMIN_UI_TWEAKS = {
    'navbar_small_text': False,
    'footer_small_text': True,
    'body_small_text': False,
    'brand_small_text': False,
    'brand_colour': 'navbar-primary',
    'accent': 'accent-primary',
    'navbar': 'navbar-dark',
    'sidebar': 'sidebar-dark-primary',
    'sidebar_nav_small_text': False,
    'sidebar_disable_expand': False,
    'sidebar_nav_child_indent': False,
    'sidebar_fixed': True,
    'theme': 'flatly',
    'dark_mode_theme': None,
}
