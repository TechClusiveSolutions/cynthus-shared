"""Meal Plan Access Request Created Event class for the Cynthus project"""

from __future__ import annotations

from typing import ClassVar

from pydantic import BaseModel

from .meal_event import MealEvent
from .meal_plan_access_request_created_data import MealPlanAccessRequestCreatedData


class MealPlanAccessRequestCreatedEvent(MealEvent):
    """Represents the creation of a meal plan access request"""

    data_model: ClassVar[type[BaseModel] | None] = MealPlanAccessRequestCreatedData
