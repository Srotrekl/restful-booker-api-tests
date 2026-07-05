import allure
import pytest

from models.booking import CreateBookingResponse
from services.booking_service import BookingService


@allure.feature("Booking")
@allure.story("Delete booking")
class TestDeleteBooking:

    @allure.title("DELETE /booking/{id} with valid token returns 201")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_delete_booking_returns_201(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"DELETE /booking/{booking_id}"):
            response = booking_service.delete_booking(booking_id, auth_token)

        with allure.step("Assert HTTP 201 Created"):
            assert response.status_code == 201

    @allure.title("After DELETE, GET /booking/{id} returns 404")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_deleted_booking_not_found(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"DELETE /booking/{booking_id}"):
            del_response = booking_service.delete_booking(booking_id, auth_token)
            assert del_response.status_code == 201

        with allure.step(f"GET /booking/{booking_id} after delete"):
            get_response = booking_service.get_booking(booking_id)

        with allure.step("Assert 404 Not Found"):
            assert get_response.status_code == 404

    @allure.title("DELETE /booking/{id} without auth token returns 403")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.negative
    def test_delete_booking_no_auth(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"DELETE /booking/{booking_id} without auth"):
            response = booking_service.delete_booking_no_auth(booking_id)

        with allure.step("Assert 403 Forbidden"):
            assert response.status_code == 403

    @allure.title("DELETE /booking/{id} with invalid token returns 403")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_delete_booking_invalid_token(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"DELETE /booking/{booking_id} with bad token"):
            response = booking_service.delete_booking(booking_id, "invalid_token_xyz")

        with allure.step("Assert 403 Forbidden"):
            assert response.status_code == 403

    @allure.title("DELETE /booking/{id} for non-existent ID returns 404 or 405")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_delete_nonexistent_booking(
        self,
        booking_service: BookingService,
        auth_token: str,
    ) -> None:
        with allure.step("DELETE /booking/999999999"):
            response = booking_service.delete_booking(999_999_999, auth_token)

        with allure.step("Assert error status (404 or 405)"):
            assert response.status_code in (404, 405)

    @allure.title("Double DELETE returns 405 or 404 on second attempt")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.edge_case
    def test_double_delete(
        self,
        booking_service: BookingService,
        auth_token: str,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"First DELETE /booking/{booking_id}"):
            first = booking_service.delete_booking(booking_id, auth_token)
            assert first.status_code == 201

        with allure.step(f"Second DELETE /booking/{booking_id}"):
            second = booking_service.delete_booking(booking_id, auth_token)

        with allure.step("Assert second delete returns 405 or 404"):
            assert second.status_code in (404, 405)
