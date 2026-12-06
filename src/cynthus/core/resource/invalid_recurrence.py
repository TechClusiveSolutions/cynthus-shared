"""InvalidRecurrence error class for the Cynthus project"""


class InvalidRecurrence(ValueError):
    """Raised for a meal plan recurrence that breaks its rules; a ValueError, so pydantic reports it"""
