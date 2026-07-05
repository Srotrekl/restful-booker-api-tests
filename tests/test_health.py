import allure
import pytest

from services.booking_service import BookingService


@allure.feature("Health")
class TestHealthCheck:

    @allure.story("Ping endpoint")
    @allure.title("GET /ping returns 201 Created")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_ping_returns_201(self, booking_service: BookingService) -> None:
        with allure.step("Send GET /ping request"):
            response = booking_service.ping()

        with allure.step("Assert status code is 201"):
            assert response.status_code == 201, (
                f"Expected 201 but got {response.status_code}"
            )

    @allure.story("Ping endpoint")
    @allure.title("GET /ping response body contains 'Created'")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_ping_response_body(self, booking_service: BookingService) -> None:
        with allure.step("Send GET /ping request"):
            response = booking_service.ping()

        with allure.step("Assert response text contains 'Created'"):
            assert "Created" in response.text
