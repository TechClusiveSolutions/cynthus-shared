"""Meal Schedule Updated Data class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MealScheduleUpdatedData(BaseModel):
    """The data of a meal schedule updated event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    schedule_id: str
    plan_id: str
    updated_fields: list[str]

    workspace_id: str | None = None
    configuration_kind: str | None = None
    attendee_ids: list[str] | None = None
    place_id: str | None = None
    position: int | None = None
