from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from . import calc


class ApplianceMixin(models.Model):
    """Adds power and daily hours to a product or appliance model."""

    watts = models.DecimalField(_("power, W"), max_digits=9, decimal_places=2, validators=[MinValueValidator(0)])
    hours_a_day = models.DecimalField(
        _("hours a day"), max_digits=4, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(24)]
    )

    class Meta:
        abstract = True

    @property
    def kwh_a_year(self):
        return calc.kwh(self.watts, self.hours_a_day)

    def running_cost(self, period="year", price=None):
        return calc.cost(calc.kwh(self.watts, self.hours_a_day, period), price)
