"""MealPlanAccessAnsweredPayload signal payload class for the Cynthus project"""

from typing import Literal, Optional

from pydantic import Field, model_validator

from .....common import SignalPayload
from ..part.plan_role import PlanRoleName


class MealPlanAccessAnsweredPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.access_answered signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    request_id: str = Field(..., description='The access request')
    event_request_id: str = Field(..., description='The event request of the answer, or of the expiry')
    plan_id: str = Field(..., description='The plan the role was asked on')
    workspace_id: str = Field(..., description='The workspace of the plan')
    requestor_id: str = Field(..., description='The member who asked')
    status: Literal['allowed', 'denied', 'expired'] = Field(..., description='The outcome of the request')
    role: PlanRoleName = Field(..., description='The plan role that was asked for')
    decided_by: Optional[str] = Field(default=None, description='Who answered; none when the request expired')

    @model_validator(mode='after')
    def _decider_matches_status(self) -> 'MealPlanAccessAnsweredPayload':
        """An expired request has no decider; an allowed or denied one has one"""

        if (self.status == 'expired') != (self.decided_by is None):
            raise ValueError('decided_by is null exactly when status is expired')
        return self
