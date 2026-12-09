"""InvalidScheduleDays error class for the Cynthus project"""


class InvalidScheduleDays(ValueError):
    """Raised for the days of a meal schedule that break their rules; a ValueError, so pydantic reports it"""
