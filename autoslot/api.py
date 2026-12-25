"""Small HTTP API over the booking core (Python standard library only)."""
import hmac
import json
import secrets
import socket
import sys
import time
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .booking import BookingError, BookingService, SlotTaken

PAGE = Path(__file__).resolve().parent.parent / "web" / "index.html"


ADMIN_FILE = PAGE.parent.parent / "admin.txt"  # login:password, never committed


def load_admin(path=ADMIN_FILE):
    """Read the administrator login. Create a random password on the first run."""
    if not path.exists():
        path.write_text("admin:" + secrets.token_urlsafe(6), encoding="utf-8")
    login, _, password = path.read_text(encoding="utf-8-sig").strip().partition(":")
    return login, password


def make_handler(service, admin=None):
    """admin is (login, password). Without it the staff functions are closed."""
    sessions = set()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body):
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _is_admin(self):
            return self.headers.get("Authorization", "") in sessions

        def _login(self):
            try:
                b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                given = (str(b["login"]) + ":" + str(b["password"])).encode()
            except (KeyError, ValueError, TypeError):
                return self._send(400, {"error": "Bad request"})
            if not admin or not admin[1] or not hmac.compare_digest(given, ":".join(admin).encode()):
                time.sleep(1)  # slows down password guessing
                return self._send(401, {"error": "Wrong login or password"})
            token = secrets.token_urlsafe(32)
            sessions.add(token)
            self._send(200, {"token": token})

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/":
                data = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                return self.wfile.write(data)
            if url.path == "/schedule":
                if not self._is_admin():
                    return self._send(401, {"error": "Login required"})
                q = {k: v[0] for k, v in parse_qs(url.query).items()}
                try:
                    rows = service.schedule(int(q["bay_id"]), date.fromisoformat(q["date"]))
                except (KeyError, ValueError) as e:
                    return self._send(400, {"error": str(e)})
                return self._send(200, {"bookings": rows})
            if url.path != "/slots":
                return self._send(404, {"error": "Not found"})
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                slots = service.free_slots(int(q["bay_id"]), date.fromisoformat(q["date"]),
                                           q["service"], q["car_class"])
            except (KeyError, ValueError) as e:
                return self._send(400, {"error": str(e)})
            self._send(200, {"slots": [s.strftime("%H:%M") for s in slots]})

        def do_POST(self):
            if self.path == "/admin/login":
                return self._login()
            parts = self.path.strip("/").split("/")
            if len(parts) == 3 and parts[0] == "bookings" and parts[2] in ("confirm", "cancel"):
                try:
                    if parts[2] == "confirm":
                        length = int(self.headers.get("Content-Length", 0))
                        b = json.loads(self.rfile.read(length) or b"{}")
                        service.confirm(parts[1], b.get("plate"), b.get("contact", ""))
                    else:
                        service.cancel(parts[1])
                except BookingError as e:
                    return self._send(409, {"error": str(e)})
                except (ValueError, TypeError, AttributeError) as e:
                    return self._send(400, {"error": str(e)})
                return self._send(200, {"status": service.status(parts[1])})
            if len(parts) == 3 and parts[0] == "bookings" and parts[2] in ("remove", "update"):
                if not self._is_admin():
                    return self._send(401, {"error": "Login required"})
                try:
                    if parts[2] == "remove":
                        service.admin_cancel(parts[1])
                    else:
                        b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                        service.admin_update(parts[1], datetime.fromisoformat(b["starts_at"]), b["plate"])
                except (SlotTaken, BookingError) as e:
                    return self._send(409, {"error": str(e)})
                except (KeyError, ValueError, TypeError) as e:
                    return self._send(400, {"error": str(e)})
                return self._send(200, {"status": service.status(parts[1])})
            if self.path != "/bookings":
                return self._send(404, {"error": "Not found"})
            try:
                b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                bid = service.hold(int(b["bay_id"]), datetime.fromisoformat(b["starts_at"]),
                                   b["service"], b["car_class"], b["wheel_size"], b.get("plate"),
                                   b.get("extras", ""))
            except SlotTaken as e:
                return self._send(409, {"error": str(e)})
            except (KeyError, ValueError, TypeError) as e:
                return self._send(400, {"error": str(e)})
            self._send(201, {"booking_id": bid, "status": "held"})

        def log_message(self, *args):
            pass

    return Handler


def lan_address():
    """Address of this computer in the local network (nothing is sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "?"


def serve(path="autoslot.db", port=8000, lan=False):
    admin = load_admin()
    print(f"Website: http://127.0.0.1:{port}")
    if lan:  # plain HTTP, visible to the whole Wi-Fi: use test data only
        print(f"On a phone in the same Wi-Fi: http://{lan_address()}:{port}")
    print(f"Admin login and password are in the file {ADMIN_FILE}", flush=True)
    handler = make_handler(BookingService(path), admin)
    ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", port), handler).serve_forever()


if __name__ == "__main__":
    serve(lan="--lan" in sys.argv)
