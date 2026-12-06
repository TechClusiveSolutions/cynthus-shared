"""PlanDuration unit tests for the Cynthus project (AC1)"""

from datetime import date

import pytest
from pydantic import ValidationError

from cynthus.core.resource import InvalidPlanDuration, MealPlanFeature, PlanDuration, PlanDurationKind


@pytest.mark.parametrize('start, end', [
    (date(2026, 12, 7), date(2026, 12, 13)),
    (date(2026, 12, 28), date(2027, 1, 3)),
    (date(2028, 2, 27), date(2028, 3, 4)),
])
def test_a_week_ends_six_days_later(start, end):
    assert PlanDuration(kind='week').end_date(start) == end


@pytest.mark.parametrize('start, end', [
    (date(2026, 2, 15), date(2026, 3, 14)),
    (date(2026, 1, 31), date(2026, 2, 28)),
    (date(2028, 1, 31), date(2028, 2, 29)),
    (date(2026, 1, 1), date(2026, 1, 31)),
    (date(2026, 12, 15), date(2027, 1, 14)),
    (date(2026, 3, 31), date(2026, 4, 30)),
    (date(2026, 1, 30), date(2026, 2, 28)),
    (date(2028, 1, 30), date(2028, 2, 29)),
])
def test_a_month_ends_the_day_before_the_same_day_of_the_next_month(start, end):
    assert PlanDuration(kind='month').end_date(start) == end


@pytest.mark.parametrize('start, end', [
    (date(2026, 3, 10), date(2027, 3, 9)),
    (date(2028, 2, 29), date(2029, 2, 28)),
    (date(2027, 3, 1), date(2028, 2, 29)),
    (date(2026, 1, 1), date(2026, 12, 31)),
])
def test_a_year_ends_the_day_before_the_same_day_next_year(start, end):
    assert PlanDuration(kind='year').end_date(start) == end


@pytest.mark.parametrize('days, end', [(1, date(2026, 12, 7)), (14, date(2026, 12, 20)), (366, date(2027, 12, 7))])
def test_custom_ends_after_its_days(days, end):
    assert PlanDuration(kind='custom', days=days).end_date(date(2026, 12, 7)) == end


@pytest.mark.parametrize('kind', ['week', 'month', 'year'])
def test_predefined_kinds_have_no_days(kind):
    duration = PlanDuration(kind=kind)

    assert duration.kind == PlanDurationKind(kind)
    assert duration.days is None


@pytest.mark.parametrize('changes', [
    {'kind': 'custom', 'days': 0},
    {'kind': 'custom', 'days': 367},
    {'kind': 'custom', 'days': -1},
    {'kind': 'custom'},
    {'kind': 'custom', 'days': None},
    {'kind': 'week', 'days': 7},
    {'kind': 'month', 'days': 30},
    {'kind': 'year', 'days': 1},
])
def test_invalid_durations_are_refused(changes):
    with pytest.raises(ValidationError) as raised:
        PlanDuration(**changes)

    _assert_rule(raised, InvalidPlanDuration)


@pytest.mark.parametrize('days', [0, 367])
def test_custom_days_out_of_range_are_refused_by_the_rule(days):
    with pytest.raises(ValidationError) as raised:
        PlanDuration(kind='custom', days=days)

    _assert_rule(raised, InvalidPlanDuration)


def test_days_true_is_refused():
    with pytest.raises(ValidationError):
        PlanDuration(kind='custom', days=True)


@pytest.mark.parametrize('kind', ['day', 'two_weeks', '', None])
def test_unknown_kinds_are_refused(kind):
    with pytest.raises(ValidationError):
        PlanDuration(kind=kind)


def test_days_must_be_a_whole_number():
    with pytest.raises(ValidationError):
        PlanDuration(kind='custom', days='many')


def test_invalid_plan_duration_is_a_value_error():
    assert issubclass(InvalidPlanDuration, ValueError)


def test_custom_is_advanced_and_needs_the_custom_duration_feature():
    duration = PlanDuration(kind='custom', days=3)

    assert duration.is_advanced is True
    assert duration.required_feature == MealPlanFeature.CUSTOM_DURATION


@pytest.mark.parametrize('kind', ['week', 'month', 'year'])
def test_standard_kinds_are_not_advanced(kind):
    duration = PlanDuration(kind=kind)

    assert duration.is_advanced is False
    assert duration.required_feature is None


def test_is_frozen():
    with pytest.raises(ValidationError):
        PlanDuration(kind='week').kind = PlanDurationKind.MONTH


def _assert_rule(raised, error_class):
    """The first error is a value error raised by the named rule"""

    error = raised.value.errors()[0]

    assert error['type'] == 'value_error'
    assert isinstance(error['ctx']['error'], error_class)


@pytest.mark.parametrize('duration', [
    PlanDuration(kind='week'),
    PlanDuration(kind='month'),
    PlanDuration(kind='year'),
    PlanDuration(kind='custom', days=366),
])
def test_an_end_past_the_last_supported_date_is_refused(duration):
    with pytest.raises(InvalidPlanDuration, match='last supported date'):
        duration.end_date(date(9999, 12, 31))


@pytest.mark.parametrize('kind, days, start, end', [
    ('week', None, date(9999, 12, 1), date(9999, 12, 7)),
    ('week', None, date(9999, 12, 25), date(9999, 12, 31)),
    ('month', None, date(9999, 11, 30), date(9999, 12, 29)),
    ('month', None, date(9999, 12, 1), date(9999, 12, 31)),
    ('month', None, date(9999, 1, 31), date(9999, 2, 28)),
    ('year', None, date(9998, 2, 28), date(9999, 2, 27)),
    ('year', None, date(9999, 1, 1), date(9999, 12, 31)),
    ('custom', 1, date(9999, 12, 31), date(9999, 12, 31)),
    ('custom', 2, date(9999, 12, 30), date(9999, 12, 31)),
    ('custom', 366, date(9998, 12, 31), date(9999, 12, 31)),
])
def test_a_period_that_ends_by_the_last_supported_date_is_accepted(kind, days, start, end):
    duration = PlanDuration(kind=kind, days=days) if days else PlanDuration(kind=kind)

    assert duration.end_date(start) == end


@pytest.mark.parametrize('kind, days, start', [
    ('week', None, date(9999, 12, 26)),
    ('week', None, date(9999, 12, 31)),
    ('month', None, date(9999, 12, 2)),
    ('month', None, date(9999, 12, 31)),
    ('year', None, date(9999, 1, 2)),
    ('year', None, date(9999, 12, 31)),
    ('custom', 2, date(9999, 12, 31)),
    ('custom', 366, date(9999, 1, 1)),
])
def test_a_period_that_ends_after_the_last_supported_date_is_refused(kind, days, start):
    duration = PlanDuration(kind=kind, days=days) if days else PlanDuration(kind=kind)

    with pytest.raises(InvalidPlanDuration, match='last supported date'):
        duration.end_date(start)
