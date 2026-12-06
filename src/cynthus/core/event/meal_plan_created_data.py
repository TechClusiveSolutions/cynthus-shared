"""Meal Plan Created Data class for the Cynthus project"""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class MealPlanCreatedData(BaseModel):
    """The data of a meal plan created event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    plan_id: str
    horizon: str
    start_date: date
    end_date: date
    meal_count: int
    astri_assisted: bool

    workspace_id: str | None = None
    owner_id: str | None = None
    created_by: str | None = None
    frequency: dict[str, Any] | None = None
    visibility: Literal['workspace', 'private'] | None = None
    series_id: str | None = None
