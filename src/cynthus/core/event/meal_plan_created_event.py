"""Meal Plan Created Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_created_data import MealPlanCreatedData


class MealPlanCreatedEvent(MealEvent):
    """Represents the creation of a meal plan"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanCreatedData
