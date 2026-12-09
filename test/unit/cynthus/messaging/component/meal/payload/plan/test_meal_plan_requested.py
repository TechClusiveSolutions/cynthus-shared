"""Tests for cynthus.messaging.component.meal.payload.plan.meal_plan_requested (MealPlanRequestedPayload)."""

import pytest
from pydantic import ValidationError

from cynthus.messaging.common.signal.payload import SignalPayload

MODULE = 'cynthus.messaging.component.meal.payload.plan.meal_plan_requested'
PLAN_OPERATIONS = [
    'create', 'get', 'list', 'update', 'delete', 'template_create', 'template_get', 'template_list',
    'template_update', 'template_delete', 'template_from_plan', 'plan_from_template', 'access_request',
    'access_answer', 'access_change', 'access_revoke', 'access_leave', 'members_list',
]
SCHEDULE_OPERATIONS = ['create_schedule', 'get_schedule', 'list_schedules', 'update_schedule', 'delete_schedule']
NEEDS_SCHEDULE_ID = ['get_schedule', 'update_schedule', 'delete_schedule']
NEEDS_DATA = ['create_schedule', 'update_schedule']


@pytest.fixture(scope='module')
def payload_class(import_or_xfail):
    return getattr(import_or_xfail(MODULE), 'MealPlanRequestedPayload')


def schedule(operation, **overrides):
    values = {'schema_version': 2, 'operation': operation, 'plan_id': 'p-1'}

    if operation in NEEDS_SCHEDULE_ID:
        values['schedule_id'] = 's-1'

    if operation in NEEDS_DATA:
        values['data'] = {'position': 1}

    values.update(overrides)

    return values


def test_is_a_signal_payload(payload_class):
    assert issubclass(payload_class, SignalPayload)


def test_defaults(payload_class):
    body = payload_class(operation='list')

    assert (body.schema_version, body.plan_id, body.schedule_id, body.filters, body.data) == (1, None, None, {}, {})


@pytest.mark.parametrize('operation', PLAN_OPERATIONS)
def test_the_existing_plan_operations_still_build(payload_class, operation):
    assert payload_class(operation=operation).operation == operation


@pytest.mark.parametrize('operation', PLAN_OPERATIONS)
def test_plan_operations_build_at_a_higher_schema_too(payload_class, operation):
    assert payload_class(schema_version=2, operation=operation).operation == operation


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
def test_each_schedule_operation_builds_with_its_required_fields(payload_class, operation):
    body = payload_class(**schedule(operation))

    assert (body.operation, body.plan_id) == (operation, 'p-1')


def test_list_schedules_needs_only_the_plan(payload_class):
    body = payload_class(**schedule('list_schedules'))

    assert (body.schedule_id, body.data) == (None, {})


def test_list_schedules_accepts_filters(payload_class):
    assert payload_class(**schedule('list_schedules', filters={'place_id': 'x'})).filters == {'place_id': 'x'}


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
def test_a_schedule_operation_at_schema_1_is_refused(payload_class, operation):
    with pytest.raises(ValueError, match='schema_version'):
        payload_class(**schedule(operation, schema_version=1))


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
def test_a_schedule_operation_without_the_schema_version_is_refused(payload_class, operation):
    values = schedule(operation)
    del values['schema_version']

    with pytest.raises(ValueError, match='schema_version'):
        payload_class(**values)


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
def test_a_schedule_operation_at_a_later_schema_builds(payload_class, operation):
    assert payload_class(**schedule(operation, schema_version=3)).operation == operation


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
@pytest.mark.parametrize('plan_id', [None, ''])
def test_a_schedule_operation_needs_a_plan(payload_class, operation, plan_id):
    with pytest.raises(ValueError, match='plan_id'):
        payload_class(**schedule(operation, plan_id=plan_id))


@pytest.mark.parametrize('operation', SCHEDULE_OPERATIONS)
def test_a_schedule_operation_without_the_plan_key_is_refused(payload_class, operation):
    values = schedule(operation)
    del values['plan_id']

    with pytest.raises(ValueError, match='plan_id'):
        payload_class(**values)


@pytest.mark.parametrize('operation', NEEDS_SCHEDULE_ID)
@pytest.mark.parametrize('schedule_id', [None, ''])
def test_get_update_and_delete_need_a_schedule(payload_class, operation, schedule_id):
    with pytest.raises(ValueError, match='schedule_id'):
        payload_class(**schedule(operation, schedule_id=schedule_id))


@pytest.mark.parametrize('operation', NEEDS_DATA)
def test_create_and_update_need_non_empty_data(payload_class, operation):
    with pytest.raises(ValueError, match='data'):
        payload_class(**schedule(operation, data={}))


@pytest.mark.parametrize('operation', NEEDS_DATA)
def test_data_of_none_fails_the_type_check(payload_class, operation):
    with pytest.raises(ValidationError, match='data'):
        payload_class(**schedule(operation, data=None))


def test_create_schedule_without_the_data_key_is_refused(payload_class):
    values = schedule('create_schedule')
    del values['data']

    with pytest.raises(ValueError, match='data'):
        payload_class(**values)


def test_create_schedule_needs_no_schedule_id(payload_class):
    assert payload_class(**schedule('create_schedule')).schedule_id is None


@pytest.mark.parametrize('operation', ['get_schedule', 'delete_schedule'])
def test_get_and_delete_need_no_data(payload_class, operation):
    assert payload_class(**schedule(operation)).data == {}


@pytest.mark.parametrize('operation', ['create_schedule', 'list_schedules'])
def test_create_and_list_schedules_refuse_a_schedule_id(payload_class, operation):
    with pytest.raises(ValueError, match='schedule_id'):
        payload_class(**schedule(operation, schedule_id='s-1'))


@pytest.mark.parametrize('operation', NEEDS_SCHEDULE_ID)
def test_get_update_and_delete_accept_a_schedule_id(payload_class, operation):
    assert payload_class(**schedule(operation, schedule_id='s-2')).schedule_id == 's-2'


@pytest.mark.parametrize('operation', PLAN_OPERATIONS)
def test_a_plan_operation_refuses_a_schedule_id(payload_class, operation):
    with pytest.raises(ValueError, match='schedule_id'):
        payload_class(operation=operation, schedule_id='s-1')


@pytest.mark.parametrize('operation', PLAN_OPERATIONS)
def test_a_plan_operation_refuses_a_schedule_id_at_a_higher_schema(payload_class, operation):
    with pytest.raises(ValueError, match='schedule_id'):
        payload_class(schema_version=2, operation=operation, schedule_id='s-1')


def test_a_plan_operation_accepts_no_schedule_id(payload_class):
    assert payload_class(operation='get', plan_id='p-1', schedule_id=None).schedule_id is None


@pytest.mark.parametrize('operation', ['share', 'create_schedules', 'schedule_create', '', None, 7])
def test_unknown_operations_are_refused(payload_class, operation):
    with pytest.raises(ValidationError):
        payload_class(schema_version=2, operation=operation)


def test_the_operation_is_required(payload_class):
    with pytest.raises(ValidationError):
        payload_class(schema_version=2)


def test_schema_version_must_be_at_least_one(payload_class):
    with pytest.raises(ValidationError):
        payload_class(operation='list', schema_version=0)


@pytest.mark.parametrize('field, value', [('plan_id', [1]), ('schedule_id', [1]), ('filters', 'x'), ('data', 'x')])
def test_wrong_types_are_refused(payload_class, field, value):
    with pytest.raises(ValidationError):
        payload_class(operation='list', **{field: value})


def test_json_round_trip_preserves_a_schedule_request(payload_class):
    body = payload_class(**schedule('update_schedule'))

    assert payload_class.model_validate_json(body.model_dump_json()) == body
