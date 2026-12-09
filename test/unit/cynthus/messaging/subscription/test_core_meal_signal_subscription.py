"""Tests for cynthus.messaging.subscription.core_meal_signal_subscription."""

import pytest

MODULE = 'cynthus.messaging.subscription.core_meal_signal_subscription'


@pytest.fixture(scope='module')
def subscription_class(import_or_xfail):
    return getattr(import_or_xfail(MODULE), 'CoreMealSignalSubscription')


def test_is_a_public_subscription(subscription_class, import_or_xfail):
    base = import_or_xfail('cynthus.messaging.subscription.public_subscription').PublicSubscription

    assert issubclass(subscription_class, base)


def test_declares_the_subscription_name(subscription_class):
    assert subscription_class.name == 'cynthus-sub-core-meal'


def test_can_be_created_without_arguments(subscription_class):
    assert subscription_class().name == 'cynthus-sub-core-meal'


def test_name_follows_the_core_naming_convention(subscription_class):
    assert subscription_class().name.startswith('cynthus-sub-core-')


def test_subscribes_to_the_public_topic(subscription_class):
    assert subscription_class().topic.name == 'cynthus-events-topic'


def test_the_name_can_still_be_overridden(subscription_class):
    assert subscription_class(name='custom').name == 'custom'
