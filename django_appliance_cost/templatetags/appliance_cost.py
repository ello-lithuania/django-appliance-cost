from django import template

from .. import calc

register = template.Library()


@register.filter
def kwh_a_year(watts, hours_a_day):
    """{{ product.watts|kwh_a_year:8 }}"""
    try:
        return calc.kwh(watts, hours_a_day)
    except ValueError:
        return ""


@register.filter
def energy_cost(kwh, price=None):
    """{{ label_kwh|energy_cost }} or {{ label_kwh|energy_cost:"0.25" }}"""
    try:
        return calc.cost(kwh, price)
    except ValueError:
        return ""


@register.simple_tag
def running_cost(watts, hours_a_day, period="year", price=None):
    """{% running_cost 60 8 period="month" %}"""
    try:
        return calc.cost(calc.kwh(watts, hours_a_day, period), price)
    except ValueError:
        return ""
