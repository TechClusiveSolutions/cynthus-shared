"""Event factories for the Cynthus project"""

from datetime import datetime, timezone
from uuid import uuid4

import factory

from ...event import (
    DecisionCondition,
    Event,
    EventAction,
    EventRequest,
    EventRequestAnswerReason,
    EventRequestDecision,
    EventRequestDecisionAnswer,
    EventRequestResponse,
    InventoryEvent,
    MealEvent,
    MealEventRequest,
    MealPlanAccessRequestCreatedEvent,
    MealPlanAccessRequestDeletedEvent,
    MealPlanAccessRequestUpdatedEvent,
    MealPlanCreatedEvent,
    MealPlanDeletedEvent,
    MealPlanMemberCreatedEvent,
    MealPlanMemberDeletedEvent,
    MealPlanMemberUpdatedEvent,
    MealPlanUpdatedEvent,
    MealScheduleCreatedEvent,
    MealScheduleDeletedEvent,
    MealScheduleUpdatedEvent,
    SystemEvent,
    UserEvent,
)
from ...resource import ACCESS_REQUEST_LIFETIME
from .resource import MealPlanFactory, MealScheduleFactory, StorageLocationFactory
from .system import TenantFactory, WorkspaceFactory


class EventFactory(factory.Factory):
    class Meta:
        model = Event

    tenant = factory.SubFactory(TenantFactory)
    workspace = factory.SubFactory(WorkspaceFactory, tenant=factory.SelfAttribute('..tenant'))
    resource = factory.SubFactory(StorageLocationFactory, workspace=factory.SelfAttribute('..workspace'))
    action = EventAction.CREATED
    data = factory.LazyFunction(dict)


class UserEventFactory(EventFactory):
    class Meta:
        model = UserEvent

    user = factory.SelfAttribute('tenant.owner')


class InventoryEventFactory(UserEventFactory):
    class Meta:
        model = InventoryEvent


class SystemEventFactory(EventFactory):
    class Meta:
        model = SystemEvent


class EventRequestFactory(factory.Factory):
    class Meta:
        model = EventRequest

    event = factory.SubFactory(UserEventFactory)
    requestor = factory.SelfAttribute('event.user')


class DecisionConditionFactory(factory.Factory):
    class Meta:
        model = DecisionCondition

    condition = EventRequestAnswerReason.APPROVAL_GRANTED.value


class EventRequestDecisionFactory(factory.Factory):
    class Meta:
        model = EventRequestDecision

    answer = EventRequestDecisionAnswer.APPROVED
    answer_reason = EventRequestAnswerReason.PERMITTED.value


class EventRequestResponseFactory(factory.Factory):
    class Meta:
        model = EventRequestResponse

    request = factory.SubFactory(EventRequestFactory)


class MealEventFactory(UserEventFactory):
    """A meal event on a meal plan of the event's workspace"""

    class Meta:
        model = MealEvent

    resource = factory.SubFactory(MealPlanFactory, workspace=factory.SelfAttribute('..workspace'))


class MealEventRequestFactory(EventRequestFactory):
    class Meta:
        model = MealEventRequest

    event = factory.SubFactory(MealEventFactory)


class MealPlanCreatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanCreatedEvent

    data = factory.LazyAttribute(lambda o: {
        'plan_id': str(o.resource.id_),
        'horizon': o.resource.cadence.value,
        'start_date': o.resource.start_date.isoformat(),
        'end_date': o.resource.end_date.isoformat(),
        'meal_count': 0,
        'astri_assisted': False,
        'workspace_id': str(o.workspace.id_),
        'owner_id': str(o.resource.owner_id),
        'created_by': str(o.resource.created_by),
        'cadence': o.resource.cadence.value,
        'cycle_count': o.resource.cycle_count,
        'visibility': o.resource.visibility.value,
    })


class MealPlanUpdatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanUpdatedEvent

    action = EventAction.UPDATED
    data = factory.LazyAttribute(lambda o: {'plan_id': str(o.resource.id_), 'updated_fields': ['name']})


class MealPlanDeletedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanDeletedEvent

    action = EventAction.DELETED
    data = factory.LazyAttribute(lambda o: {'plan_id': str(o.resource.id_)})


class MealPlanMemberCreatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanMemberCreatedEvent

    data = factory.LazyAttribute(lambda o: {
        'member_id': str(uuid4()),
        'plan_id': str(o.resource.id_),
        'user_id': str(o.user.id_),
        'role': 'plan_manager',
        'source': 'creator',
        'status': 'active',
    })


class MealPlanMemberUpdatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanMemberUpdatedEvent

    action = EventAction.UPDATED
    data = factory.LazyAttribute(lambda o: {
        'member_id': str(uuid4()),
        'plan_id': str(o.resource.id_),
        'user_id': str(o.user.id_),
        'updated_fields': ['role'],
        'role': 'plan_viewer',
    })


class MealPlanMemberDeletedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanMemberDeletedEvent

    action = EventAction.DELETED
    data = factory.LazyAttribute(lambda o: {
        'member_id': str(uuid4()),
        'plan_id': str(o.resource.id_),
        'user_id': str(o.user.id_),
    })


class MealPlanAccessRequestCreatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanAccessRequestCreatedEvent

    occurred_on = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    data = factory.LazyAttribute(lambda o: {
        'request_id': str(uuid4()),
        'plan_id': str(o.resource.id_),
        'requestor_id': str(o.user.id_),
        'requested_role': 'plan_viewer',
        'status': 'pending',
        'expires_at': (o.occurred_on + ACCESS_REQUEST_LIFETIME).isoformat(),
    })


class MealPlanAccessRequestUpdatedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanAccessRequestUpdatedEvent

    action = EventAction.UPDATED
    data = factory.LazyAttribute(lambda o: {
        'request_id': str(uuid4()),
        'plan_id': str(o.resource.id_),
        'status': 'allowed',
        'decided_by': str(o.user.id_),
    })


class MealPlanAccessRequestDeletedEventFactory(MealEventFactory):
    class Meta:
        model = MealPlanAccessRequestDeletedEvent

    action = EventAction.DELETED
    data = factory.LazyAttribute(lambda o: {'request_id': str(uuid4()), 'plan_id': str(o.resource.id_)})


class MealScheduleCreatedEventFactory(MealEventFactory):
    """The creation of a meal schedule of the event's workspace"""

    class Meta:
        model = MealScheduleCreatedEvent

    resource = factory.SubFactory(MealScheduleFactory, workspace=factory.SelfAttribute('..workspace'))
    data = factory.LazyAttribute(lambda o: {
        'schedule_id': str(o.resource.id_),
        'plan_id': str(o.resource.plan_id),
        'workspace_id': str(o.workspace.id_),
        'configuration_kind': o.resource.configuration.kind.value,
        'attendee_ids': [str(attendee_id) for attendee_id in o.resource.attendee_ids],
        'position': o.resource.position,
    })


class MealScheduleUpdatedEventFactory(MealEventFactory):
    class Meta:
        model = MealScheduleUpdatedEvent

    resource = factory.SubFactory(MealScheduleFactory, workspace=factory.SelfAttribute('..workspace'))
    action = EventAction.UPDATED
    data = factory.LazyAttribute(lambda o: {
        'schedule_id': str(o.resource.id_),
        'plan_id': str(o.resource.plan_id),
        'updated_fields': ['name'],
    })


class MealScheduleDeletedEventFactory(MealEventFactory):
    class Meta:
        model = MealScheduleDeletedEvent

    resource = factory.SubFactory(MealScheduleFactory, workspace=factory.SelfAttribute('..workspace'))
    action = EventAction.DELETED
    data = factory.LazyAttribute(lambda o: {'schedule_id': str(o.resource.id_), 'plan_id': str(o.resource.plan_id)})
