"""Factory for the meal schedule created, updated and deleted messages (issue 201)"""

from typing import Any
from uuid import uuid4

from cynthus.messaging.common.signal import LifecycleAction
from cynthus.messaging.component.meal import (
    MealScheduleCreatedMessage,
    MealScheduleCreatedPayload,
    MealScheduleDeletedMessage,
    MealScheduleDeletedPayload,
    MealScheduleUpdatedMessage,
    MealScheduleUpdatedPayload,
)

_SCHEDULE = '9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a'
_PLAN = '7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b'
_WS = '3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b'
_MEMBER = 'b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e'
_PLACE = 'd4e5f6a7-b8c9-4d0e-8f1a-2b3c4d5e6f7a'


def _envelope(action: LifecycleAction) -> dict:
    return {'lifecycle_action': action, 'correlation_id': uuid4(), 'organization_id': uuid4(),
            'workspace_id': uuid4(), 'actor_id': uuid4()}


class MealScheduleSignalFactory:
    """
        Builds valid meal schedule messages from the Signal Catalog samples

        Each method takes keyword overrides for the payload fields, for example
        ``MealScheduleSignalFactory.created(position=2)``.
    """

    _BUILD = {
        'created': (MealScheduleCreatedMessage, MealScheduleCreatedPayload, LifecycleAction.CREATED,
                    {'schema_version': 1, 'schedule_id': _SCHEDULE, 'plan_id': _PLAN, 'workspace_id': _WS,
                     'configuration_kind': 'three_a_day', 'attendee_ids': [_MEMBER], 'place_id': _PLACE,
                     'position': 1}),
        'updated': (MealScheduleUpdatedMessage, MealScheduleUpdatedPayload, LifecycleAction.UPDATED,
                    {'schema_version': 1, 'schedule_id': _SCHEDULE, 'plan_id': _PLAN, 'workspace_id': _WS,
                     'updated_fields': ['position'], 'position': 2}),
        'deleted': (MealScheduleDeletedMessage, MealScheduleDeletedPayload, LifecycleAction.DELETED,
                    {'schema_version': 1, 'schedule_id': _SCHEDULE, 'plan_id': _PLAN, 'workspace_id': _WS}),
    }

    @classmethod
    def build(cls, kind: str, **overrides: Any):
        """Return the message of ``kind`` (a key of the catalog samples) with ``overrides`` applied to its payload"""

        message, payload, action, values = cls._BUILD[kind]
        return message(**_envelope(action), payload=payload.model_validate({**values, **overrides}))

    @classmethod
    def created(cls, **overrides: Any) -> MealScheduleCreatedMessage:
        return cls.build('created', **overrides)

    @classmethod
    def updated(cls, **overrides: Any) -> MealScheduleUpdatedMessage:
        return cls.build('updated', **overrides)

    @classmethod
    def deleted(cls, **overrides: Any) -> MealScheduleDeletedMessage:
        return cls.build('deleted', **overrides)
