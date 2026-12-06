"""Plan Visibility resource model class for the Cynthus project"""

from enum import Enum


class PlanVisibility(str, Enum):
    """Who can see a meal plan; the values equal the messaging PlanVisibilityName"""

    WORKSPACE: str = 'workspace'
    PRIVATE: str = 'private'
