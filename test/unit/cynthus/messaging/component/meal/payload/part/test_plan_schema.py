"""Tests for cynthus.messaging.component.meal.payload.part.plan_schema (refuse_retired_input)."""

from collections import UserDict
from types import MappingProxyType

import pytest

from cynthus.messaging.component.meal.payload.part.plan_schema import refuse_retired_input

RETIRED = ['frequency', 'series_id', 'horizon']


@pytest.mark.parametrize('data', ['text', None, 5, ['schema_version'], object()])
def test_input_that_is_not_a_dict_is_returned_unchanged(data):
    assert refuse_retired_input(data) is data


@pytest.mark.parametrize('version', [None, 'three', 3.5, [3], ''])
def test_a_missing_or_non_int_schema_version_is_not_checked(version):
    data = {'schema_version': version, 'horizon': 'week'}

    assert refuse_retired_input(data) is data


def test_a_dict_without_a_schema_version_is_returned():
    data = {'horizon': 'week'}

    assert refuse_retired_input(data) is data


@pytest.mark.parametrize('version', [0, 1, 2])
@pytest.mark.parametrize('field', RETIRED)
def test_below_schema_3_a_retired_field_is_allowed(version, field):
    data = {'schema_version': version, field: 'x'}

    assert refuse_retired_input(data) is data


@pytest.mark.parametrize('version', [3, 4, 10])
@pytest.mark.parametrize('field', RETIRED)
def test_schema_3_and_above_refuse_a_retired_field_with_a_value(version, field):
    with pytest.raises(ValueError, match=f'no longer carries {field}'):
        refuse_retired_input({'schema_version': version, field: 'x'})


@pytest.mark.parametrize('field', RETIRED)
@pytest.mark.parametrize('value', ['', {}, 0, False])
def test_a_falsy_value_that_is_not_none_is_refused(field, value):
    with pytest.raises(ValueError):
        refuse_retired_input({'schema_version': 3, field: value})


@pytest.mark.parametrize('field', RETIRED)
def test_schema_3_accepts_a_retired_field_set_to_none(field):
    data = {'schema_version': 3, field: None}

    assert refuse_retired_input(data) is data


def test_schema_3_ignores_unrelated_fields():
    data = {'schema_version': 3, 'future': 'x', 'plan_id': 'p'}

    assert refuse_retired_input(data) is data


@pytest.mark.parametrize('version', ['3', 3.0, '4', ' 3 '])
@pytest.mark.parametrize('field', RETIRED)
def test_a_version_that_converts_to_an_int_of_3_or_more_is_checked(version, field):
    with pytest.raises(ValueError, match=f'no longer carries {field}'):
        refuse_retired_input({'schema_version': version, field: 'x'})


@pytest.mark.parametrize('version', ['2', 2.0])
def test_a_version_that_converts_to_2_passes(version):
    data = {'schema_version': version, 'horizon': 'week'}

    assert refuse_retired_input(data) is data


WRAPPERS = [UserDict, MappingProxyType]


@pytest.mark.parametrize('wrap', WRAPPERS)
@pytest.mark.parametrize('field', RETIRED)
def test_other_mappings_at_schema_3_with_a_retired_field_are_refused(wrap, field):
    with pytest.raises(ValueError, match=f'no longer carries {field}'):
        refuse_retired_input(wrap({'schema_version': 3, field: 'x'}))


@pytest.mark.parametrize('wrap', WRAPPERS)
@pytest.mark.parametrize('values', [
    {'schema_version': 2, 'horizon': 'week'}, {'schema_version': 3, 'horizon': None},
    {'schema_version': 3, 'plan_id': 'p'},
])
def test_other_mappings_that_are_fine_pass_through_unchanged(wrap, values):
    data = wrap(values)

    assert refuse_retired_input(data) is data
