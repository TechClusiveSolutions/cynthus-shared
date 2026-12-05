"""Internal Meal Signal Base class for the Cynthus project"""

from .base import SignalBase
from .domain_type import SignalDomainType


class InternalMealSignalBase(SignalBase, abstract=True):
    """Intermediate base for all internal meal signals. Sets the visibility and domain components."""

    visibility = 'internal'
    domain = SignalDomainType.MEAL
