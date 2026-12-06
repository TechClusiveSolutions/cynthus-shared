"""Meal Plan Access Request Updated Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealPlanAccessRequestUpdatedData(BaseModel):
    """The data of a meal plan access request updated event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    request_id: str
    plan_id: str
    status: str
    decided_by: str | None = None
