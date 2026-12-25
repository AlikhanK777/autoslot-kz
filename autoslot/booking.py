"""Core booking logic (FR-04, FR-05, FR-06, FR-10, FR-16, NFR-04).

A bay day is cut into 10-minute units. A booking inserts one row per unit.
The primary key (bay_id, unit_start) lets the database reject any overlap,
so two parallel requests can never both get the same time.
"""
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta

UNIT = 10                       # minutes
HOLD_MINUTES = 10               # FR-06
CANCEL_LIMIT = timedelta(hours=2)  # FR-10
OPEN_HOUR, CLOSE_HOUR = 9, 20

# Draft duration table (minutes). It must be agreed with technicians (RISK-04).
DURATIONS = {
    "tire_fitting": {"small": 40, "medium": 50, "suv": 70},
    "balancing": {"small": 20, "medium": 30, "suv": 40},
    "car_wash": {"small": 30, "medium": 40, "suv": 50},
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS booking(
  id TEXT PRIMARY KEY, bay_id INTEGER NOT NULL, service TEXT NOT NULL,
  car_class TEXT NOT NULL, wheel_size INTEGER NOT NULL, plate TEXT NOT NULL,
  starts_at TEXT NOT NULL, status TEXT NOT NULL, hold_until TEXT,
  extras TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS slot_unit(
  bay_id INTEGER NOT NULL, unit_start TEXT NOT NULL,
  booking_id TEXT NOT NULL REFERENCES booking(id),
  PRIMARY KEY (bay_id, unit_start));
"""


class SlotTaken(Exception):
    """The time is already held or booked."""


class BookingError(ValueError):
    """The request breaks a business rule."""


def duration(service, car_class):
    try:
        return DURATIONS[service][car_class]
    except KeyError:
        raise BookingError("Unknown service or car class") from None


def units(start, minutes):
    return [(start + timedelta(minutes=m)).isoformat(timespec="minutes")
            for m in range(0, minutes, UNIT)]


class BookingService:
    def __init__(self, path, clock=datetime.now):
        self.path, self.clock = path, clock
        db = sqlite3.connect(path)
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript(SCHEMA)
        if "extras" not in [c[1] for c in db.execute("PRAGMA table_info(booking)")]:
            db.execute("ALTER TABLE booking ADD COLUMN extras TEXT NOT NULL DEFAULT ''")
            db.commit()
        db.close()

    @contextmanager
    def _tx(self):
        db = sqlite3.connect(self.path, timeout=60, isolation_level=None)
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def _now(self):
        return self.clock().isoformat(timespec="seconds")

    def _expire(self, db):
        old = "SELECT id FROM booking WHERE status='held' AND hold_until<=?"
        now = self._now()
        db.execute(f"DELETE FROM slot_unit WHERE booking_id IN ({old})", (now,))
        db.execute("UPDATE booking SET status='expired' "
                   "WHERE status='held' AND hold_until<=?", (now,))

    def free_slots(self, bay_id, day, service, car_class):
        """Start times (every 10 min) where the whole job fits (FR-04)."""
        length = duration(service, car_class)
        start = datetime(day.year, day.month, day.day, OPEN_HOUR)
        end = start.replace(hour=CLOSE_HOUR)
        with self._tx() as db:
            self._expire(db)
            busy = {r[0] for r in db.execute(
                "SELECT unit_start FROM slot_unit WHERE bay_id=?", (bay_id,))}
        result = []
        while start + timedelta(minutes=length) <= end:
            if start > self.clock() and not busy.intersection(units(start, length)):
                result.append(start)
            start += timedelta(minutes=UNIT)
        return result

    def _plate(self, plate):
        plate = (plate or "").replace(" ", "").upper()
        # 777AAA02 (region 01-20), A1234567 or A777AA
        if not re.fullmatch(r"\d{3}[A-Z]{2,3}(0[1-9]|1\d|20)|[A-Z]\d{7}|[A-Z]\d{3}[A-Z]{2}", plate):
            raise BookingError("Plate number is missing or wrong")
        return plate

    def _check_time(self, starts_at, length):
        day_open = starts_at.replace(hour=OPEN_HOUR, minute=0, second=0, microsecond=0)
        day_close = day_open.replace(hour=CLOSE_HOUR)
        if (starts_at.minute % UNIT or starts_at.second or starts_at.microsecond
                or starts_at < day_open
                or starts_at + timedelta(minutes=length) > day_close):
            raise BookingError("Time is outside working hours or not on a 10-minute step")
        if starts_at <= self.clock():
            raise BookingError("Time is in the past")

    def hold(self, bay_id, starts_at, service, car_class, wheel_size, plate, extras=""):
        """Lock the time for 10 minutes during checkout (FR-06, FR-16)."""
        if not isinstance(wheel_size, int) or not 13 <= wheel_size <= 22:
            raise BookingError("Wheel size must be from R13 to R22")
        plate = "" if plate is None else self._plate(plate)  # None: added at confirm
        length = duration(service, car_class)
        self._check_time(starts_at, length)
        booking_id = str(uuid.uuid4())
        with self._tx() as db:
            self._expire(db)
            hold_until = (self.clock() + timedelta(minutes=HOLD_MINUTES)).isoformat(timespec="seconds")
            db.execute("INSERT INTO booking VALUES(?,?,?,?,?,?,?,'held',?,?)",
                       (booking_id, bay_id, service, car_class, wheel_size, plate,
                        starts_at.isoformat(timespec="minutes"), hold_until, str(extras)[:200]))
            try:
                db.executemany("INSERT INTO slot_unit VALUES(?,?,?)",
                               [(bay_id, u, booking_id) for u in units(starts_at, length)])
            except sqlite3.IntegrityError:
                raise SlotTaken("Slot already taken") from None
        return booking_id

    def confirm(self, booking_id, plate=None, contact=""):
        """Payment succeeded (the payment gateway is not part of this PoC)."""
        with self._tx() as db:
            self._expire(db)
            row = db.execute("SELECT plate, extras FROM booking WHERE id=? AND status='held'",
                             (booking_id,)).fetchone()
            if row:
                plate = self._plate(row[0] if plate is None else plate)  # FR-16
                extras = ", ".join(x for x in (row[1], str(contact)[:100]) if x)
                db.execute("UPDATE booking SET status='confirmed', hold_until=NULL, "
                           "plate=?, extras=? WHERE id=?", (plate, extras, booking_id))
        if not row:
            raise BookingError("Hold expired or not found")

    def cancel(self, booking_id):
        """Free the slot if start is at least 2 hours away (FR-10)."""
        with self._tx() as db:
            row = db.execute("SELECT starts_at FROM booking WHERE id=? "
                             "AND status IN ('held','confirmed')", (booking_id,)).fetchone()
            if not row:
                raise BookingError("Booking not found")
            if datetime.fromisoformat(row[0]) - self.clock() < CANCEL_LIMIT:
                raise BookingError("Too late to cancel")
            db.execute("DELETE FROM slot_unit WHERE booking_id=?", (booking_id,))
            db.execute("UPDATE booking SET status='cancelled' WHERE id=?", (booking_id,))

    def schedule(self, bay_id, day):
        """Active bookings of one bay for one day, ordered by time (admin view)."""
        with self._tx() as db:
            self._expire(db)
            rows = db.execute(
                "SELECT id, starts_at, plate, wheel_size, service, status, extras FROM booking "
                "WHERE bay_id=? AND starts_at LIKE ? AND status IN ('held','confirmed') "
                "ORDER BY starts_at", (bay_id, day.isoformat() + "%")).fetchall()
        keys = ("id", "starts_at", "plate", "wheel_size", "service", "status", "extras")
        return [dict(zip(keys, r)) for r in rows]

    def admin_cancel(self, booking_id):
        """Administrator removes a booking at any time. It stays in history."""
        with self._tx() as db:
            done = db.execute("UPDATE booking SET status='cancelled' WHERE id=? "
                              "AND status IN ('held','confirmed')", (booking_id,)).rowcount
            if not done:
                raise BookingError("Booking not found")
            db.execute("DELETE FROM slot_unit WHERE booking_id=?", (booking_id,))

    def admin_update(self, booking_id, starts_at, plate):
        """Administrator changes time or plate. All or nothing: no overlap."""
        plate = self._plate(plate)
        with self._tx() as db:
            self._expire(db)
            row = db.execute("SELECT bay_id, service, car_class, starts_at FROM booking "
                             "WHERE id=? AND status IN ('held','confirmed')",
                             (booking_id,)).fetchone()
            if not row:
                raise BookingError("Booking not found")
            bay_id, service, car_class, old_start = row
            if starts_at != datetime.fromisoformat(old_start):
                length = duration(service, car_class)
                self._check_time(starts_at, length)
                db.execute("DELETE FROM slot_unit WHERE booking_id=?", (booking_id,))
                try:
                    db.executemany("INSERT INTO slot_unit VALUES(?,?,?)",
                                   [(bay_id, u, booking_id) for u in units(starts_at, length)])
                except sqlite3.IntegrityError:
                    raise SlotTaken("Slot already taken") from None
            db.execute("UPDATE booking SET starts_at=?, plate=? WHERE id=?",
                       (starts_at.isoformat(timespec="minutes"), plate, booking_id))

    def status(self, booking_id):
        with self._tx() as db:
            self._expire(db)
            row = db.execute("SELECT status FROM booking WHERE id=?", (booking_id,)).fetchone()
        return row[0] if row else None
