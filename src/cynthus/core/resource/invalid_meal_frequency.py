"""InvalidMealFrequency error class for the Cynthus project"""


class InvalidMealFrequency(ValueError):
    """Raised for a meal frequency that breaks its rules; a ValueError, so pydantic reports it"""
