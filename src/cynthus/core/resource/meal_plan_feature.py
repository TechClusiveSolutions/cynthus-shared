"""Meal Plan Feature resource model class for the Cynthus project"""

from enum import Enum


class MealPlanFeature(str, Enum):
    """An advanced meal plan feature that the subscription level controls (cynthus#95)"""

    CUSTOM_CADENCE: str = 'custom_cadence'
    CUSTOM_SCHEDULE: str = 'custom_schedule'
    EXTENDED_SPAN: str = 'extended_span'
