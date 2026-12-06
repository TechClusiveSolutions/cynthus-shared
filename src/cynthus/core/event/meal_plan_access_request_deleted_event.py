"""Meal Plan Access Request Deleted Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_access_request_deleted_data import MealPlanAccessRequestDeletedData


class MealPlanAccessRequestDeletedEvent(MealEvent):
    """Represents the deletion of a meal plan access request"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanAccessRequestDeletedData
