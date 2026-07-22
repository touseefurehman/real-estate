# Real Estate Marketplace

A full-stack Django implementation of the real estate marketplace spec (see `new job.pdf`): listings across sale/rent/land/commercial/development categories, search & filters (list/grid/map views), multi-step "List a Property" wizard, seeker/owner/agent accounts with email/phone/identity verification, inquiries & lead tracking, saved properties/searches with email alerts, listing packages & agent subscriptions with a swappable payment gateway, listing reports, blog, static pages, and a staff dashboard on top of a customized Django admin.

## Stack

- Django 5 + PostgreSQL
- Server-rendered templates (Bootstrap 5 + django-crispy-forms) — no frontend build step
- django-filter (search/filters), django-formtools (submission wizard)
- Leaflet + OpenStreetMap for map view (free, no API key)
- WhatsApp contact via `wa.me` links (no API key)
- Payments and SMS are behind swappable interfaces defaulting to fake/console backends (see below) so everything works with zero external accounts

## Setup

```bash
python -m venv venv
source venv/Scripts/activate   # or venv\Scripts\activate on Windows cmd
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in a real `DATABASE_URL` for your Postgres instance (a database + user must already exist).

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_data      # locations, property types, amenities, packages, plans, FAQ, demo users + listings
python manage.py collectstatic --noinput
python manage.py runserver
```

Demo accounts created by `seed_demo_data` (password `demopass123`): `demo_owner`, `demo_agent` (has a public profile at `/accounts/agents/skyline-realty/`), `demo_seeker`.

## Railway deploy

1. Create a Railway project and add a PostgreSQL database.
2. Set the environment variables from `.env.example`, especially `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS`.
3. If you want uploaded images to persist, add a Railway volume and point `MEDIA_ROOT` at that mount path.
4. Deploy with the `Procfile` start command, which runs migrations, collects static files, and starts `gunicorn`.
5. After the first deploy, run `python manage.py seed_demo_data` once if you want the demo users and listings in production.

For a Railway hostname like `your-app.up.railway.app`, use:

```bash
ALLOWED_HOSTS=your-app.up.railway.app
CSRF_TRUSTED_ORIGINS=https://your-app.up.railway.app
```

If you do not want to set those manually right away, the app now also accepts Railway subdomains by default.

## CSV import/export

- Sample import file: [`data/sample_properties.csv`](data/sample_properties.csv)
- Import listings: `python manage.py import_properties_csv data/sample_properties.csv`
- Export listings: `python manage.py export_properties_csv exports/properties_export.csv`
- Export selected listings from Django admin with the `Export selected listings as CSV` action

The importer will create missing demo owners, locations, property types, and amenities so the sample file works on a fresh database.

## Swappable integrations

| Concern | Default (works out of the box) | Real backend |
|---|---|---|
| Payments | `PAYMENT_GATEWAY=fake` — always succeeds, see `apps/payments/gateways.py` | Set `PAYMENT_GATEWAY=stripe` + `STRIPE_SECRET_KEY` |
| Phone OTP / SMS | `SMS_BACKEND=console` — prints code to the runserver log, see `apps/accounts/sms.py` | Set `SMS_BACKEND=twilio` + `TWILIO_*` and add `twilio` to requirements |
| Email | Django console backend — prints emails to the runserver log | Set `EMAIL_BACKEND`/SMTP settings in `.env` |
| Maps | Leaflet + OpenStreetMap (permanent, no key ever needed) | — |
| WhatsApp | `wa.me` deep links (permanent, no key ever needed) | — |

## Recurring/maintenance commands

```bash
python manage.py check_saved_search_alerts   # emails users about new matches for their saved searches
python manage.py expire_listings             # expires listings past expires_at, clears stale featured flags
```
Schedule both via cron/Task Scheduler in production (e.g. daily).

## Admin

- `/admin/` — Django admin, customized with bulk actions: approve/reject listings, mark verified, feature/unfeature, approve/reject identity verification, resolve/dismiss reports.
- `/dashboard/` — staff-only stats overview (users, listings, revenue, leads, reports).

## Tests

```bash
python manage.py test
```

## Out of scope

Section 13 of the spec ("Future Mobile App") is an explicitly-future native iOS/Android app and is not part of this Django build.
# real-estate
