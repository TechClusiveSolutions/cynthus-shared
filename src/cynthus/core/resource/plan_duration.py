"""Plan Duration resource model class for the Cynthus project"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

from pydantic import BaseModel, ConfigDict, StrictInt, model_validator

from .invalid_plan_duration import InvalidPlanDuration
from .meal_plan_feature import MealPlanFeature
from .plan_duration_kind import PlanDurationKind

MIN_CUSTOM_DAYS = 1
MAX_CUSTOM_DAYS = 366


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


class PlanDuration(BaseModel):
    """How long a meal plan lasts: a week, a month, a year, or a custom number of days (advanced)"""

    model_config = ConfigDict(frozen=True)

    kind: PlanDurationKind
    days: StrictInt | None = None

    @model_validator(mode='after')
    def _check_days(self) -> PlanDuration:
        if self.kind is PlanDurationKind.CUSTOM:
            if self.days is None:
                raise InvalidPlanDuration('a custom duration needs days')

            if not MIN_CUSTOM_DAYS <= self.days <= MAX_CUSTOM_DAYS:
                raise InvalidPlanDuration(f'a custom duration is {MIN_CUSTOM_DAYS} to {MAX_CUSTOM_DAYS} days')
        elif self.days is not None:
            raise InvalidPlanDuration(f'a {self.kind.value} duration takes no days')

        return self

    @property
    def is_advanced(self) -> bool:
        """True for a custom duration, which the subscription level controls"""

        return self.kind is PlanDurationKind.CUSTOM

    @property
    def required_feature(self) -> MealPlanFeature | None:
        return MealPlanFeature.CUSTOM_DURATION if self.is_advanced else None

    def end_date(self, start: date) -> date:
        """The last day of a plan that starts on ``start`` (inclusive); a plan that would pass the last supported date is refused"""

        try:
            return self._end_date(start)
        except (OverflowError, ValueError) as error:
            raise InvalidPlanDuration('the plan would end after the last supported date') from error

    def _end_date(self, start: date) -> date:
        if self.kind is PlanDurationKind.WEEK:
            return start + timedelta(days=6)

        if self.kind is PlanDurationKind.MONTH:
            return _add_months(start, 1)

        if self.kind is PlanDurationKind.YEAR:
            return _add_months(start, 12)

        return start + timedelta(days=self.days - 1)
