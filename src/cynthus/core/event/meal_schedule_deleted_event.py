"""Meal Schedule Deleted Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_schedule_deleted_data import MealScheduleDeletedData


class MealScheduleDeletedEvent(MealEvent):
    """Represents the deletion of a meal schedule"""

    data_model: ClassVar[type[BaseModel] | None] = MealScheduleDeletedData
