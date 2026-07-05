from __future__ import annotations

from datetime import date, timedelta

import allure
import pytest
from faker import Faker

from models.booking import CreateBookingResponse
from services.booking_service import BookingService
from utils.data_factory import make_booking, make_booking_raw_dict


@allure.feature("Booking")
@allure.story("Create booking")
class TestCreateBooking:

    @allure.title("POST /booking with full valid payload returns 200 and bookingid")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_create_booking_returns_200(
        self,
        booking_service: BookingService,
        auth_token: str,
        faker: Faker,
    ) -> None:
        booking_data = make_booking(faker=faker)

        with allure.step("POST /booking"):
            response = booking_service.create_booking(booking_data)

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        create_response = CreateBookingResponse.model_validate(response.json())

        with allure.step("Assert bookingid is a positive integer"):
            assert isinstance(create_response.bookingid, int)
            assert create_response.bookingid > 0

        with allure.step("Cleanup: delete created booking"):
            booking_service.safe_delete(create_response.bookingid, auth_token)

    @allure.title("POST /booking response body matches sent payload")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_create_booking_response_matches_payload(
        self,
        booking_service: BookingService,
        auth_token: str,
        faker: Faker,
    ) -> None:
        booking_data = make_booking(faker=faker)

        with allure.step("POST /booking"):
            response = booking_service.create_booking(booking_data)

        assert response.status_code == 200
        create_response = CreateBookingResponse.model_validate(response.json())

        with allure.step("Assert each field matches the sent payload"):
            b = create_response.booking
            assert b.firstname == booking_data.firstname
            assert b.lastname == booking_data.lastname
            assert b.totalprice == booking_data.totalprice
            assert b.depositpaid == booking_data.depositpaid
            assert b.bookingdates.checkin == booking_data.bookingdates.checkin
            assert b.bookingdates.checkout == booking_data.bookingdates.checkout

        with allure.step("Cleanup"):
            booking_service.safe_delete(create_response.bookingid, auth_token)

    @allure.title("POST /booking without additionalneeds field succeeds")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_create_booking_without_additional_needs(
        self,
        booking_service: BookingService,
        auth_token: str,
        faker: Faker,
    ) -> None:
        booking_data = make_booking(faker=faker, include_additionalneeds=False)

        with allure.step("POST /booking (no additionalneeds)"):
            response = booking_service.create_booking(booking_data)

        assert response.status_code == 200
        create_response = CreateBookingResponse.model_validate(response.json())

        with allure.step("Cleanup"):
            booking_service.safe_delete(create_response.bookingid, auth_token)

    @allure.title("POST /booking with missing required field returns error")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_create_booking_missing_required_field(
        self,
        booking_service: BookingService,
    ) -> None:
        payload = make_booking_raw_dict()
        del payload["firstname"]

        with allure.step("POST /booking with missing firstname"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Assert non-200 response"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code != 200, (
                f"Expected error but got 200. Body: {response.text}"
            )

    @allure.title("POST /booking with wrong totalprice type")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_create_booking_wrong_price_type(
        self,
        booking_service: BookingService,
    ) -> None:
        payload = make_booking_raw_dict(totalprice="not_a_number")

        with allure.step("POST /booking with string totalprice"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Record API behavior"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (200, 400, 422, 500)

    @allure.title("POST /booking with very long firstname (500 chars)")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.edge_case
    def test_create_booking_very_long_firstname(
        self,
        booking_service: BookingService,
        auth_token: str,
    ) -> None:
        long_name = "A" * 500
        payload = make_booking_raw_dict(firstname=long_name)

        with allure.step("POST /booking with 500-char firstname"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Record API behavior"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (200, 400, 413, 422, 500)
            if response.status_code == 200:
                created = CreateBookingResponse.model_validate(response.json())
                booking_service.safe_delete(created.bookingid, auth_token)

    @allure.title("POST /booking with checkout before checkin")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.edge_case
    def test_create_booking_checkout_before_checkin(
        self,
        booking_service: BookingService,
    ) -> None:
        payload = make_booking_raw_dict(
            bookingdates={
                "checkin": str(date.today() + timedelta(days=5)),
                "checkout": str(date.today()),
            }
        )

        with allure.step("POST /booking with checkout before checkin"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Record API behavior (API may accept or reject)"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (200, 400, 422, 500)

    @allure.title("POST /booking with negative totalprice")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.edge_case
    def test_create_booking_negative_price(
        self,
        booking_service: BookingService,
    ) -> None:
        payload = make_booking_raw_dict(totalprice=-1)

        with allure.step("POST /booking with totalprice=-1"):
            response = booking_service.create_booking_raw(payload)

        with allure.step("Record API behavior"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (200, 400, 422, 500)
