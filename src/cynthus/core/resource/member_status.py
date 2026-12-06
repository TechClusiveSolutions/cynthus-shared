"""Member Status resource model class for the Cynthus project"""

from enum import Enum


class MemberStatus(str, Enum):
    """The state of a meal plan membership"""

    ACTIVE: str = 'active'
    REVOKED: str = 'revoked'
    LEFT: str = 'left'
