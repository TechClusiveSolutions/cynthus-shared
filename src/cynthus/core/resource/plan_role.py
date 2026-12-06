"""Plan Role resource model class for the Cynthus project"""

from __future__ import annotations

from enum import Enum

from .plan_permission import PlanPermission


class PlanRole(str, Enum):
    """
        A role on a meal plan, ordered from least to most

        The values equal the messaging ``PlanRoleName``. Owners are not a role: ``PlanAccessRule`` handles them.
    """

    PLAN_VIEWER: str = 'plan_viewer'
    PLAN_CONTRIBUTOR: str = 'plan_contributor'
    PLAN_MANAGER: str = 'plan_manager'
    PLAN_ADMIN: str = 'plan_admin'
    PLAN_SUPER_ADMIN: str = 'plan_super_admin'

    @property
    def rank(self) -> int:
        """0 for the viewer up to 4 for the super admin"""

        return list(PlanRole).index(self)

    @property
    def permissions(self) -> frozenset[PlanPermission]:
        return _PERMISSIONS[self]

    def can(self, permission: PlanPermission) -> bool:
        return PlanPermission(permission) in self.permissions

    @property
    def grant_ceiling(self) -> PlanRole | None:
        """The highest role this role may grant: itself for an admin or super admin, else none"""

        return self if PlanPermission.GRANT in self.permissions else None

    def may_grant(self, target: PlanRole) -> bool:
        ceiling = self.grant_ceiling

        return ceiling is not None and PlanRole(target).rank <= ceiling.rank

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, PlanRole):
            raise TypeError(f'a PlanRole compares only with a PlanRole, not {type(other).__name__}')

        return self.rank < other.rank

    def __le__(self, other: object) -> bool:
        if not isinstance(other, PlanRole):
            raise TypeError(f'a PlanRole compares only with a PlanRole, not {type(other).__name__}')

        return self.rank <= other.rank

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, PlanRole):
            raise TypeError(f'a PlanRole compares only with a PlanRole, not {type(other).__name__}')

        return self.rank > other.rank

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, PlanRole):
            raise TypeError(f'a PlanRole compares only with a PlanRole, not {type(other).__name__}')

        return self.rank >= other.rank


_ALL = frozenset(PlanPermission)

_PERMISSIONS: dict[PlanRole, frozenset[PlanPermission]] = {
    PlanRole.PLAN_VIEWER: frozenset({PlanPermission.READ}),
    PlanRole.PLAN_CONTRIBUTOR: frozenset({PlanPermission.READ, PlanPermission.WRITE}),
    PlanRole.PLAN_MANAGER: frozenset({PlanPermission.READ, PlanPermission.WRITE, PlanPermission.MANAGE}),
    PlanRole.PLAN_ADMIN: _ALL,
    PlanRole.PLAN_SUPER_ADMIN: _ALL,
}
