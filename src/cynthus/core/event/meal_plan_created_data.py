"""Meal Plan Created Data class for the Cynthus project"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MealPlanCreatedData(BaseModel):
    """The data of a meal plan created event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    plan_id: str
    start_date: date
    end_date: date
    meal_count: int
    astri_assisted: bool
    cadence: Literal['daily', 'weekly', 'yearly', 'custom']
    schedule_count: int = Field(ge=0)

    workspace_id: str | None = None
    owner_id: str | None = None
    created_by: str | None = None
    visibility: Literal['workspace', 'private'] | None = None
    cycle_count: int | None = Field(default=None, ge=1)
