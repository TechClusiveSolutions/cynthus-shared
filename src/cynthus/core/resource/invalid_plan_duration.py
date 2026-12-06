"""InvalidPlanDuration error class for the Cynthus project"""


class InvalidPlanDuration(ValueError):
    """Raised for a meal plan duration that breaks its rules; a ValueError, so pydantic reports it"""
