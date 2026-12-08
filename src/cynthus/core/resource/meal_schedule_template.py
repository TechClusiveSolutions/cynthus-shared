"""Meal Schedule Template resource model class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from .meal_frequency import MealFrequency
from .schedule_days import ScheduleDays


class MealScheduleTemplate(BaseModel):
    """The reusable shape of a meal schedule, with no attendees or place"""

    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1, max_length=100)
    configuration: MealFrequency
    days: ScheduleDays
    position: int = Field(ge=1)
