"""Schedule Days resource model class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, StrictInt, field_validator

from .invalid_schedule_days import InvalidScheduleDays
from .plan_cadence import PlanCadence
from .yearly_date import YearlyDate

MAX_RULE_LENGTH = 200


class ScheduleDays(BaseModel):
    """
        The days a meal schedule happens on, read against the cadence of its plan

        ``weekdays`` run from 0 (Monday) to 6 (Sunday), ``yearly_dates`` are days of each year and ``rule`` is the text of
        a custom cadence. ``validate_for(cadence)`` checks that the right ones are filled.
    """

    model_config = ConfigDict(frozen=True)

    weekdays: tuple[StrictInt, ...] = ()
    yearly_dates: tuple[YearlyDate, ...] = ()
    rule: str | None = None

    @field_validator('weekdays')
    @classmethod
    def _check_weekdays(cls, value: tuple[int, ...]) -> tuple[int, ...]:
        if any(not 0 <= day <= 6 for day in value):
            raise InvalidScheduleDays('a weekday is 0 (Monday) to 6 (Sunday)')

        if len(set(value)) != len(value):
            raise InvalidScheduleDays('a weekday is listed once')

        return tuple(sorted(value))

    @field_validator('yearly_dates')
    @classmethod
    def _check_yearly_dates(cls, value: tuple[YearlyDate, ...]) -> tuple[YearlyDate, ...]:
        if len(set(value)) != len(value):
            raise InvalidScheduleDays('a yearly date is listed once')

        return tuple(sorted(value, key=lambda item: (item.month, item.day)))

    @field_validator('rule')
    @classmethod
    def _check_rule(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not 1 <= len(value) <= MAX_RULE_LENGTH:
            raise InvalidScheduleDays(f'a rule is 1 to {MAX_RULE_LENGTH} characters, not blank')

        return value

    def validate_for(self, cadence: PlanCadence) -> ScheduleDays:
        if cadence is PlanCadence.DAILY:
            if self.yearly_dates or self.rule is not None:
                raise InvalidScheduleDays('a daily schedule takes only weekdays, or nothing for every day')
        elif cadence is PlanCadence.WEEKLY:
            if not self.weekdays or self.yearly_dates or self.rule is not None:
                raise InvalidScheduleDays('a weekly schedule needs weekdays and nothing else')
        elif cadence is PlanCadence.YEARLY:
            if not self.yearly_dates or self.weekdays or self.rule is not None:
                raise InvalidScheduleDays('a yearly schedule needs yearly dates and nothing else')
        elif self.rule is None or self.weekdays or self.yearly_dates:
            raise InvalidScheduleDays('a custom schedule needs a rule and nothing else')

        return self
