"""Yearly Date resource model class for the Cynthus project"""

from __future__ import annotations

import calendar

from pydantic import BaseModel, ConfigDict, StrictInt, model_validator

from .invalid_schedule_days import InvalidScheduleDays

# Any leap year, so that 29 February is a date
LEAP_YEAR = 2000


class YearlyDate(BaseModel):
    """A day that comes back each year: a month and a day of that month, 29 February included"""

    model_config = ConfigDict(frozen=True)

    month: StrictInt
    day: StrictInt

    @model_validator(mode='after')
    def _check_date(self) -> YearlyDate:
        if not 1 <= self.month <= 12:
            raise InvalidScheduleDays('a month is 1 to 12')

        if not 1 <= self.day <= calendar.monthrange(LEAP_YEAR, self.month)[1]:
            raise InvalidScheduleDays('the day does not exist in that month')

        return self
