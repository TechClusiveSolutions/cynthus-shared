"""Meal Schedule Created Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_schedule_created_data import MealScheduleCreatedData


class MealScheduleCreatedEvent(MealEvent):
    """Represents the creation of a meal schedule"""

    data_model: ClassVar[type[BaseModel] | None] = MealScheduleCreatedData
