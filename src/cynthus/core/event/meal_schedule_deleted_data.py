"""Meal Schedule Deleted Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealScheduleDeletedData(BaseModel):
    """The data of a meal schedule deleted event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    schedule_id: str
    plan_id: str

    workspace_id: str | None = None
