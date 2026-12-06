"""Meal Plan Updated Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_updated_data import MealPlanUpdatedData


class MealPlanUpdatedEvent(MealEvent):
    """Represents the change of a meal plan"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanUpdatedData
