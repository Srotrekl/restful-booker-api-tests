import allure
import pytest
from faker import Faker

from models.booking import BookingResponse, CreateBookingResponse, PartialBookingRequest
from services.booking_service import BookingService
from utils.data_factory import make_booking, make_booking_raw_dict


@allure.feature("Booking")
@allure.story("Update booking")
class TestUpdateBooking:

    # ------------------------------------------------------------------
    # PUT (full update)
    # ------------------------------------------------------------------

    @allure.title("PUT /booking/{id} with valid token updates all fields")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_full_update_booking(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
        faker: Faker,
    ) -> None:
        booking_id = created_booking.bookingid
        updated_data = make_booking(faker=faker)

        with allure.step(f"PUT /booking/{booking_id}"):
            response = booking_service.update_booking(
                booking_id, updated_data, auth_token
            )

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Validate response body"):
            booking = BookingResponse.model_validate(response.json())

        with allure.step("Assert updated fields match sent data"):
            assert booking.firstname == updated_data.firstname
            assert booking.lastname == updated_data.lastname
            assert booking.totalprice == updated_data.totalprice
            assert booking.depositpaid == updated_data.depositpaid

    @allure.title("PUT /booking/{id} without auth token returns 403")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_full_update_without_auth(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
        faker: Faker,
    ) -> None:
        booking_id = created_booking.bookingid
        updated_data = make_booking(faker=faker)

        with allure.step(f"PUT /booking/{booking_id} with invalid token"):
            response = booking_service.update_booking(
                booking_id, updated_data, token="invalid_token"
            )

        with allure.step("Assert 403 Forbidden"):
            assert response.status_code == 403

    @allure.title("PUT /booking/{id} with non-existent ID returns 404 or 405")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_full_update_nonexistent_booking(
        self,
        booking_service: BookingService,
        auth_token: str,
        faker: Faker,
    ) -> None:
        updated_data = make_booking(faker=faker)

        with allure.step("PUT /booking/999999999"):
            response = booking_service.update_booking(
                999_999_999, updated_data, auth_token
            )

        with allure.step("Assert error status code"):
            assert response.status_code in (404, 405)

    @allure.title("PUT /booking/{id} with missing required field returns error")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_full_update_missing_required_field(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
    ) -> None:
        payload = make_booking_raw_dict()
        del payload["lastname"]

        with allure.step(f"PUT /booking/{created_booking.bookingid} missing lastname"):
            response = booking_service.update_booking_raw(
                created_booking.bookingid, payload, auth_token
            )

        with allure.step("Assert error status"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (400, 422, 500)

    # ------------------------------------------------------------------
    # PATCH (partial update)
    # ------------------------------------------------------------------

    @allure.title("PATCH /booking/{id} updates only specified fields")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_partial_update_booking(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
        faker: Faker,
    ) -> None:
        booking_id = created_booking.bookingid
        new_first = faker.first_name()
        new_price = faker.random_int(min=100, max=999)

        partial = PartialBookingRequest(firstname=new_first, totalprice=new_price)

        with allure.step(f"PATCH /booking/{booking_id}"):
            response = booking_service.partial_update_booking(
                booking_id, partial, auth_token
            )

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Assert patched fields are updated"):
            updated = BookingResponse.model_validate(response.json())
            assert updated.firstname == new_first
            assert updated.totalprice == new_price

        with allure.step("Assert unpatched fields are unchanged"):
            assert updated.lastname == created_booking.booking.lastname
            assert updated.depositpaid == created_booking.booking.depositpaid

    @allure.title("PATCH /booking/{id} without auth returns 403")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_partial_update_without_auth(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
        faker: Faker,
    ) -> None:
        partial = PartialBookingRequest(firstname=faker.first_name())

        with allure.step(f"PATCH /booking/{created_booking.bookingid} invalid token"):
            response = booking_service.partial_update_booking(
                created_booking.bookingid, partial, token="bad_token"
            )

        with allure.step("Assert 403 Forbidden"):
            assert response.status_code == 403

    @allure.title("PATCH /booking/{id} with empty firstname edge case")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.edge_case
    def test_partial_update_empty_firstname(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
    ) -> None:
        payload = {"firstname": ""}

        with allure.step("PATCH with empty firstname bypassing Pydantic validation"):
            response = booking_service.session.patch(
                f"{booking_service.base_url}/booking/{created_booking.bookingid}",
                json=payload,
                headers={"Cookie": f"token={auth_token}"},
            )

        with allure.step("Record API behavior"):
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert response.status_code in (200, 400, 422, 500)
