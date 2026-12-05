"""MealPlanAccessRequestedPayload signal payload class for the Cynthus project"""

from datetime import datetime

from pydantic import Field

from .....common import SignalPayload
from ..part.plan_role import PlanRoleName


class MealPlanAccessRequestedPayload(SignalPayload):
    """Represents the payload part of a public.meal.plan.access_requested signal message"""

    schema_version: int = Field(default=1, ge=1, description='Version of this payload contract')

    request_id: str = Field(..., description='The access request')
    event_request_id: str = Field(..., description='The ADR-013 event request whose decision was published')
    plan_id: str = Field(..., description='The plan the role is asked on')
    workspace_id: str = Field(..., description='The workspace of the plan')
    requestor_id: str = Field(..., description='The member who asked')
    requested_role: PlanRoleName = Field(..., description='The plan role asked for')
    expires_at: datetime = Field(..., description='When the request expires unanswered (5 days)')
