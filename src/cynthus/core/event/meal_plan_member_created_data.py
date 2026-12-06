"""Meal Plan Member Created Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealPlanMemberCreatedData(BaseModel):
    """The data of a meal plan member created event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    member_id: str
    plan_id: str
    user_id: str
    role: str
    source: str
    status: str
    granted_by: str | None = None
