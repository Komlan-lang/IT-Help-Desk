from django import template
from django.core.exceptions import ObjectDoesNotExist

register = template.Library()

COLORS = [
    'bg-primary text-white',
    'bg-success text-white',
    'bg-danger text-white',
    'bg-info text-dark',
    'bg-warning text-dark',
    'bg-secondary text-white',
]


@register.filter
def initials(user):
    first = (user.first_name or '').strip()
    last = (user.last_name or '').strip()
    if first and last:
        return (first[0] + last[0]).upper()
    if first:
        return first[:2].upper()
    return user.username[:2].upper()


@register.filter
def avatar_color(user):
    return COLORS[user.pk % len(COLORS)]


@register.filter
def photo_url(user):
    try:
        photo = user.profile.photo
    except ObjectDoesNotExist:
        return ''
    return photo.url if photo else ''