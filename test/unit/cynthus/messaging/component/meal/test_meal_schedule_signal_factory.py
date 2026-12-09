"""Tests for MealScheduleSignalFactory (cynthus-shared issue 201).

The factory is assumed to mirror MealPlanSignalFactory: a class with build(kind, **overrides) and one class method per
message (created, updated, deleted), exported from cynthus.messaging.test.factory.meal.message.
"""

import pytest

from cynthus.messaging.component.meal import (
    MealScheduleCreatedMessage,
    MealScheduleDeletedMessage,
    MealScheduleUpdatedMessage,
)

KINDS = {'created': MealScheduleCreatedMessage, 'updated': MealScheduleUpdatedMessage,
         'deleted': MealScheduleDeletedMessage}


@pytest.fixture(scope='module')
def factory(import_or_xfail):
    return getattr(import_or_xfail('cynthus.messaging.test.factory.meal.message'), 'MealScheduleSignalFactory')


@pytest.mark.parametrize('kind, message', KINDS.items())
def test_each_kind_builds_its_message(factory, kind, message):
    built = getattr(factory, kind)()

    assert isinstance(built, message)
    assert built.event_type == f'public.meal.schedule.{kind}'


@pytest.mark.parametrize('kind', KINDS)
def test_build_by_kind_matches_the_class_method(factory, kind):
    assert type(factory.build(kind)) is type(getattr(factory, kind)())


@pytest.mark.parametrize('kind', KINDS)
def test_each_message_round_trips_through_json(factory, kind):
    built = getattr(factory, kind)()

    assert type(built).model_validate_json(built.model_dump_json()) == built


def test_overrides_apply_to_the_payload(factory):
    assert factory.created(position=3).payload.position == 3
    assert factory.updated(updated_fields=['place_id'], place_id='x').payload.place_id == 'x'
    assert factory.deleted(schedule_id='s-9').payload.schedule_id == 's-9'


def test_an_invalid_override_is_refused(factory):
    with pytest.raises(ValueError):
        factory.created(position=0)


def test_an_unknown_kind_is_refused(factory):
    with pytest.raises(KeyError):
        factory.build('requested')


def test_the_default_payloads_use_schema_one(factory):
    assert all(getattr(factory, kind)().payload.schema_version == 1 for kind in KINDS)
