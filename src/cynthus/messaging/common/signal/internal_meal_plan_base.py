"""Internal Meal Plan Signal Base class for the Cynthus project"""

from .internal_meal_base import InternalMealSignalBase


class InternalMealPlanSignalBase(InternalMealSignalBase, abstract=True):
    """Intermediate base for all internal meal plan signals. Sets the aggregate component."""

    aggregate = 'plan'
