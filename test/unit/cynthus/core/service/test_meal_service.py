"""MealService unit tests for the Cynthus project"""

from uuid import UUID

import pytest
from pydantic import ValidationError

from cynthus.core.event import MealEvent, MealEventRequest
from cynthus.core.service import (
    InventoryService,
    LogisticsService,
    MealService,
    ProfileService,
    RecipeService,
    Service,
    ServiceDomain,
    ShoppingService,
)
from cynthus.core.service import meal_service as module

OTHERS = [InventoryService, ProfileService, ShoppingService, LogisticsService, RecipeService]


def test_identity():
    service = MealService()

    assert isinstance(service, Service)
    assert service.id_ == UUID('10000000-1000-1000-1000-100000000006')
    assert module.SERVICE_ID == service.id_
    assert service.name == 'Meal'
    assert service.domain == ServiceDomain.CORE


def test_classes():
    assert MealService.event_class is MealEvent
    assert MealService.event_request_class is MealEventRequest


def test_id_and_name_are_unique_among_the_services():
    others = [service() for service in OTHERS]

    assert MealService().id_ not in {service.id_ for service in others}
    assert MealService().name not in {service.name for service in others}


def test_the_identity_cannot_be_changed():
    service = MealService()

    with pytest.raises(ValidationError):
        service.name = 'Other'

    with pytest.raises(ValidationError):
        service.id_ = service.id_


def test_serializes_to_its_identity():
    assert MealService().model_dump(mode='json') == {
        'id_': '10000000-1000-1000-1000-100000000006', 'name': 'Meal', 'domain': 'core'}
