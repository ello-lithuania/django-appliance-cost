from decimal import Decimal

from django.core.exceptions import ValidationError
from django.template import Context, Template
from django.test import SimpleTestCase, override_settings

from django_appliance_cost import calc
from django_appliance_cost.models import ApplianceMixin


class Fridge(ApplianceMixin):
    class Meta:
        app_label = "tests"


def render(text, **context):
    return Template("{% load appliance_cost %}" + text).render(Context(context))


class CalcTest(SimpleTestCase):
    def test_kwh(self):
        self.assertEqual(calc.kwh(60, 8), Decimal("175.2"))
        self.assertEqual(calc.kwh("60", "0,5", "day"), Decimal("0.03"))
        self.assertEqual(calc.kwh(1000, 1, "week"), 7)
        self.assertAlmostEqual(calc.kwh(1000, 12, "month"), 365)

    def test_cost_rounds_half_up(self):
        self.assertEqual(calc.cost("175.2", "0.25"), Decimal("43.80"))
        self.assertEqual(calc.cost("0.1", "0.05"), Decimal("0.01"))

    def test_bad_values(self):
        for call in [
            lambda: calc.kwh(60, 25), lambda: calc.kwh(-1, 1), lambda: calc.kwh("x", 1), lambda: calc.kwh("nan", 1),
            lambda: calc.kwh(1, 1, "decade"), lambda: calc.cost(1),
        ]:
            self.assertRaises(ValueError, call)


class TemplateTest(SimpleTestCase):
    @override_settings(ELECTRICITY_PRICE="0.25")
    def test_price_from_settings(self):
        self.assertEqual(render("{{ w|kwh_a_year:8|floatformat }}", w=60), "175.2")
        self.assertEqual(render("{{ w|kwh_a_year:8|energy_cost }}", w=60), "43.80")
        self.assertEqual(render("{% running_cost w 8 %}", w=60), "43.80")
        self.assertEqual(render("{% running_cost w 8 period='day' %}", w=1000), "2.00")

    def test_price_in_template(self):
        self.assertEqual(render("{{ 300|energy_cost:'0.2' }}|{% running_cost 60 8 price=0.25 %}"), "60.00|43.80")

    def test_nothing_without_data_or_price(self):
        self.assertEqual(render("[{% running_cost 60 8 %}{{ none|kwh_a_year:8 }}{{ 300|energy_cost }}]"), "[]")


class MixinTest(SimpleTestCase):
    def test_mixin(self):
        fridge = Fridge(watts=Decimal(60), hours_a_day=Decimal(8))
        self.assertEqual(fridge.kwh_a_year, Decimal("175.2"))
        self.assertEqual(fridge.running_cost(price="0.25"), Decimal("43.80"))
        fridge.clean_fields()

    def test_day_has_24_hours(self):
        with self.assertRaises(ValidationError):
            Fridge(watts=60, hours_a_day=25).clean_fields()
