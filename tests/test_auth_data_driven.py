"""Data-driven authentication tests — credentials loaded from JSON fixture."""

import allure
import pytest

from services.booking_service import BookingService
from tests.helpers import load_json

_test_data = load_json("test-data.json")
_credentials = _test_data["auth_credentials"]


@allure.feature("Authentication")
@allure.suite("Data-Driven")
class TestAuthDataDriven:
    """Auth scenarios driven by tests/fixtures/test-data.json."""

    @pytest.mark.parametrize(
        "cred",
        _credentials,
        ids=[c["description"] for c in _credentials],
    )
    @allure.title("Auth: {cred[description]}")
    def test_auth_from_json(self, booking_service: BookingService, cred: dict) -> None:
        with allure.step(
            f"POST /auth with '{cred['username']}' / '{cred['password']}'"
        ):
            response = booking_service.authenticate(cred["username"], cred["password"])

        with allure.step("Assert HTTP 200"):
            assert response.status_code == 200

        body = response.json()

        if cred["expected_result"] == "success":
            with allure.step("Assert token is returned"):
                assert "token" in body
                assert len(body["token"]) > 0
        else:
            with allure.step("Assert bad credentials"):
                assert body.get("reason") == "Bad credentials" or "token" not in body
