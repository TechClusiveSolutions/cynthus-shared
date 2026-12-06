"""Plan Access Rule resource model class for the Cynthus project"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from .plan_permission import PlanPermission
from .plan_role import PlanRole


class PlanAccessRule(BaseModel):
    """
        What one person may do on one meal plan

        The plan owner and the workspace owner may do anything a role allows, and delete; only the plan owner may
        transfer the plan. Anyone else is limited by their role, if they have one.
    """

    model_config = ConfigDict(frozen=True)

    is_plan_owner: bool
    is_workspace_owner: bool
    role: PlanRole | None = None

    @property
    def is_owner(self) -> bool:
        return self.is_plan_owner or self.is_workspace_owner

    def can(self, permission: PlanPermission) -> bool:
        if self.is_owner:
            return True

        return self.role is not None and self.role.can(permission)

    @property
    def can_read_private(self) -> bool:
        return self.is_owner or self.role is not None

    @property
    def can_delete(self) -> bool:
        return self.is_owner

    @property
    def can_transfer(self) -> bool:
        return self.is_plan_owner

    def may_grant(self, target: PlanRole) -> bool:
        if self.is_owner:
            return True

        return self.role is not None and self.role.may_grant(target)
