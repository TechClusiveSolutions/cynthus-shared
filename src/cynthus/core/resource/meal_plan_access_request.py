"""Meal Plan Access Request resource model class for the Cynthus project"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import Field, TypeAdapter, ValidationError, model_validator

from ..soft_deletable import SoftDeletable
from .access_request_status import AccessRequestStatus
from .plan_role import PlanRole

ACCESS_REQUEST_LIFETIME = timedelta(days=5)


_DATETIME = TypeAdapter(datetime)


class MealPlanAccessRequest(SoftDeletable):
    """A request for a role on a meal plan; it expires 5 days after it is made unless answered"""

    id_: UUID = Field(default_factory=uuid4)
    plan_id: UUID
    requestor_id: UUID
    requested_role: PlanRole
    status: AccessRequestStatus = AccessRequestStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: datetime = Field(description='Defaults to created_at plus ACCESS_REQUEST_LIFETIME')
    decided_by: UUID | None = None
    subject_type: str = 'plan'
    subject_id: UUID = Field(description='Defaults to plan_id')

    @model_validator(mode='before')
    @classmethod
    def _fill_defaults(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        data = dict(data)

        if data.get('created_at') is None:
            data['created_at'] = datetime.now(timezone.utc)

        if data.get('expires_at') is None:
            created = data['created_at']
            try:
                created = _DATETIME.validate_python(created)
            except ValidationError as error:
                raise ValueError('created_at is not a date and time') from error
            data['expires_at'] = created + ACCESS_REQUEST_LIFETIME

        if data.get('subject_id') is None and 'plan_id' in data:
            data['subject_id'] = data['plan_id']

        return data
