"""Plan cadence value type for the meal plan signals"""

from typing import Literal

PlanCadenceName = Literal['daily', 'weekly', 'yearly', 'custom']
"""How often a plan cycles: the three standard cadences, or custom"""
