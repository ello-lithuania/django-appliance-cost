"""Electricity use and cost, worked out in decimals."""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.conf import settings

DAYS = {"day": Decimal(1), "week": Decimal(7), "month": Decimal(365) / 12, "year": Decimal(365)}


def number(value):
    """A decimal of zero or more. A string may have a comma."""
    try:
        result = Decimal(str(value).strip().replace(",", "."))
    except InvalidOperation:
        raise ValueError(f"not a number: {value!r}") from None
    if not result.is_finite() or result < 0:
        raise ValueError("values must be zero or more")
    return result


def kwh(watts, hours_a_day, period="year"):
    """Kilowatt-hours used in a day, week, month or year."""
    hours = number(hours_a_day)
    if hours > 24:
        raise ValueError("a day has 24 hours")
    if period not in DAYS:
        raise ValueError(f"unknown period: {period!r}")
    return number(watts) * hours * DAYS[period] / 1000


def cost(energy, price=None):
    """Cost of the energy, rounded to cents. The default price is settings.ELECTRICITY_PRICE."""
    if price is None:
        price = getattr(settings, "ELECTRICITY_PRICE", None)
        if price is None:
            raise ValueError("give a price or set ELECTRICITY_PRICE")
    return (number(energy) * number(price)).quantize(Decimal("0.01"), ROUND_HALF_UP)
