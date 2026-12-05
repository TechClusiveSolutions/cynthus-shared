"""MealPlanDuePayload signal payload class for the Cynthus project"""

from datetime import date

from pydantic import Field

from .....common import SignalPayload


class MealPlanDuePayload(SignalPayload):
    """Represents the payload part of an internal.meal.plan.access_expiry_due or internal.meal.plan.recurrence_due signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    due_on: date = Field(..., description='The UTC date the daily tick is for')
