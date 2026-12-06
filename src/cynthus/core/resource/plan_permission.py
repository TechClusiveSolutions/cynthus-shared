"""Plan Permission resource model class for the Cynthus project"""

from enum import Enum


class PlanPermission(str, Enum):
    """What a plan role allows on a meal plan"""

    READ: str = 'read'
    WRITE: str = 'write'
    MANAGE: str = 'manage'
    GRANT: str = 'grant'
