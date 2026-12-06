"""Meal Plan Deleted Data class for the Cynthus project"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class MealPlanDeletedData(BaseModel):
    """The data of a meal plan deleted event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    plan_id: str

    workspace_id: str | None = None
    owner_id: str | None = None
    created_by: str | None = None
    frequency: dict[str, Any] | None = None
    visibility: Literal['workspace', 'private'] | None = None
    series_id: str | None = None
