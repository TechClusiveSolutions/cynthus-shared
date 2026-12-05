"""Factory for the meal plan request, response, access and tick messages (issue 162)"""

from typing import Any
from uuid import uuid4

from cynthus.messaging.common.signal import LifecycleAction
from cynthus.messaging.component.meal import (
    MealPlanAccessAnsweredMessage,
    MealPlanAccessAnsweredPayload,
    MealPlanAccessChangedMessage,
    MealPlanAccessChangedPayload,
    MealPlanAccessExpiryDueMessage,
    MealPlanAccessRequestedMessage,
    MealPlanAccessRequestedPayload,
    MealPlanAccessRevokedMessage,
    MealPlanAccessRevokedPayload,
    MealPlanDuePayload,
    MealPlanRecurrenceDueMessage,
    MealPlanRequestedMessage,
    MealPlanRequestedPayload,
    MealPlanRespondedMessage,
    MealPlanRespondedPayload,
)

_PLAN = '7c1f0e2a-3b4d-4e5f-8a9b-0c1d2e3f4a5b'
_WS = '3e2d1c0b-9a8f-4e7d-8c6b-5a4f3e2d1c0b'
_OWNER = 'a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d'
_MEMBER = 'b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e'
_REQUEST = '0f9e8d7c-6b5a-4f3e-9d2c-1b0a9f8e7d6c'
_EVENT_REQUEST = 'c3d4e5f6-a7b8-4c9d-8e0f-1a2b3c4d5e6f'


def _envelope() -> dict:
    return {'lifecycle_action': LifecycleAction.CREATED, 'correlation_id': uuid4(), 'organization_id': uuid4(),
            'workspace_id': uuid4(), 'actor_id': uuid4()}


class MealPlanSignalFactory:
    """
        Builds valid meal plan messages from the Signal Catalog samples

        Each method takes keyword overrides for the payload fields, for example
        ``MealPlanSignalFactory.access_revoked(reason='left')``.
    """

    _BUILD = {
        'requested': (MealPlanRequestedMessage, MealPlanRequestedPayload,
                      {'operation': 'create', 'data': {'name': 'School week', 'duration': {'kind': 'week'},
                                                       'frequency': {'kind': 'three_a_day'},
                                                       'start_date': '2027-01-18'}}),
        'responded': (MealPlanRespondedMessage, MealPlanRespondedPayload,
                      {'operation': 'create', 'status': 201, 'result': {'plan_id': _PLAN}}),
        'access_requested': (MealPlanAccessRequestedMessage, MealPlanAccessRequestedPayload,
                             {'request_id': _REQUEST, 'event_request_id': _EVENT_REQUEST, 'plan_id': _PLAN,
                              'workspace_id': _WS, 'requestor_id': _MEMBER, 'requested_role': 'plan_contributor',
                              'expires_at': '2027-01-15T14:00:00Z'}),
        'access_answered': (MealPlanAccessAnsweredMessage, MealPlanAccessAnsweredPayload,
                            {'request_id': _REQUEST, 'event_request_id': _EVENT_REQUEST, 'plan_id': _PLAN,
                             'workspace_id': _WS, 'requestor_id': _MEMBER, 'status': 'allowed',
                             'role': 'plan_contributor', 'decided_by': _OWNER}),
        'access_changed': (MealPlanAccessChangedMessage, MealPlanAccessChangedPayload,
                           {'plan_id': _PLAN, 'workspace_id': _WS, 'user_id': _MEMBER,
                            'previous_role': 'plan_contributor', 'role': 'plan_manager', 'changed_by': _OWNER}),
        'access_revoked': (MealPlanAccessRevokedMessage, MealPlanAccessRevokedPayload,
                           {'plan_id': _PLAN, 'workspace_id': _WS, 'user_id': _MEMBER, 'role': 'plan_manager',
                            'reason': 'revoked', 'revoked_by': _OWNER}),
        'access_expiry_due': (MealPlanAccessExpiryDueMessage, MealPlanDuePayload, {'due_on': '2027-01-15'}),
        'recurrence_due': (MealPlanRecurrenceDueMessage, MealPlanDuePayload, {'due_on': '2027-01-15'}),
    }

    @classmethod
    def build(cls, kind: str, **overrides: Any):
        """Return the message of ``kind`` (a key of the catalog samples) with ``overrides`` applied to its payload"""

        message, payload, values = cls._BUILD[kind]
        return message(**_envelope(), payload=payload.model_validate({**values, **overrides}))

    @classmethod
    def requested(cls, **overrides: Any) -> MealPlanRequestedMessage:
        return cls.build('requested', **overrides)

    @classmethod
    def responded(cls, **overrides: Any) -> MealPlanRespondedMessage:
        return cls.build('responded', **overrides)

    @classmethod
    def access_requested(cls, **overrides: Any) -> MealPlanAccessRequestedMessage:
        return cls.build('access_requested', **overrides)

    @classmethod
    def access_answered(cls, **overrides: Any) -> MealPlanAccessAnsweredMessage:
        return cls.build('access_answered', **overrides)

    @classmethod
    def access_changed(cls, **overrides: Any) -> MealPlanAccessChangedMessage:
        return cls.build('access_changed', **overrides)

    @classmethod
    def access_revoked(cls, **overrides: Any) -> MealPlanAccessRevokedMessage:
        return cls.build('access_revoked', **overrides)

    @classmethod
    def access_expiry_due(cls, **overrides: Any) -> MealPlanAccessExpiryDueMessage:
        return cls.build('access_expiry_due', **overrides)

    @classmethod
    def recurrence_due(cls, **overrides: Any) -> MealPlanRecurrenceDueMessage:
        return cls.build('recurrence_due', **overrides)
