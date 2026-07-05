from __future__ import annotations

import pytest
from faker import Faker

from models.booking import CreateBookingResponse
from services.booking_service import BookingService
from utils.data_factory import make_booking


# ---------------------------------------------------------------------------
# Session-scoped fixtures  (created once per test run)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def booking_service() -> BookingService:
    """
    A single BookingService instance shared across the entire test session.
    The underlying requests.Session reuses TCP connections to the remote host.
    """
    service = BookingService()
    yield service
    service.close()


@pytest.fixture(scope="session")
def auth_token(booking_service: BookingService) -> str:
    """
    Authenticate once per session and cache the token.
    All write operations (PUT, PATCH, DELETE) receive this fixture.
    """
    return booking_service.get_token()


# ---------------------------------------------------------------------------
# Function-scoped fixtures  (created fresh for each test)
# ---------------------------------------------------------------------------


@pytest.fixture
def faker() -> Faker:
    """
    A Faker instance seeded differently per test.
    Tests that need deterministic data should set their own seed.
    """
    return Faker()


@pytest.fixture
def created_booking(
    booking_service: BookingService, auth_token: str, faker: Faker
) -> CreateBookingResponse:
    """
    Creates a booking before the test and deletes it after, regardless of
    test outcome. Tests that exercise DELETE should use this fixture so the
    cleanup step is graceful (safe_delete ignores 404/405).

    Returns the full CreateBookingResponse (bookingid + booking).
    """
    booking_data = make_booking(faker=faker)
    response = booking_service.create_booking(booking_data)
    assert response.status_code == 200, (
        f"Fixture setup failed: could not create booking. "
        f"Status: {response.status_code}, Body: {response.text}"
    )
    create_response = CreateBookingResponse.model_validate(response.json())

    yield create_response

    booking_service.safe_delete(create_response.bookingid, auth_token)
