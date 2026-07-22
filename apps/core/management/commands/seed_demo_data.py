from datetime import timedelta
from itertools import cycle

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import User
from apps.listings.models import Amenity, Property, PropertyType
from apps.locations.models import City, Country, Neighborhood, State
from apps.pages.models import FAQItem
from apps.payments.models import ListingPackage, SubscriptionPlan


class Command(BaseCommand):
    help = "Seeds demo locations, property types, amenities, packages, plans, users, and sample listings."

    def handle(self, *args, **options):
        self.seed_locations()
        self.seed_property_types()
        self.seed_amenities()
        self.seed_packages()
        self.seed_plans()
        self.seed_faq()
        self.seed_users_and_properties()
        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))

    def seed_locations(self):
        usa, _ = Country.objects.get_or_create(name='United States', slug='united-states')
        self.locations = {}
        data = {
            'California': ['Los Angeles', 'San Francisco'],
            'Texas': ['Austin', 'Houston'],
            'New York': ['New York City'],
        }
        for state_name, cities in data.items():
            state, _ = State.objects.get_or_create(country=usa, name=state_name, slug=slugify(state_name))
            for city_name in cities:
                city, _ = City.objects.get_or_create(state=state, name=city_name, slug=slugify(city_name))
                Neighborhood.objects.get_or_create(city=city, name='Downtown', slug='downtown')
                self.locations[city_name] = city
        self.stdout.write("Locations seeded.")

    def seed_property_types(self):
        types = [
            ('House', PropertyType.Group.RESIDENTIAL),
            ('Apartment', PropertyType.Group.RESIDENTIAL),
            ('Villa', PropertyType.Group.RESIDENTIAL),
            ('Land Plot', PropertyType.Group.LAND),
            ('Office Space', PropertyType.Group.COMMERCIAL),
            ('Retail Shop', PropertyType.Group.COMMERCIAL),
            ('New Development Project', PropertyType.Group.DEVELOPMENT),
        ]
        for name, group in types:
            PropertyType.objects.get_or_create(name=name, slug=slugify(name), defaults={'group': group})
        self.stdout.write("Property types seeded.")

    def seed_amenities(self):
        for name, icon in [('WiFi', 'bi-wifi'), ('Parking', 'bi-p-square'), ('Swimming Pool', 'bi-water'),
                            ('Gym', 'bi-bicycle'), ('24/7 Security', 'bi-shield-lock'),
                            ('Air Conditioning', 'bi-snow'), ('Balcony', 'bi-building'), ('Garden', 'bi-flower1')]:
            Amenity.objects.get_or_create(name=name, defaults={'icon': icon})
        self.stdout.write("Amenities seeded.")

    def seed_packages(self):
        packages = [
            ('Free Listing', ListingPackage.Tier.FREE, 0, 30, 5, False, False, False),
            ('Featured Listing', ListingPackage.Tier.FEATURED, 29, 45, 10, True, False, True),
            ('Premium Listing', ListingPackage.Tier.PREMIUM, 59, 60, 20, True, True, True),
        ]
        for name, tier, price, duration, photos, featured, homepage, priority in packages:
            ListingPackage.objects.get_or_create(tier=tier, defaults={
                'name': name, 'price': price, 'duration_days': duration, 'max_photos': photos,
                'is_featured_placement': featured, 'homepage_promotion': homepage,
                'priority_search_placement': priority,
                'description': f'{name} package.',
            })
        self.stdout.write("Listing packages seeded.")

    def seed_plans(self):
        plans = [
            ('Agent Starter', 49, 10, 0),
            ('Agent Pro', 99, 30, 10),
        ]
        for name, price, max_listings, discount in plans:
            SubscriptionPlan.objects.get_or_create(name=name, defaults={
                'monthly_price': price, 'max_active_listings': max_listings,
                'discounted_featured_pct': discount, 'description': f'{name} subscription plan.',
            })
        self.stdout.write("Subscription plans seeded.")

    def seed_faq(self):
        faqs = [
            ("How do I list a property?", "Create an account, click 'List Your Property', and follow the "
                                           "step-by-step wizard. Your listing is reviewed before it goes live."),
            ("Is listing free?", "Yes, a Free Listing package is available. Featured and Premium packages offer "
                                  "more visibility for a fee — see our Pricing page."),
            ("How does verification work?", "We verify email and phone for every account, and offer optional "
                                             "identity/document verification for owners, agents, and developers."),
            ("How do I contact a property owner?", "Use the Call, WhatsApp, or Message options on any property "
                                                    "detail page."),
        ]
        for question, answer in faqs:
            FAQItem.objects.get_or_create(question=question, defaults={'answer': answer})
        self.stdout.write("FAQ seeded.")

    def seed_users_and_properties(self):
        demo_users = [
            ('demo_owner', 'owner@example.com', User.Role.OWNER, {'is_email_verified': True}),
            ('demo_agent', 'agent@example.com', User.Role.AGENT, {
                'is_email_verified': True,
                'is_identity_verified': True,
            }),
            ('demo_seeker', 'seeker@example.com', User.Role.SEEKER, {'is_email_verified': True}),
            ('demo_investor', 'investor@example.com', User.Role.OWNER, {'is_email_verified': True}),
        ]

        created_users = []
        for username, email, role, extra_fields in demo_users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'role': role, **extra_fields},
            )
            if created:
                user.set_password('demopass123')
                for field, value in extra_fields.items():
                    setattr(user, field, value)
                user.save()
            created_users.append(user)

        owner, agent, seeker, investor = created_users

        agent.profile.company_name = 'Skyline Realty'
        agent.profile.public_slug = 'skyline-realty'
        agent.profile.whatsapp_number = '15551234567'
        agent.profile.save()

        la = self.locations['Los Angeles']
        sf = self.locations['San Francisco']
        austin = self.locations['Austin']
        houston = self.locations['Houston']
        nyc = self.locations['New York City']

        property_types = {
            'house': PropertyType.objects.get(name='House'),
            'apartment': PropertyType.objects.get(name='Apartment'),
            'villa': PropertyType.objects.get(name='Villa'),
            'land': PropertyType.objects.get(name='Land Plot'),
            'office': PropertyType.objects.get(name='Office Space'),
            'retail': PropertyType.objects.get(name='Retail Shop'),
            'development': PropertyType.objects.get(name='New Development Project'),
        }

        amenities = list(Amenity.objects.all())
        city_cycle = cycle([la, sf, austin, houston, nyc])
        owner_cycle = cycle([owner, agent, investor, owner, agent, investor])
        type_cycle = cycle([
            ('house', Property.ListingType.SALE),
            ('apartment', Property.ListingType.RENT),
            ('villa', Property.ListingType.SALE),
            ('land', Property.ListingType.SALE),
            ('office', Property.ListingType.RENT),
            ('retail', Property.ListingType.RENT),
            ('development', Property.ListingType.SALE),
        ])
        feature_positions = {0, 4, 9, 14, 19, 24, 29, 34, 39, 44}
        verified_positions = {1, 3, 6, 8, 11, 13, 16, 18, 21, 23, 26, 28, 31, 33, 36, 38, 41, 43, 46, 48}

        now = timezone.now()
        seeded_count = 0
        for index in range(1, 51):
            city = next(city_cycle)
            owner_obj = next(owner_cycle)
            type_key, listing_type = next(type_cycle)
            property_type = property_types[type_key]
            is_featured = (index - 1) in feature_positions
            is_verified = (index - 1) in verified_positions

            if property_type.group == PropertyType.Group.LAND:
                bedrooms = None
                bathrooms = None
                property_size = None
                land_size = 1200 + (index * 275)
                base_price = 90000 + (index * 12000)
            elif property_type.group == PropertyType.Group.COMMERCIAL:
                bedrooms = None
                bathrooms = 1 if index % 2 else 2
                property_size = 85 + (index * 6)
                land_size = None
                base_price = 3200 + (index * 180)
            elif property_type.group == PropertyType.Group.DEVELOPMENT:
                bedrooms = 2 + (index % 2)
                bathrooms = 2 + (index % 2)
                property_size = 95 + (index * 4)
                land_size = None
                base_price = 180000 + (index * 15000)
            else:
                bedrooms = 1 + (index % 4)
                bathrooms = 1 + (index % 3 == 0)
                property_size = 48 + (index * 5)
                land_size = None
                base_price = 140000 + (index * 18000)

            title = f"Demo {property_type.name} {index:02d} in {city.name}"
            slug_value = slugify(title)
            description = (
                f"Demo listing {index} for testing search, filters, and admin workflows. "
                f"Located in {city.name}, this {property_type.name.lower()} is ready for review."
            )

            prop, created = Property.objects.get_or_create(
                slug=slug_value,
                defaults={
                    'owner': owner_obj,
                    'title': title,
                    'description': description,
                    'listing_type': listing_type,
                    'property_type': property_type,
                    'status': Property.Status.PUBLISHED,
                    'price': base_price,
                    'country': city.state.country,
                    'state': city.state,
                    'city': city,
                    'address': f'{100 + index} Demo Street',
                    'latitude': round(34.0 + (index * 0.01), 6),
                    'longitude': round(-118.0 - (index * 0.01), 6),
                    'bedrooms': bedrooms,
                    'bathrooms': bathrooms,
                    'property_size': property_size,
                    'land_size': land_size,
                    'furnished': Property.Furnished.NA,
                    'is_verified_property': is_verified,
                    'is_featured': is_featured,
                    'featured_until': now + timedelta(days=45) if is_featured else None,
                    'published_at': now - timedelta(days=index % 12),
                    'expires_at': now + timedelta(days=60),
                    'views_count': index * 7,
                },
            )

            if not created:
                continue

            amenity_slice = [
                amenities[(index + offset) % len(amenities)]
                for offset in range(3)
            ] if amenities else []
            if amenity_slice:
                prop.amenities.set(amenity_slice)
            seeded_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seeded 4 demo users and {seeded_count} demo properties (password: demopass123)."
        ))
