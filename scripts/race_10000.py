"""NFR-04 experiment: 10,000 booking attempts for one slot, 100 worker threads."""
import os
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoslot.booking import BookingService, SlotTaken  # noqa: E402

svc = BookingService(os.path.join(tempfile.mkdtemp(), "race.db"))
start = (datetime.now() + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)


def attempt(_):
    try:
        svc.hold(1, start, "tire_fitting", "small", 14, "123ABC01")
        return "created"
    except SlotTaken:
        return "slot taken"
    except Exception as e:  # any other result is a failure
        return "error " + type(e).__name__


t = time.perf_counter()
with ThreadPoolExecutor(max_workers=100) as pool:
    result = Counter(pool.map(attempt, range(10_000)))
print(dict(result), f"time={time.perf_counter() - t:.1f}s")
