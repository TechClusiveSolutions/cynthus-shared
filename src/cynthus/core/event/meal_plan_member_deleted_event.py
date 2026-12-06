"""Meal Plan Member Deleted Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_member_deleted_data import MealPlanMemberDeletedData


class MealPlanMemberDeletedEvent(MealEvent):
    """Represents the deletion of a meal plan member"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanMemberDeletedData
