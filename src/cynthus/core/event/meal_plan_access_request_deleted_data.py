"""Meal Plan Access Request Deleted Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealPlanAccessRequestDeletedData(BaseModel):
    """The data of a meal plan access request deleted event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    request_id: str
    plan_id: str
