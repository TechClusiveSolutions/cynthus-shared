"""Public Meal Schedule Signal Base class for the Cynthus project"""

from .public_meal_base import PublicMealSignalBase


class PublicMealScheduleSignalBase(PublicMealSignalBase, abstract=True):
    """Intermediate base for all public meal schedule signals. Sets the aggregate component."""

    aggregate = 'schedule'
