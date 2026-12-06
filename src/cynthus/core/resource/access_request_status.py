"""Access Request Status resource model class for the Cynthus project"""

from __future__ import annotations

from enum import Enum


class AccessRequestStatus(str, Enum):
    """The state of a request for access to a meal plan"""

    PENDING: str = 'pending'
    ALLOWED: str = 'allowed'
    DENIED: str = 'denied'
    EXPIRED: str = 'expired'

    @property
    def is_open(self) -> bool:
        """True while the request waits for an answer"""

        return self is AccessRequestStatus.PENDING

    def can_move_to(self, status: AccessRequestStatus) -> bool:
        """A request only moves out of ``pending``, to another status"""

        return self is AccessRequestStatus.PENDING and AccessRequestStatus(status) is not AccessRequestStatus.PENDING
