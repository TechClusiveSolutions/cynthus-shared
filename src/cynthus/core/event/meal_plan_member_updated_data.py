"""Meal Plan Member Updated Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealPlanMemberUpdatedData(BaseModel):
    """The data of a meal plan member updated event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    member_id: str
    plan_id: str
    user_id: str
    updated_fields: list[str]
    role: str | None = None
    status: str | None = None
