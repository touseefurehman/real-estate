import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

from django.contrib.auth import get_user_model
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from django.utils.text import slugify

from apps.locations.models import City, Country, Neighborhood, State

from .models import Amenity, Property, PropertyType

CSV_FIELDS = [
    'slug',
    'owner_username',
    'title',
    'description',
    'listing_type',
    'property_type_slug',
    'property_type_name',
    'property_type_group',
    'status',
    'price',
    'country',
    'state',
    'city',
    'neighborhood',
    'address',
    'latitude',
    'longitude',
    'bedrooms',
    'bathrooms',
    'property_size',
    'land_size',
    'furnished',
    'amenities',
    'is_verified_property',
    'is_featured',
    'views_count',
    'published_at',
    'expires_at',
    'featured_until',
]


def _clean(value):
    if value is None:
        return ''
    return str(value).strip()


def _parse_bool(value):
    value = _clean(value).lower()
    return value in {'1', 'true', 'yes', 'y', 'on'}


def _parse_decimal(value):
    value = _clean(value)
    if not value:
        return None
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal value: {value}") from exc


def _parse_int(value):
    value = _clean(value)
    if not value:
        return None
    return int(value)


def _parse_datetime(value):
    value = _clean(value)
    if not value:
        return None
    parsed = parse_datetime(value)
    if parsed is None:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return parsed


def _find_by_slug_or_name(model, *, slug_value='', name_value='', slug_field='slug', name_field='name'):
    slug_value = _clean(slug_value)
    name_value = _clean(name_value)

    queryset = model.objects.all()
    if slug_value:
        instance = queryset.filter(**{f'{slug_field}__iexact': slug_value}).first()
        if instance:
            return instance
    if name_value:
        instance = queryset.filter(**{f'{name_field}__iexact': name_value}).first()
        if instance:
            return instance
    return None


def resolve_owner(username, default_username='csv_demo_owner'):
    User = get_user_model()
    candidate = _clean(username) or default_username
    user = User.objects.filter(username__iexact=candidate).first()
    if user:
        return user

    return User.objects.create_user(
        username=candidate,
        password='changeme123',
        role=User.Role.OWNER,
        is_email_verified=True,
    )


def resolve_property_type(row):
    slug_value = _clean(row.get('property_type_slug'))
    name_value = _clean(row.get('property_type_name')) or slug_value.replace('-', ' ').title()
    group_value = _clean(row.get('property_type_group')) or PropertyType.Group.RESIDENTIAL

    existing = _find_by_slug_or_name(
        PropertyType,
        slug_value=slug_value,
        name_value=name_value,
    )
    if existing:
        return existing

    return PropertyType.objects.create(
        name=name_value,
        slug=slug_value or slugify(name_value),
        group=group_value,
    )


def resolve_country(row):
    name_value = _clean(row.get('country'))
    slug_value = _clean(row.get('country_slug')) or slugify(name_value)
    existing = _find_by_slug_or_name(Country, slug_value=slug_value, name_value=name_value)
    if existing:
        return existing
    return Country.objects.create(name=name_value, slug=slug_value)


def resolve_state(row, country):
    name_value = _clean(row.get('state'))
    slug_value = _clean(row.get('state_slug')) or slugify(name_value)
    existing = State.objects.filter(country=country, slug__iexact=slug_value).first()
    if existing:
        return existing
    existing = State.objects.filter(country=country, name__iexact=name_value).first()
    if existing:
        return existing
    return State.objects.create(country=country, name=name_value, slug=slug_value)


def resolve_city(row, state):
    name_value = _clean(row.get('city'))
    slug_value = _clean(row.get('city_slug')) or slugify(name_value)
    existing = City.objects.filter(state=state, slug__iexact=slug_value).first()
    if existing:
        return existing
    existing = City.objects.filter(state=state, name__iexact=name_value).first()
    if existing:
        return existing
    return City.objects.create(state=state, name=name_value, slug=slug_value)


def resolve_neighborhood(row, city):
    name_value = _clean(row.get('neighborhood'))
    if not name_value:
        return None
    slug_value = _clean(row.get('neighborhood_slug')) or slugify(name_value)
    existing = Neighborhood.objects.filter(city=city, slug__iexact=slug_value).first()
    if existing:
        return existing
    existing = Neighborhood.objects.filter(city=city, name__iexact=name_value).first()
    if existing:
        return existing
    return Neighborhood.objects.create(city=city, name=name_value, slug=slug_value)


def resolve_amenities(raw_value):
    names = [item.strip() for item in _clean(raw_value).split(',') if item.strip()]
    amenities = []
    for name in names:
        amenity, _ = Amenity.objects.get_or_create(name=name)
        amenities.append(amenity)
    return amenities


def property_to_row(property_obj):
    amenities = ', '.join(property_obj.amenities.values_list('name', flat=True))
    return {
        'slug': property_obj.slug,
        'owner_username': property_obj.owner.username,
        'title': property_obj.title,
        'description': property_obj.description,
        'listing_type': property_obj.listing_type,
        'property_type_slug': property_obj.property_type.slug,
        'property_type_name': property_obj.property_type.name,
        'property_type_group': property_obj.property_type.group,
        'status': property_obj.status,
        'price': property_obj.price,
        'country': property_obj.country.name,
        'state': property_obj.state.name,
        'city': property_obj.city.name,
        'neighborhood': property_obj.neighborhood.name if property_obj.neighborhood else '',
        'address': property_obj.address,
        'latitude': property_obj.latitude if property_obj.latitude is not None else '',
        'longitude': property_obj.longitude if property_obj.longitude is not None else '',
        'bedrooms': property_obj.bedrooms if property_obj.bedrooms is not None else '',
        'bathrooms': property_obj.bathrooms if property_obj.bathrooms is not None else '',
        'property_size': property_obj.property_size if property_obj.property_size is not None else '',
        'land_size': property_obj.land_size if property_obj.land_size is not None else '',
        'furnished': property_obj.furnished,
        'amenities': amenities,
        'is_verified_property': 'yes' if property_obj.is_verified_property else 'no',
        'is_featured': 'yes' if property_obj.is_featured else 'no',
        'views_count': property_obj.views_count,
        'published_at': property_obj.published_at.isoformat() if property_obj.published_at else '',
        'expires_at': property_obj.expires_at.isoformat() if property_obj.expires_at else '',
        'featured_until': property_obj.featured_until.isoformat() if property_obj.featured_until else '',
    }


def write_properties_csv(properties, writer):
    writer.writerow(CSV_FIELDS)
    for property_obj in properties:
        row = property_to_row(property_obj)
        writer.writerow([row[field] for field in CSV_FIELDS])


def import_property_row(row, *, default_owner_username='csv_demo_owner'):
    owner = resolve_owner(row.get('owner_username'), default_username=default_owner_username)
    property_type = resolve_property_type(row)
    country = resolve_country(row)
    state = resolve_state(row, country)
    city = resolve_city(row, state)
    neighborhood = resolve_neighborhood(row, city)

    slug_value = _clean(row.get('slug'))
    existing = Property.objects.filter(slug__iexact=slug_value).first() if slug_value else None

    data = {
        'owner': owner,
        'title': _clean(row.get('title')),
        'description': _clean(row.get('description')),
        'listing_type': _clean(row.get('listing_type')) or Property.ListingType.SALE,
        'property_type': property_type,
        'status': _clean(row.get('status')) or Property.Status.DRAFT,
        'price': _parse_decimal(row.get('price')) or Decimal('0'),
        'country': country,
        'state': state,
        'city': city,
        'neighborhood': neighborhood,
        'address': _clean(row.get('address')),
        'latitude': _parse_decimal(row.get('latitude')),
        'longitude': _parse_decimal(row.get('longitude')),
        'bedrooms': _parse_int(row.get('bedrooms')),
        'bathrooms': _parse_int(row.get('bathrooms')),
        'property_size': _parse_decimal(row.get('property_size')),
        'land_size': _parse_decimal(row.get('land_size')),
        'furnished': _clean(row.get('furnished')) or Property.Furnished.NA,
        'is_verified_property': _parse_bool(row.get('is_verified_property')),
        'is_featured': _parse_bool(row.get('is_featured')),
        'views_count': _parse_int(row.get('views_count')) or 0,
        'published_at': _parse_datetime(row.get('published_at')),
        'expires_at': _parse_datetime(row.get('expires_at')),
        'featured_until': _parse_datetime(row.get('featured_until')),
    }

    if data['status'] == Property.Status.PUBLISHED:
        data['published_at'] = data['published_at'] or timezone.now()
        data['expires_at'] = data['expires_at'] or (data['published_at'] + timedelta(days=60))

    if data['is_featured'] and data['featured_until'] is None:
        data['featured_until'] = data['expires_at'] or (timezone.now() + timedelta(days=30))

    if existing:
        for field, value in data.items():
            setattr(existing, field, value)
        if slug_value:
            existing.slug = slug_value
        existing.save()
        prop = existing
        created = False
    else:
        create_kwargs = dict(data)
        if slug_value:
            create_kwargs['slug'] = slug_value
        prop = Property.objects.create(**create_kwargs)
        created = True

    prop.amenities.set(resolve_amenities(row.get('amenities')))
    return prop, created


def import_properties_from_csv(reader, *, default_owner_username='csv_demo_owner'):
    created_count = 0
    updated_count = 0
    imported_titles = []

    for line_number, row in enumerate(reader, start=2):
        if not any((value or '').strip() for value in row.values()):
            continue

        prop, created = import_property_row(row, default_owner_username=default_owner_username)
        imported_titles.append(prop.title)
        if created:
            created_count += 1
        else:
            updated_count += 1

    return {
        'created': created_count,
        'updated': updated_count,
        'titles': imported_titles,
    }
