"""Meal Plan Feature resource model class for the Cynthus project"""

from enum import Enum


class MealPlanFeature(str, Enum):
    """An advanced meal plan feature that the subscription level controls (cynthus#95)"""

    CUSTOM_DURATION: str = 'custom_duration'
    CUSTOM_INTERVAL: str = 'custom_interval'
