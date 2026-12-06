"""Plan Duration Kind resource model class for the Cynthus project"""

from enum import Enum


class PlanDurationKind(str, Enum):
    """The kind of a meal plan duration; week, month and year are standard, custom is advanced"""

    WEEK: str = 'week'
    MONTH: str = 'month'
    YEAR: str = 'year'
    CUSTOM: str = 'custom'
