"""Resource factories for the Cynthus project"""

from datetime import date, datetime, timezone

import factory

from ...resource import (
    STANDARD_CONFIGURATIONS,
    Attendee,
    Engagement,
    Item,
    ItemBrand,
    ItemType,
    MealFrequency,
    MealFrequencyKind,
    MealPlan,
    MealPlanAccessRequest,
    MealPlanMember,
    MealPlanTemplate,
    MealSchedule,
    MealScheduleConfiguration,
    MealScheduleTemplate,
    MemberSource,
    Place,
    PlanCadence,
    PlanRole,
    ScheduleDays,
    StorageLocation,
    StorageLocationShelf,
    StorageLocationType,
    StorageShelf,
    StorageShelfItem,
)
from .system import WorkspaceFactory


class ItemBrandFactory(factory.Factory):
    class Meta:
        model = ItemBrand

    name = factory.Sequence(lambda n: f'Brand {n}')


class ItemFactory(factory.Factory):
    class Meta:
        model = Item

    name = factory.Sequence(lambda n: f'Item {n}')
    type = ItemType.FOOD


class PlaceFactory(factory.Factory):
    class Meta:
        model = Place

    name = factory.Sequence(lambda n: f'Place {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    city = 'Dallas'


class AttendeeFactory(factory.Factory):
    class Meta:
        model = Attendee

    name = factory.Sequence(lambda n: f'Guest {n}')


class EngagementFactory(factory.Factory):
    class Meta:
        model = Engagement

    name = factory.Sequence(lambda n: f'Engagement {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    starts_at = datetime(2026, 12, 5, 18, 0, tzinfo=timezone.utc)
    ends_at = datetime(2026, 12, 5, 21, 0, tzinfo=timezone.utc)


class StorageLocationFactory(factory.Factory):
    class Meta:
        model = StorageLocation

    name = factory.Sequence(lambda n: f'Location {n}')
    type = StorageLocationType.AMBIENT
    workspace = factory.SubFactory(WorkspaceFactory)


class StorageShelfFactory(factory.Factory):
    class Meta:
        model = StorageShelf

    name = factory.Sequence(lambda n: f'Shelf {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    temperature_high = 25.0
    temperature_low = 15.0
    temperature_average = 20.0
    temperature_unit = 'C'


class StorageShelfItemFactory(factory.Factory):
    class Meta:
        model = StorageShelfItem

    shelf = factory.SubFactory(StorageShelfFactory)
    item = factory.SubFactory(ItemFactory)


class StorageLocationShelfFactory(factory.Factory):
    class Meta:
        model = StorageLocationShelf

    location = factory.SubFactory(StorageLocationFactory)
    shelf = factory.SubFactory(StorageShelfFactory, workspace=factory.SelfAttribute('..location.workspace'))
    position = '1'


class MealPlanFactory(factory.Factory):
    """A weekly plan of one week from Monday 7 December 2026, owned and made by the workspace owner"""

    class Meta:
        model = MealPlan

    name = factory.Sequence(lambda n: f'Plan {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    owner_id = factory.SelfAttribute('workspace.owner.id_')
    created_by = factory.SelfAttribute('owner_id')
    cadence = PlanCadence.WEEKLY
    start_date = date(2026, 12, 7)
    end_date = date(2026, 12, 13)


class MealScheduleConfigurationFactory(factory.Factory):
    """The standard configurations, one after the other in their order"""

    class Meta:
        model = MealScheduleConfiguration

    class Params:
        standard = factory.Iterator(STANDARD_CONFIGURATIONS)

    kind = factory.LazyAttribute(lambda o: o.standard.kind)
    name = factory.LazyAttribute(lambda o: o.standard.name)
    slots = factory.LazyAttribute(lambda o: o.standard.slots)


class MealScheduleFactory(factory.Factory):
    """Three meals a day, Monday to Friday, for the workspace owner; pass ``plan_id=`` for a given plan"""

    class Meta:
        model = MealSchedule

    name = factory.Sequence(lambda n: f'Schedule {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    plan_id = factory.LazyAttribute(lambda o: MealPlanFactory(workspace=o.workspace).id_)
    configuration = factory.LazyFunction(lambda: MealFrequency(kind=MealFrequencyKind.THREE_A_DAY))
    days = factory.LazyFunction(lambda: ScheduleDays(weekdays=(0, 1, 2, 3, 4)))
    attendee_ids = factory.LazyAttribute(lambda o: (o.workspace.owner.id_,))
    position = 1


class MealScheduleTemplateFactory(factory.Factory):
    class Meta:
        model = MealScheduleTemplate

    name = factory.Sequence(lambda n: f'Schedule template {n}')
    configuration = factory.LazyFunction(lambda: MealFrequency(kind=MealFrequencyKind.THREE_A_DAY))
    days = factory.LazyFunction(lambda: ScheduleDays(weekdays=(0, 1, 2, 3, 4)))
    position = 1


class MealPlanTemplateFactory(factory.Factory):
    class Meta:
        model = MealPlanTemplate

    name = factory.Sequence(lambda n: f'Template {n}')
    workspace = factory.SubFactory(WorkspaceFactory)
    owner_id = factory.SelfAttribute('workspace.owner.id_')
    created_by = factory.SelfAttribute('owner_id')
    cadence = PlanCadence.WEEKLY
    span_days = 7
    schedules = factory.LazyFunction(lambda: (MealScheduleTemplateFactory(),))


class MealPlanMemberFactory(factory.Factory):
    """The non-owner creator of a plan, as its manager; pass ``plan_id=`` and ``user_id=`` for a given plan"""

    class Meta:
        model = MealPlanMember

    plan_id = factory.LazyFunction(lambda: MealPlanFactory().id_)
    user_id = factory.Faker('uuid4', cast_to=None)
    role = PlanRole.PLAN_MANAGER
    source = MemberSource.CREATOR


class MealPlanAccessRequestFactory(factory.Factory):
    """A pending request for the viewer role"""

    class Meta:
        model = MealPlanAccessRequest

    plan_id = factory.LazyFunction(lambda: MealPlanFactory().id_)
    requestor_id = factory.Faker('uuid4', cast_to=None)
    requested_role = PlanRole.PLAN_VIEWER
