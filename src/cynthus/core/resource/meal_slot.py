"""Meal Slot resource model class for the Cynthus project"""

from __future__ import annotations

import re
from datetime import time
from typing import Any

from pydantic import BaseModel, ConfigDict, StrictInt, field_serializer, field_validator

from .invalid_meal_frequency import InvalidMealFrequency

MAX_LABEL_LENGTH = 50
TIME_PATTERN = re.compile(r'([01][0-9]|2[0-3]):([0-5][0-9])')


class MealSlot(BaseModel):
    """One meal of a day in a meal plan: a label, its position in the day and an optional time of day"""

    model_config = ConfigDict(frozen=True)

    label: str
    position: StrictInt
    time_of_day: time | None = None

    @field_validator('label')
    @classmethod
    def _check_label(cls, value: str) -> str:
        value = value.strip()

        if not 1 <= len(value) <= MAX_LABEL_LENGTH:
            raise InvalidMealFrequency(f'a slot label is 1 to {MAX_LABEL_LENGTH} characters, not blank')

        return value

    @field_validator('position')
    @classmethod
    def _check_position(cls, value: int) -> int:
        if value < 1:
            raise InvalidMealFrequency('a slot position is 1 or more')

        return value

    @field_validator('time_of_day', mode='before')
    @classmethod
    def _parse_time(cls, value: Any) -> Any:
        if value is None:
            return value

        if isinstance(value, time):
            if value.tzinfo is not None:
                raise InvalidMealFrequency('a slot time has no time zone')

            if value.second or value.microsecond:
                raise InvalidMealFrequency('a slot time has no seconds')

            return value

        match = TIME_PATTERN.fullmatch(value) if isinstance(value, str) else None

        if match is None:
            raise InvalidMealFrequency('a slot time is HH:MM text')

        return time(int(match.group(1)), int(match.group(2)))

    @field_serializer('time_of_day')
    def _write_time(self, value: time | None) -> str | None:
        return None if value is None else value.strftime('%H:%M')
