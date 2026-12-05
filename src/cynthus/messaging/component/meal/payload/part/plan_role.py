"""Plan role and visibility value types for the meal plan signals"""

from typing import Literal

PlanRoleName = Literal['plan_viewer', 'plan_contributor', 'plan_manager', 'plan_admin', 'plan_super_admin']
"""The five plan roles of ADR-015, from least to most"""

PlanVisibilityName = Literal['workspace', 'private']
"""Who may read a plan: every member of its workspace, or only its owner, the workspace owner and role holders"""
