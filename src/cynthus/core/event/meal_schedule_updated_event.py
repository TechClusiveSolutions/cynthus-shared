"""Meal Schedule Updated Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_schedule_updated_data import MealScheduleUpdatedData


class MealScheduleUpdatedEvent(MealEvent):
    """Represents the change of a meal schedule"""

    data_model: ClassVar[type[BaseModel] | None] = MealScheduleUpdatedData
