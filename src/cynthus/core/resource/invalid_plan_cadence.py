"""InvalidPlanCadence error class for the Cynthus project"""


class InvalidPlanCadence(ValueError):
    """Raised for a meal plan period or cadence that breaks its rules; a ValueError, so pydantic reports it"""
