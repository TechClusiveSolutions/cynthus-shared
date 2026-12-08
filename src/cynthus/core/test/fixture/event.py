"""Event fixtures for the Cynthus project"""

from pytest import fixture

from ...event import (
    DecisionCondition,
    Event,
    EventRequest,
    EventRequestDecision,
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
from ..factory import (
    DecisionConditionFactory,
    EventFactory,
    EventRequestDecisionFactory,
    EventRequestFactory,
    EventRequestResponseFactory,
    InventoryEventFactory,
    MealEventFactory,
    MealEventRequestFactory,
    MealPlanAccessRequestCreatedEventFactory,
    MealPlanAccessRequestDeletedEventFactory,
    MealPlanAccessRequestUpdatedEventFactory,
    MealPlanCreatedEventFactory,
    MealPlanDeletedEventFactory,
    MealPlanMemberCreatedEventFactory,
    MealPlanMemberDeletedEventFactory,
    MealPlanMemberUpdatedEventFactory,
    MealPlanUpdatedEventFactory,
    MealScheduleCreatedEventFactory,
    MealScheduleDeletedEventFactory,
    MealScheduleUpdatedEventFactory,
    SystemEventFactory,
    UserEventFactory,
)


@fixture
def decision_condition() -> DecisionCondition:
    return DecisionConditionFactory()


@fixture
def event() -> Event:
    return EventFactory()


@fixture
def user_event() -> UserEvent:
    return UserEventFactory()


@fixture
def inventory_event() -> InventoryEvent:
    return InventoryEventFactory()


@fixture
def system_event() -> SystemEvent:
    return SystemEventFactory()


@fixture
def event_request() -> EventRequest:
    return EventRequestFactory()


@fixture
def event_request_decision() -> EventRequestDecision:
    return EventRequestDecisionFactory()


@fixture
def event_request_response() -> EventRequestResponse:
    return EventRequestResponseFactory()


@fixture
def meal_event() -> MealEvent:
    return MealEventFactory()


@fixture
def meal_event_request() -> MealEventRequest:
    return MealEventRequestFactory()


@fixture
def meal_plan_created_event() -> MealPlanCreatedEvent:
    return MealPlanCreatedEventFactory()


@fixture
def meal_plan_updated_event() -> MealPlanUpdatedEvent:
    return MealPlanUpdatedEventFactory()


@fixture
def meal_plan_deleted_event() -> MealPlanDeletedEvent:
    return MealPlanDeletedEventFactory()


@fixture
def meal_plan_member_created_event() -> MealPlanMemberCreatedEvent:
    return MealPlanMemberCreatedEventFactory()


@fixture
def meal_plan_member_updated_event() -> MealPlanMemberUpdatedEvent:
    return MealPlanMemberUpdatedEventFactory()


@fixture
def meal_plan_member_deleted_event() -> MealPlanMemberDeletedEvent:
    return MealPlanMemberDeletedEventFactory()


@fixture
def meal_plan_access_request_created_event() -> MealPlanAccessRequestCreatedEvent:
    return MealPlanAccessRequestCreatedEventFactory()


@fixture
def meal_plan_access_request_updated_event() -> MealPlanAccessRequestUpdatedEvent:
    return MealPlanAccessRequestUpdatedEventFactory()


@fixture
def meal_plan_access_request_deleted_event() -> MealPlanAccessRequestDeletedEvent:
    return MealPlanAccessRequestDeletedEventFactory()


@fixture
def meal_schedule_created_event() -> MealScheduleCreatedEvent:
    return MealScheduleCreatedEventFactory()


@fixture
def meal_schedule_updated_event() -> MealScheduleUpdatedEvent:
    return MealScheduleUpdatedEventFactory()


@fixture
def meal_schedule_deleted_event() -> MealScheduleDeletedEvent:
    return MealScheduleDeletedEventFactory()
