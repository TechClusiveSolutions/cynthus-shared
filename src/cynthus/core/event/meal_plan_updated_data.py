"""Meal Plan Updated Data class for the Cynthus project"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MealPlanUpdatedData(BaseModel):
    """The data of a meal plan updated event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    plan_id: str
    updated_fields: list[str]

    workspace_id: str | None = None
    owner_id: str | None = None
    created_by: str | None = None
    visibility: Literal['workspace', 'private'] | None = None
    cadence: Literal['daily', 'weekly', 'yearly', 'custom'] | None = None
    cycle_count: int | None = Field(default=None, ge=1)
    schedule_count: int | None = Field(default=None, ge=0)
