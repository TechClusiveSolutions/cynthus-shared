"""Meal Plan Access Request Updated Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_access_request_updated_data import MealPlanAccessRequestUpdatedData


class MealPlanAccessRequestUpdatedEvent(MealEvent):
    """Represents the change of a meal plan access request"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanAccessRequestUpdatedData
