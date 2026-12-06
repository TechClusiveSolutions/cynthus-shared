"""Meal Plan Access Request Created Data class for the Cynthus project"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MealPlanAccessRequestCreatedData(BaseModel):
    """The data of a meal plan access request created event; ids are strings, with no names or emails"""

    model_config = ConfigDict(extra='forbid')

    request_id: str
    plan_id: str
    requestor_id: str
    requested_role: str
    status: str
    expires_at: datetime
