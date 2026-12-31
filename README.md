# Appliance running cost for Django

Template filters, a tag and a model mixin that show the electricity use and running cost of appliances.

Documentation: <https://buiciai.lt/django-appliance-cost/>

Tests run on Django 4.2, 5.2, 6.0 and 6.1.

## Install

```sh
pip install git+https://github.com/ello-lithuania/django-appliance-cost.git
```

Add `"django_appliance_cost"` to `INSTALLED_APPS`.

Set your price of 1 kWh in the settings, or pass it in the template. The package has no price of its own.

```python
ELECTRICITY_PRICE = "0.25"
```

## Templates

```django
{% load appliance_cost %}
{{ product.watts|kwh_a_year:8|floatformat }} kWh a year
{% running_cost product.watts 8 %} EUR a year
{% running_cost product.watts 8 period="month" price="0.20" %} EUR a month
{{ 300|energy_cost }} EUR for the 300 kWh on the energy label
```

A 60 W appliance used 8 hours a day takes 175.2 kWh a year, which costs 43.80 at 0.25. The period is `day`, `week`, `month` or `year`. A tag or filter prints nothing if a value is missing or there is no price.

## Model mixin

```python
from django_appliance_cost.models import ApplianceMixin

class Product(ApplianceMixin):
    name = models.CharField(max_length=100)
```

This adds the `watts` and `hours_a_day` fields (run `makemigrations`), the `kwh_a_year` property and the `running_cost(period="year", price=None)` method.

## Good to know

Amounts are `Decimal`, rounded half up to cents. A year is 365 equal days and a month is one twelfth of it. Fridges, irons and heaters switch on and off, so for them the figure on the energy label is better than rated power times hours.

## Author

Made for the Lithuanian home goods shop [buiciai.lt](https://buiciai.lt/), written with the help of AI (Claude).

## License

MIT
