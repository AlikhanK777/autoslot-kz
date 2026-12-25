"""Acceptance tests. The test name starts with the test ID used in the SRS."""
import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from http.server import ThreadingHTTPServer

import pytest

from autoslot.api import load_admin, make_handler
from autoslot.booking import BookingError, BookingService, SlotTaken

DAY = date(2027, 4, 10)


class Clock:
    def __init__(self):
        self.now = datetime(2027, 4, 9, 12, 0)

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def svc(tmp_path, clock):
    return BookingService(str(tmp_path / "t.db"), clock)


def at(h, m=0):
    return datetime(2027, 4, 10, h, m)


def hold(svc, start, bay=1, car="small", wheel=14, plate="123ABC01"):
    return svc.hold(bay, start, "tire_fitting", car, wheel, plate)


def test_AT04_slot_length_depends_on_car_class(svc):
    hold(svc, at(10))
    small = svc.free_slots(1, DAY, "tire_fitting", "small")
    suv = svc.free_slots(1, DAY, "tire_fitting", "suv")
    assert at(9, 20) in small and at(9, 20) not in suv
    assert at(10, 40) in small and at(10, 30) not in small


def test_AT05_booking_is_saved_after_confirm(svc):
    bid = hold(svc, at(10))
    svc.confirm(bid)
    assert svc.status(bid) == "confirmed"


def test_AT06_overlap_is_rejected_and_other_bay_is_free(svc):
    hold(svc, at(10))
    with pytest.raises(SlotTaken):
        hold(svc, at(10, 30))
    assert hold(svc, at(10), bay=2)


def test_AT06_unpaid_hold_opens_after_10_minutes(svc, clock):
    bid = hold(svc, at(10))
    clock.now += timedelta(minutes=10)
    assert hold(svc, at(10))
    assert svc.status(bid) == "expired"
    with pytest.raises(BookingError):
        svc.confirm(bid)


@pytest.mark.parametrize("wheel,plate", [(12, "123ABC01"), (None, "123ABC01"), (14, ""), (14, "123ASDF"), (14, "123ABC99")])
def test_AT16_missing_vehicle_data_is_rejected(svc, wheel, plate):
    with pytest.raises(BookingError):
        hold(svc, at(10), wheel=wheel, plate=plate)


def test_AT01_admin_password_is_random_and_kept(tmp_path):
    first = load_admin(tmp_path / "admin.txt")
    assert first[0] == "admin" and len(first[1]) >= 8
    assert load_admin(tmp_path / "admin.txt") == first


@pytest.mark.parametrize("plate", ["777AAA02", "A1234567", "A777AA"])
def test_AT16_plate_can_be_added_at_confirm(svc, plate):
    bid = svc.hold(1, at(10), "tire_fitting", "small", 14, None)
    with pytest.raises(BookingError):
        svc.confirm(bid)
    svc.confirm(bid, plate, "Demo, +77000000000")
    row = svc.schedule(1, DAY)[0]
    assert row["plate"] == plate and "Demo" in row["extras"]


def test_AT10_cancel_frees_slot(svc):
    bid = hold(svc, at(10))
    svc.cancel(bid)
    assert hold(svc, at(10))


def test_AT10_late_cancel_is_refused(svc, clock):
    bid = hold(svc, at(10))
    svc.confirm(bid)
    clock.now = at(9)
    with pytest.raises(BookingError):
        svc.cancel(bid)


def test_AT21_admin_moves_and_removes_a_booking(svc, clock):
    first = hold(svc, at(10))
    hold(svc, at(12))
    with pytest.raises(SlotTaken):
        svc.admin_update(first, at(12, 10), "123ABC01")
    with pytest.raises(SlotTaken):  # the old time is still held after the failed move
        hold(svc, at(10))
    svc.admin_update(first, at(10, 10), "456DEF02")
    assert svc.schedule(1, DAY)[0]["plate"] == "456DEF02"
    clock.now = at(9)  # the administrator can remove a booking late
    svc.admin_cancel(first)
    assert hold(svc, at(10, 10))


def test_NT04_200_parallel_requests_create_one_booking(svc):
    def attempt(_):
        try:
            hold(svc, at(10))
            return "ok"
        except SlotTaken:
            return "taken"

    with ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(attempt, range(200)))
    assert results.count("ok") == 1 and results.count("taken") == 199


def test_AT05_web_page_confirm_and_schedule(svc):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(svc, ("admin", "test-only")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        assert b"AutoSlot KZ" in opener.open(base + "/").read()
        bid = hold(svc, at(10))
        assert json.load(opener.open(f"{base}/bookings/{bid}/confirm", b""))["status"] == "confirmed"
        url = base + "/schedule?bay_id=1&date=2027-04-10"
        for closed in (url, urllib.request.Request(f"{base}/bookings/{bid}/remove", b"")):
            with pytest.raises(urllib.error.HTTPError) as err:
                opener.open(closed)
            assert err.value.code == 401
        with pytest.raises(urllib.error.HTTPError):
            opener.open(base + "/admin/login", b'{"login":"admin","password":"wrong"}')
        token = json.load(opener.open(base + "/admin/login",
                                      b'{"login":"admin","password":"test-only"}'))["token"]
        rows = json.load(opener.open(urllib.request.Request(
            url, headers={"Authorization": token})))["bookings"]
        assert [r["plate"] for r in rows] == ["123ABC01"]
    finally:
        server.shutdown()
        server.server_close()


def test_AT05_http_api_returns_201_then_409(svc):
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(svc))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/bookings"
    body = json.dumps({"bay_id": 1, "starts_at": "2027-04-10T10:00", "service": "tire_fitting",
                       "car_class": "small", "wheel_size": 14, "plate": "123ABC01"}).encode()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        assert opener.open(url, body).status == 201
        with pytest.raises(urllib.error.HTTPError) as err:
            opener.open(url, body)
        assert err.value.code == 409
    finally:
        server.shutdown()
        server.server_close()
