"""Recurrence Kind resource model class for the Cynthus project"""

from enum import Enum


class RecurrenceKind(str, Enum):
    """Whether a meal plan repeats"""

    NONE: str = 'none'
    REPEAT: str = 'repeat'
