"""Loopback transport with an ephemeral port, origin and per-launch capability."""
import json
import logging
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from signaltrial import AssessmentError
from signaltrial.contracts import _integer, _reject_number, _unique
from .service import Desk

ASSETS = {"/": ("index.html", "text/html; charset=utf-8"),
          "/ui.css": ("ui.css", "text/css; charset=utf-8"),
          "/commercial.js": ("commercial.js", "text/javascript; charset=utf-8"),
          "/validation.js": ("validation.js", "text/javascript; charset=utf-8"),
          "/ui.js": ("ui.js", "text/javascript; charset=utf-8")}
STATIC = Path(__file__).with_name("static")
LIMIT = 8_100_000  # Three base64 files (up to 2 MB each) plus the assessment form.


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(20)

    def reply(self, status, data, mime="application/json"):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; "
                         "form-action 'none'; base-uri 'none'; object-src 'none'")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def valid_host(self):
        return self.headers.get_all("Host") == [self.server.address]

    def do_GET(self):
        if not self.valid_host() or self.path not in ASSETS:
            return self.reply(404, {})
        file, mime = ASSETS[self.path]
        self.reply(200, (STATIC / file).read_bytes(), mime)

    def do_POST(self):
        if (not self.valid_host() or self.path != "/api" or
                self.headers.get_all("Origin") != ["http://" + self.server.address] or
                len(self.headers.get_all("X-SignalTrial", [])) != 1 or
                not secrets.compare_digest(self.headers.get("X-SignalTrial", "").encode(),
                                           self.server.token.encode())):
            return self.reply(403, {"error": "session"})
        if (len(self.headers.get_all("Content-Type", [])) != 1
                or self.headers.get_content_type() != "application/json"
                or self.headers.get_all("Transfer-Encoding")
                or len(self.headers.get_all("Content-Length", [])) != 1):
            return self.reply(400, {"error": "bad_request"})
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= LIMIT:
                return self.reply(413, {"error": "too_large"})
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise ValueError
            body = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                              parse_int=_integer, parse_constant=_reject_number,
                              parse_float=_reject_number)
            if not isinstance(body, dict):
                raise ValueError
            result = self.server.desk.call(body.pop("action"), body)
        except AssessmentError as exc:
            if exc.code in ("storage_error", "receipt_corrupt", "worker_failed"):
                logging.getLogger("signaltrial").error("assessment failed: %s", exc.code)
            return self.reply(400, dict(error=exc.code, location=exc.location))
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError, OverflowError):
            return self.reply(400, {"error": "bad_request"})
        except Exception:
            # Keep credentials, request fields and exception details out of diagnostics.
            logging.getLogger("signaltrial").error("unexpected assessment failure")
            return self.reply(500, {"error": "unexpected"})
        if isinstance(result, dict) and "receipt" in result:
            # JSON numbers above 2**53 lose precision in browsers.
            receipt = result["receipt"]
            if receipt.get("max_weight") is not None:
                receipt["max_weight"] = str(receipt["max_weight"])
            for policy in receipt["analysis"]["policies"]:
                if "headroom" in policy:
                    policy["headroom"] = str(policy["headroom"])
                policy["cost"] = str(policy["cost"])
        self.reply(200, result, "application/zip" if isinstance(result, bytes) else "application/json")


class Server(ThreadingHTTPServer):
    def __init__(self, root):
        self.desk = Desk(root)
        super().__init__(("127.0.0.1", 0), Handler)
        self.address = "127.0.0.1:" + str(self.server_port)
        self.token = secrets.token_urlsafe(32)
        self.url = "http://" + self.address + "/#" + self.token

    def handle_error(self, request, client_address):
        # A dropped browser connection must never print a request or traceback.
        pass
