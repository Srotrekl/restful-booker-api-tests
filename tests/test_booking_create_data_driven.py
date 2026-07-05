"""Data-driven booking creation tests — data loaded from JSON and CSV fixtures."""

from __future__ import annotations

from datetime import date, timedelta

import allure
import pytest

from models.booking import CreateBookingResponse
from services.booking_service import BookingService
from tests.helpers import load_csv, load_json

_test_data = load_json("test-data.json")
_valid_bookings = _test_data["valid_bookings"]
_csv_bookings = load_csv("test-data.csv")


@allure.feature("Booking")
@allure.suite("Data-Driven")
class TestBookingCreateDataDriven:

    # ------------------------------------------------------------------
    # JSON-driven: valid booking scenarios
    # ------------------------------------------------------------------
    @pytest.mark.parametrize(
        "booking",
        _valid_bookings,
        ids=[b["description"] for b in _valid_bookings],
    )
    @allure.title("Create booking (JSON): {booking[description]}")
    def test_create_booking_from_json(
        self, booking_service: BookingService, auth_token: str, booking: dict
    ) -> None:
        checkin = date.today()
        checkout = checkin + timedelta(days=3)

        payload = {
            "firstname": booking["firstname"],
            "lastname": booking["lastname"],
            "totalprice": booking["totalprice"],
            "depositpaid": booking["depositpaid"],
            "bookingdates": {
                "checkin": str(checkin),
                "checkout": str(checkout),
            },
        }
        if booking["additionalneeds"]:
            payload["additionalneeds"] = booking["additionalneeds"]

        with allure.step(f"POST /booking — {booking['description']}"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        created = CreateBookingResponse.model_validate(response.json())

        with allure.step("Assert response fields match payload"):
            assert created.booking.firstname == booking["firstname"]
            assert created.booking.lastname == booking["lastname"]
            assert created.booking.totalprice == booking["totalprice"]
            assert created.booking.depositpaid == booking["depositpaid"]

        with allure.step("Cleanup"):
            booking_service.safe_delete(created.bookingid, auth_token)

    # ------------------------------------------------------------------
    # CSV-driven: booking creation scenarios
    # ------------------------------------------------------------------
    @pytest.mark.parametrize(
        "row",
        _csv_bookings,
        ids=[r["description"] for r in _csv_bookings],
    )
    @allure.title("Create booking (CSV): {row[description]}")
    def test_create_booking_from_csv(
        self, booking_service: BookingService, auth_token: str, row: dict
    ) -> None:
        checkin = date.today()
        checkout = checkin + timedelta(days=3)

        payload = {
            "firstname": row["firstname"],
            "lastname": row["lastname"],
            "totalprice": int(row["totalprice"]),
            "depositpaid": row["depositpaid"].lower() == "true",
            "bookingdates": {
                "checkin": str(checkin),
                "checkout": str(checkout),
            },
        }
        if row["additionalneeds"]:
            payload["additionalneeds"] = row["additionalneeds"]

        should_create = row["should_create"].lower() == "true"

        with allure.step(f"POST /booking — {row['description']}"):
            response = booking_service.create_booking_raw(payload)

        if should_create:
            with allure.step("Assert HTTP 200 and valid response"):
                assert response.status_code == 200
                created = CreateBookingResponse.model_validate(response.json())
                assert created.booking.firstname == row["firstname"]
                booking_service.safe_delete(created.bookingid, auth_token)
        else:
            with allure.step("Assert rejection"):
                assert response.status_code != 200
