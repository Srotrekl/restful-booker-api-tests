from __future__ import annotations

from datetime import date, timedelta

from faker import Faker

from models.booking import BookingDates, BookingRequest, PartialBookingRequest

_faker = Faker()


def make_booking(
    *,
    faker: Faker | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    totalprice: int | None = None,
    depositpaid: bool | None = None,
    checkin: date | None = None,
    checkout: date | None = None,
    additionalneeds: str | None = None,
    include_additionalneeds: bool = True,
) -> BookingRequest:
    """
    Build a valid BookingRequest. Any argument left as None is generated
    by Faker. Pass include_additionalneeds=False to omit the field entirely
    (tests the optional field path).
    """
    f = faker or _faker

    if checkin is None:
        checkin = f.date_between(start_date="today", end_date="+30d")
    if checkout is None:
        checkout = checkin + timedelta(days=f.random_int(min=1, max=14))

    needs = None
    if include_additionalneeds:
        needs = (
            additionalneeds if additionalneeds is not None else f.sentence(nb_words=3)
        )

    return BookingRequest(
        firstname=firstname or f.first_name(),
        lastname=lastname or f.last_name(),
        totalprice=totalprice
        if totalprice is not None
        else f.random_int(min=50, max=5000),
        depositpaid=depositpaid if depositpaid is not None else f.boolean(),
        bookingdates=BookingDates(checkin=checkin, checkout=checkout),
        additionalneeds=needs,
    )


def make_partial_booking(
    *,
    faker: Faker | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    totalprice: int | None = None,
) -> PartialBookingRequest:
    """Build a minimal PartialBookingRequest with only the supplied fields set."""
    f = faker or _faker
    return PartialBookingRequest(
        firstname=firstname or f.first_name(),
        lastname=lastname or f.last_name(),
        totalprice=totalprice
        if totalprice is not None
        else f.random_int(min=50, max=5000),
    )


def make_booking_raw_dict(**overrides) -> dict:
    """
    Return a plain dict (not validated by Pydantic) for negative/edge tests
    that intentionally send malformed payloads.
    """
    base = {
        "firstname": _faker.first_name(),
        "lastname": _faker.last_name(),
        "totalprice": _faker.random_int(min=50, max=5000),
        "depositpaid": _faker.boolean(),
        "bookingdates": {
            "checkin": str(date.today()),
            "checkout": str(date.today() + timedelta(days=3)),
        },
        "additionalneeds": _faker.sentence(nb_words=3),
    }
    base.update(overrides)
    return base
