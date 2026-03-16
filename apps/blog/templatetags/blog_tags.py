from django import template
from django.utils.text import slugify

register = template.Library()

@register.filter
def first_letter(value):
    """
    Returns the first letter of the value.
    usage: {{ value|first_letter }}
    """
    if value:
        return str(value)[0]
    return ''

@register.filter 
def initial_avatar(username):
    """
    Returns an avatar URL for ui-avatars.com based on username
    usage: {{ username|initial_avatar }}
    """
    if not username:
       return "https://ui-avatars.com/api/?name=User&background=111&color=fff"
    return f"https://ui-avatars.com/api/?name={username}&background=111&color=fff"
