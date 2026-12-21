"""Read only the public demo, with no cookies, credentials or redirect following."""
from html.parser import HTMLParser
from http.client import HTTPSConnection
import json
import time
import xml.etree.ElementTree as ET

HOST = "signaltrial.bonnyflounder128.chatgpt.site"
ORIGIN = "https://" + HOST
ROUTES = {"/": "text/html", "/healthz": "application/json",
          "/robots.txt": "text/plain", "/sitemap.xml": "application/xml",
          "/site.css": "text/css", "/app.js": "javascript",
          "/trace-online.svg": "image/svg+xml", "/trace-offline.svg": "image/svg+xml",
          "/favicon.svg": "image/svg+xml"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.canonical = []
        self.mail = self.hidden = self.script = self.style = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "meta" and a.get("name") == "robots":
            self.hidden |= "noindex" in (a.get("content") or "").lower()
        if tag == "a" and (a.get("href") or "").startswith("mailto:"):
            self.mail |= "@" in a["href"] and ".invalid" not in a["href"]
        if tag == "script" and a.get("src") == "/app.js":
            self.script = True
        if tag == "link" and a.get("href") == "/site.css":
            self.style = True


def validate(path, status, mime, robots, raw):
    if status != 200 or not raw or len(raw) > 1_000_000 or ROUTES[path] not in mime.lower():
        raise ValueError("response")
    body = raw.decode("utf8")
    if path == "/":
        page = Page()
        page.feed(body)
        page.close()
        if not ({"demo", "findings", "pilot"} <= page.ids and page.mail and page.script
                and page.style and page.canonical == [ORIGIN + "/"] and not page.hidden
                and "noindex" not in robots.lower() and "Additive repair" in body
                and "@example.invalid" not in body):
            raise ValueError("homepage")
    elif path == "/healthz" and json.loads(body).get("status") != "ok":
        raise ValueError("health")
    elif path == "/robots.txt":
        lines = [line.strip() for line in body.splitlines()]
        if ("Allow: /" not in lines or "Disallow: /" in lines or
                "Sitemap: " + ORIGIN + "/sitemap.xml" not in lines):
            raise ValueError("robots")
    elif path == "/sitemap.xml":
        if ORIGIN + "/" not in [n.text for n in ET.fromstring(body).iterfind(".//{*}loc")]:
            raise ValueError("sitemap")


def probe(path):
    conn = HTTPSConnection(HOST, timeout=10)
    try:
        conn.request("GET", path, headers={"User-Agent": "SignalTrial-Availability/1.0"})
        response = conn.getresponse()
        validate(path, response.status, response.getheader("Content-Type", ""),
                 response.getheader("X-Robots-Tag", ""), response.read(1_000_001))
    finally:
        conn.close()


def main():
    failed = []
    for path in ROUTES:
        start = time.monotonic()
        try:
            probe(path)
        except Exception as exc:
            # Never log request or response contents, visitor identifiers or cookies.
            print("FAIL", path, type(exc).__name__)
            failed.append(path)
        else:
            print("OK", path, round((time.monotonic() - start) * 1000), "ms")
    if failed:
        raise SystemExit("Check failed. Inspect the public page and deployment before announcing.")


if __name__ == "__main__":
    main()
