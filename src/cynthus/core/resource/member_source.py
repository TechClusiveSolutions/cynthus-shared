"""Member Source resource model class for the Cynthus project"""

from enum import Enum


class MemberSource(str, Enum):
    """How a person became a member of a meal plan"""

    ACCESS_REQUEST: str = 'access_request'
    CREATOR: str = 'creator'
