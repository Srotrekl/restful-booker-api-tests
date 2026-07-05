import allure
import pytest

from models.booking import BookingIdItem, BookingResponse, CreateBookingResponse
from services.booking_service import BookingService


@allure.feature("Booking")
@allure.story("Read booking")
class TestReadBooking:

    @allure.title("GET /booking returns a list of booking IDs")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_get_all_bookings_returns_list(
        self, booking_service: BookingService
    ) -> None:
        with allure.step("GET /booking"):
            response = booking_service.get_bookings()

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Assert response is a non-empty list of bookingid objects"):
            body = response.json()
            assert isinstance(body, list)
            assert len(body) > 0
            for item in body:
                BookingIdItem.model_validate(item)

    @allure.title("GET /booking/{id} for existing booking returns correct data")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_get_single_booking(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        booking_id = created_booking.bookingid

        with allure.step(f"GET /booking/{booking_id}"):
            response = booking_service.get_booking(booking_id)

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Parse and validate BookingResponse"):
            booking = BookingResponse.model_validate(response.json())

        with allure.step("Assert fields match created booking"):
            assert booking.firstname == created_booking.booking.firstname
            assert booking.lastname == created_booking.booking.lastname
            assert booking.totalprice == created_booking.booking.totalprice
            assert booking.depositpaid == created_booking.booking.depositpaid

    @allure.title("GET /booking with firstname filter returns matching bookings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_get_bookings_filter_by_firstname(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        target_name = created_booking.booking.firstname

        with allure.step(f"GET /booking?firstname={target_name}"):
            response = booking_service.get_bookings(firstname=target_name)

        with allure.step("Assert HTTP 200 and list returned"):
            assert response.status_code == 200
            body = response.json()
            assert isinstance(body, list)

        with allure.step("Assert created booking appears in results"):
            ids = [item["bookingid"] for item in body]
            assert created_booking.bookingid in ids, (
                f"Expected booking {created_booking.bookingid} in filtered results. "
                f"Got IDs: {ids}"
            )

    @allure.title("GET /booking with lastname filter returns matching bookings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_get_bookings_filter_by_lastname(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        target_name = created_booking.booking.lastname

        with allure.step(f"GET /booking?lastname={target_name}"):
            response = booking_service.get_bookings(lastname=target_name)

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200
            body = response.json()
            assert isinstance(body, list)

        with allure.step("Assert created booking appears in filtered results"):
            ids = [item["bookingid"] for item in body]
            assert created_booking.bookingid in ids

    @allure.title("GET /booking/{id} with non-existent ID returns 404")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_booking_not_found(self, booking_service: BookingService) -> None:
        non_existent_id = 999_999_999

        with allure.step(f"GET /booking/{non_existent_id}"):
            response = booking_service.get_booking(non_existent_id)

        with allure.step("Assert 404 Not Found"):
            assert response.status_code == 404

    @allure.title("GET /booking/{id} with string ID returns 4xx")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_booking_invalid_string_id(
        self, booking_service: BookingService
    ) -> None:
        with allure.step("GET /booking/not_a_number"):
            response = booking_service.get_booking("not_a_number")  # type: ignore[arg-type]

        with allure.step("Assert 4xx response"):
            assert response.status_code in (400, 404, 422)

    @allure.title("GET /booking with checkin/checkout date filters")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_get_bookings_filter_by_dates(
        self,
        booking_service: BookingService,
        created_booking: CreateBookingResponse,
    ) -> None:
        checkin = str(created_booking.booking.bookingdates.checkin)
        checkout = str(created_booking.booking.bookingdates.checkout)

        with allure.step(f"GET /booking?checkin={checkin}&checkout={checkout}"):
            response = booking_service.get_bookings(checkin=checkin, checkout=checkout)

        with allure.step("Assert HTTP 200 and list"):
            assert response.status_code == 200
            assert isinstance(response.json(), list)
