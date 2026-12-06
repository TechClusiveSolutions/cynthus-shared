"""Meal Plan Member Created Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_member_created_data import MealPlanMemberCreatedData


class MealPlanMemberCreatedEvent(MealEvent):
    """Represents the creation of a meal plan member"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanMemberCreatedData
