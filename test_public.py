"""Offline contract tests. Only the explicit monitor makes network requests."""
import unittest
from check_public import ORIGIN, validate


class PublicCheck(unittest.TestCase):
    def test_no_false_green_on_login_or_private_page(self):
        html = ('<link rel="canonical" href="'+ORIGIN+'/"><a href="mailto:team@example.org">pilot</a>'
                '<section id="demo"><div id="findings">Additive repair</div></section><div id="pilot"></div>'
                '<link href="/site.css" rel="stylesheet"><script src="/app.js"></script>').encode()
        validate("/", 200, "text/html", "", html)
        for status, tag, content in [(200, "", b"Sign in"), (302, "", html),
                                     (200, "noindex", html), (200, "", html.replace(b".org", b".invalid")),
                                     (200, "", b'<meta name="robots" content="noindex">'+html)]:
            with self.assertRaises(ValueError):
                validate("/", status, "text/html", tag, content)

    def test_health_assets_and_search(self):
        validate("/healthz", 200, "application/json", "", b'{"status":"ok"}')
        with self.assertRaises(ValueError):
            validate("/healthz", 503, "application/json", "", b'{"status":"ok"}')
        with self.assertRaises(ValueError):
            validate("/site.css", 200, "text/html", "", b"Sign in")
        validate("/sitemap.xml", 200, "application/xml", "", f"<urlset><url><loc>{ORIGIN}/</loc></url></urlset>".encode())
        with self.assertRaises(ValueError):
            validate("/robots.txt", 200, "text/plain", "", b"User-agent: *\nDisallow: /")
