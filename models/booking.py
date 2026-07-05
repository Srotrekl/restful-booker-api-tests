from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, field_validator, model_validator


class BookingDates(BaseModel):
    checkin: date
    checkout: date

    @model_validator(mode="after")
    def checkout_must_be_after_checkin(self) -> "BookingDates":
        if self.checkout < self.checkin:
            raise ValueError(
                f"checkout ({self.checkout}) must not be before checkin ({self.checkin})"
            )
        return self


class BookingRequest(BaseModel):
    firstname: str = Field(..., min_length=1, max_length=500)
    lastname: str = Field(..., min_length=1, max_length=500)
    totalprice: int = Field(..., ge=0)
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = Field(default=None, max_length=1000)

    @field_validator("firstname", "lastname", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip()
        return v


class BookingResponse(BaseModel):
    """Returned by GET /booking/{id} and embedded in CreateBookingResponse."""

    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None


class CreateBookingResponse(BaseModel):
    """Top-level response from POST /booking."""

    bookingid: int
    booking: BookingResponse


class BookingIdItem(BaseModel):
    """Single item in GET /booking list response."""

    bookingid: int


class AuthRequest(BaseModel):
    username: str
    password: str


class AuthResponse(BaseModel):
    token: str

    @field_validator("token")
    @classmethod
    def token_must_not_be_bad_credentials(cls, v: str) -> str:
        if v == "Bad credentials":
            raise ValueError("Authentication failed: Bad credentials returned")
        return v


class PartialBookingRequest(BaseModel):
    """All fields optional for PATCH requests."""

    firstname: str | None = Field(default=None, min_length=1, max_length=500)
    lastname: str | None = Field(default=None, min_length=1, max_length=500)
    totalprice: int | None = Field(default=None, ge=0)
    depositpaid: bool | None = None
    bookingdates: BookingDates | None = None
    additionalneeds: str | None = None

    def to_patch_dict(self) -> dict:
        """Return only the fields that were explicitly set."""
        return self.model_dump(exclude_none=True)
