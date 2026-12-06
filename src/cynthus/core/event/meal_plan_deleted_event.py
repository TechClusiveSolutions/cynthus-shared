"""Meal Plan Deleted Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_deleted_data import MealPlanDeletedData


class MealPlanDeletedEvent(MealEvent):
    """Represents the deletion of a meal plan"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanDeletedData
