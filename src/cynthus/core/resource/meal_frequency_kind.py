"""Meal Frequency Kind resource model class for the Cynthus project"""

from enum import Enum


class MealFrequencyKind(str, Enum):
    """The kind of a meal frequency: predefined slots or custom ones"""

    BREAKFAST_ONLY: str = 'breakfast_only'
    LUNCH_ONLY: str = 'lunch_only'
    ONE_A_DAY: str = 'one_a_day'
    TWO_A_DAY: str = 'two_a_day'
    BREAKFAST_AND_DINNER: str = 'breakfast_and_dinner'
    THREE_A_DAY: str = 'three_a_day'
    THREE_AND_SNACKS: str = 'three_and_snacks'
    CUSTOM: str = 'custom'
