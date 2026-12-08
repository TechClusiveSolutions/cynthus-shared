"""Resource fixtures for the Cynthus project"""

from pytest import fixture

from ...resource import (
    Attendee,
    Engagement,
    Item,
    ItemBrand,
    MealPlan,
    MealPlanAccessRequest,
    MealPlanMember,
    MealPlanTemplate,
    MealSchedule,
    MealScheduleConfiguration,
    MealScheduleTemplate,
    Place,
    StorageLocation,
    StorageLocationShelf,
    StorageShelf,
    StorageShelfItem,
)
from ..factory import (
    AttendeeFactory,
    EngagementFactory,
    ItemBrandFactory,
    ItemFactory,
    MealPlanAccessRequestFactory,
    MealPlanFactory,
    MealPlanMemberFactory,
    MealPlanTemplateFactory,
    MealScheduleConfigurationFactory,
    MealScheduleFactory,
    MealScheduleTemplateFactory,
    PlaceFactory,
    StorageLocationFactory,
    StorageLocationShelfFactory,
    StorageShelfFactory,
    StorageShelfItemFactory,
)


@fixture
def item_brand() -> ItemBrand:
    return ItemBrandFactory()


@fixture
def item() -> Item:
    return ItemFactory()


@fixture
def place() -> Place:
    return PlaceFactory()


@fixture
def attendee() -> Attendee:
    return AttendeeFactory()


@fixture
def engagement() -> Engagement:
    return EngagementFactory()


@fixture
def storage_location() -> StorageLocation:
    return StorageLocationFactory()


@fixture
def storage_shelf() -> StorageShelf:
    return StorageShelfFactory()


@fixture
def storage_shelf_item() -> StorageShelfItem:
    return StorageShelfItemFactory()


@fixture
def storage_location_shelf() -> StorageLocationShelf:
    return StorageLocationShelfFactory()


@fixture
def meal_plan() -> MealPlan:
    return MealPlanFactory()


@fixture
def meal_plan_template() -> MealPlanTemplate:
    return MealPlanTemplateFactory()


@fixture
def meal_plan_member() -> MealPlanMember:
    return MealPlanMemberFactory()


@fixture
def meal_plan_access_request() -> MealPlanAccessRequest:
    return MealPlanAccessRequestFactory()


@fixture
def meal_schedule() -> MealSchedule:
    return MealScheduleFactory()


@fixture
def meal_schedule_configuration() -> MealScheduleConfiguration:
    return MealScheduleConfigurationFactory()


@fixture
def meal_schedule_template() -> MealScheduleTemplate:
    return MealScheduleTemplateFactory()
