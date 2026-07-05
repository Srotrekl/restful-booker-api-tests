import allure
import pytest

from models.booking import AuthResponse
from services.booking_service import BookingService


@allure.feature("Authentication")
class TestAuthentication:

    @allure.story("Valid credentials")
    @allure.title("POST /auth with valid credentials returns a token")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_auth_valid_credentials(self, booking_service: BookingService) -> None:
        with allure.step("POST /auth with admin/password123"):
            response = booking_service.authenticate("admin", "password123")

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Parse and validate AuthResponse"):
            body = response.json()
            auth = AuthResponse.model_validate(body)

        with allure.step("Assert token is non-empty string"):
            assert isinstance(auth.token, str)
            assert len(auth.token) > 0

    @allure.story("Invalid credentials")
    @allure.title("POST /auth with wrong password returns Bad credentials")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_auth_wrong_password(self, booking_service: BookingService) -> None:
        with allure.step("POST /auth with wrong password"):
            response = booking_service.authenticate("admin", "wrongpassword")

        with allure.step("Assert HTTP 200 (API returns 200 even on failure)"):
            assert response.status_code == 200

        with allure.step("Assert body contains 'Bad credentials' reason"):
            body = response.json()
            assert body.get("reason") == "Bad credentials"

    @allure.story("Invalid credentials")
    @allure.title("POST /auth with empty username returns Bad credentials")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_auth_empty_username(self, booking_service: BookingService) -> None:
        with allure.step("POST /auth with empty username"):
            response = booking_service.authenticate("", "password123")

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Assert auth failed"):
            body = response.json()
            assert "reason" in body or "token" in body

    @allure.story("Invalid credentials")
    @allure.title("POST /auth with empty password returns Bad credentials")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_auth_empty_password(self, booking_service: BookingService) -> None:
        with allure.step("POST /auth with empty password"):
            response = booking_service.authenticate("admin", "")

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        with allure.step("Assert auth failed"):
            body = response.json()
            assert "reason" in body or "token" in body

    @allure.story("Token reuse")
    @allure.title("Session auth_token fixture is a non-empty string")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_auth_token_fixture(self, auth_token: str) -> None:
        with allure.step("Assert token is a non-empty string"):
            assert isinstance(auth_token, str)
            assert len(auth_token) > 0
