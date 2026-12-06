"""Week Start user setting class for the Cynthus project"""

from enum import Enum


class WeekStart(str, Enum):
    """The day a user's week starts on; a weekly meal plan starts on it"""

    SUNDAY: str = 'sunday'
    MONDAY: str = 'monday'

    @property
    def weekday(self) -> int:
        """The Python weekday of the day (``date.weekday()``: Monday is 0, Sunday is 6)"""

        return 6 if self is WeekStart.SUNDAY else 0
