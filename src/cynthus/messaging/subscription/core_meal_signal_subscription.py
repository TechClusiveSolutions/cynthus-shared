"""Core Meal Signal Subscription class for the Cynthus project"""

from .public_subscription import PublicSubscription


class CoreMealSignalSubscription(PublicSubscription):
    """Represents `cynthus-core-meal`'s subscription to `cynthus-events-topic`."""

    name: str = 'cynthus-sub-core-meal'
