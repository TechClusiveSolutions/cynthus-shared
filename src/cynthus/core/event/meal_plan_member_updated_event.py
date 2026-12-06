"""Meal Plan Member Updated Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_member_updated_data import MealPlanMemberUpdatedData


class MealPlanMemberUpdatedEvent(MealEvent):
    """Represents the change of a meal plan member"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanMemberUpdatedData
