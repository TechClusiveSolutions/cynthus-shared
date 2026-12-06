"""Plan Recurrence resource model class for the Cynthus project"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict

from .invalid_recurrence import InvalidRecurrence
from .recurrence_kind import RecurrenceKind

MAX_COUNT = 100


class PlanRecurrence(BaseModel):
    """
        Whether and how long a meal plan repeats

        ``validate_for(start)`` checks it against the plan's start date: a repeat needs exactly one of ``until`` and
        ``count``, ``count`` is 1 to 100, ``until`` is not before the start, and ``none`` takes neither.
    """

    model_config = ConfigDict(frozen=True)

    kind: RecurrenceKind = RecurrenceKind.NONE
    until: date | None = None
    count: int | None = None

    def validate_for(self, start: date) -> PlanRecurrence:
        if self.kind is RecurrenceKind.NONE:
            if self.until is not None or self.count is not None:
                raise InvalidRecurrence('a plan that does not repeat takes no until or count')

            return self

        if (self.until is None) == (self.count is None):
            raise InvalidRecurrence('a repeat needs exactly one of until and count')

        if self.count is not None and not 1 <= self.count <= MAX_COUNT:
            raise InvalidRecurrence(f'a repeat count is 1 to {MAX_COUNT}')

        if self.until is not None and self.until < start:
            raise InvalidRecurrence('until cannot be before the plan starts')

        return self
