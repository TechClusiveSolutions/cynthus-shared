"""Plan Cadence resource model class for the Cynthus project"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from enum import Enum

from .invalid_plan_cadence import InvalidPlanCadence
from .meal_plan_feature import MealPlanFeature


def _add_months(start: date, months: int) -> date:
    """The inclusive end of a period of ``months`` months from ``start``

    The period ends the day before the same day ``months`` later; when that day does not exist, it ends on the last day
    of that month (31 January ends 28 or 29 February).
    """

    total = start.month - 1 + months
    year, month = start.year + total // 12, total % 12 + 1
    if year > date.max.year:
        # The day after the period is in year 10000; only 10000-01-01 leaves the period ending on date.max
        if year == date.max.year + 1 and month == 1 and start.day == 1:
            return date.max

        raise OverflowError('the period ends after the last supported date')

    last_day = calendar.monthrange(year, month)[1]

    if start.day > last_day:
        return date(year, month, last_day)

    return date(year, month, start.day) - timedelta(days=1)


class PlanCadence(str, Enum):
    """How often a meal plan cycles; daily, weekly and yearly are standard, custom is advanced"""

    DAILY: str = 'daily'
    WEEKLY: str = 'weekly'
    YEARLY: str = 'yearly'
    CUSTOM: str = 'custom'

    @property
    def is_advanced(self) -> bool:
        """True for a custom cadence, which the subscription level controls"""

        return self is PlanCadence.CUSTOM

    @property
    def required_feature(self) -> MealPlanFeature | None:
        return MealPlanFeature.CUSTOM_CADENCE if self.is_advanced else None

    def cycles(self, start: date, end: date) -> int | None:
        """
            The number of cycles that begin from ``start`` to ``end``, both included; None for a custom cadence

            Weeks are counted in sevens from ``start``. Years are counted by the anniversaries of ``start``, itself the
            first; the anniversary of 29 February is 28 February in a year with no 29 February.
        """

        if end < start:
            raise InvalidPlanCadence('the plan ends before it starts')

        days = (end - start).days + 1

        if self is PlanCadence.DAILY:
            return days

        if self is PlanCadence.WEEKLY:
            return (days + 6) // 7

        if self is PlanCadence.YEARLY:
            last_day = calendar.monthrange(end.year, start.month)[1]
            anniversary = date(end.year, start.month, min(start.day, last_day))

            return end.year - start.year + (1 if anniversary <= end else 0)

        return None
