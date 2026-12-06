"""User resource model class for the Cynthus project"""

from uuid import UUID, uuid4

from pydantic import Field

from ..soft_deletable import SoftDeletable
from .external_account import ExternalAccount
from .week_start import WeekStart


class User(SoftDeletable):
    """Represents a user resource"""

    id_: UUID = Field(default_factory=uuid4)
    first_name: str
    last_name: str
    email: str
    external_accounts: list[ExternalAccount] = Field(default_factory=list)
    week_start: WeekStart = Field(default=WeekStart.MONDAY, description='The day the user\'s week starts on')
