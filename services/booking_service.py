from __future__ import annotations

import requests

from models.booking import (
    AuthRequest,
    AuthResponse,
    BookingRequest,
    CreateBookingResponse,
    BookingResponse,
    BookingIdItem,
    PartialBookingRequest,
)

BASE_URL = "https://restful-booker.herokuapp.com"


class BookingService:
    """
    Service Object encapsulating all Restful Booker API interactions.

    Uses a single requests.Session so TCP connections are reused across
    a test run, reducing latency on the remote Heroku host.

    All methods return raw requests.Response objects so tests can inspect
    status codes, headers, and bodies for both positive and negative cases.
    Pydantic parsing is done in tests so the service layer stays transport-only.
    """

    def __init__(self, base_url: str = BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    def authenticate(self, username: str, password: str) -> requests.Response:
        payload = AuthRequest(username=username, password=password)
        return self.session.post(
            f"{self.base_url}/auth",
            json=payload.model_dump(),
        )

    def get_token(self, username: str = "admin", password: str = "password123") -> str:
        """Convenience method that asserts auth success and returns the token string."""
        response = self.authenticate(username, password)
        response.raise_for_status()
        auth = AuthResponse.model_validate(response.json())
        return auth.token

    # ------------------------------------------------------------------
    # Health
    # ------------------------------------------------------------------

    def ping(self) -> requests.Response:
        return self.session.get(f"{self.base_url}/ping")

    # ------------------------------------------------------------------
    # Booking - Read
    # ------------------------------------------------------------------

    def get_bookings(self, **filters) -> requests.Response:
        """
        GET /booking - optional query params:
          firstname, lastname, checkin (YYYY-MM-DD), checkout (YYYY-MM-DD)
        """
        return self.session.get(f"{self.base_url}/booking", params=filters)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self.session.get(f"{self.base_url}/booking/{booking_id}")

    # ------------------------------------------------------------------
    # Booking - Write
    # ------------------------------------------------------------------

    def create_booking(self, booking: BookingRequest) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/booking",
            json=booking.model_dump(mode="json"),
        )

    def update_booking(
        self, booking_id: int, booking: BookingRequest, token: str
    ) -> requests.Response:
        return self.session.put(
            f"{self.base_url}/booking/{booking_id}",
            json=booking.model_dump(mode="json"),
            headers={"Cookie": f"token={token}"},
        )

    def partial_update_booking(
        self, booking_id: int, partial: PartialBookingRequest, token: str
    ) -> requests.Response:
        return self.session.patch(
            f"{self.base_url}/booking/{booking_id}",
            json=partial.to_patch_dict(),
            headers={"Cookie": f"token={token}"},
        )

    def delete_booking(self, booking_id: int, token: str) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/booking/{booking_id}",
            headers={"Cookie": f"token={token}"},
        )

    # ------------------------------------------------------------------
    # Raw / escape-hatch methods for negative tests
    # ------------------------------------------------------------------

    def create_booking_raw(self, payload: dict) -> requests.Response:
        """Send an arbitrary dict without Pydantic validation."""
        return self.session.post(f"{self.base_url}/booking", json=payload)

    def update_booking_raw(
        self, booking_id: int | str, payload: dict, token: str
    ) -> requests.Response:
        """PUT with arbitrary id and payload - used in negative tests."""
        return self.session.put(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers={"Cookie": f"token={token}"},
        )

    def delete_booking_no_auth(self, booking_id: int) -> requests.Response:
        """DELETE without authentication cookie."""
        return self.session.delete(f"{self.base_url}/booking/{booking_id}")

    # ------------------------------------------------------------------
    # Teardown helpers
    # ------------------------------------------------------------------

    def safe_delete(self, booking_id: int, token: str) -> None:
        """
        Delete a booking, silently swallowing errors.
        Used in fixture teardown where the test may have already deleted it.
        """
        try:
            self.delete_booking(booking_id, token)
        except Exception:
            pass

    def close(self) -> None:
        self.session.close()
