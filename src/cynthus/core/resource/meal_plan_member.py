"""Meal Plan Member resource model class for the Cynthus project"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field

from ..soft_deletable import SoftDeletable
from .member_source import MemberSource
from .member_status import MemberStatus
from .plan_role import PlanRole


class MealPlanMember(SoftDeletable):
    """A person's role on a meal plan; it holds the plan's id, not the plan"""

    id_: UUID = Field(default_factory=uuid4)
    plan_id: UUID
    user_id: UUID
    role: PlanRole
    source: MemberSource
    granted_by: UUID | None = None
    status: MemberStatus = MemberStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
