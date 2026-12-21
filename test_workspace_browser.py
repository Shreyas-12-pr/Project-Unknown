"""Optional end-to-end acceptance check with an installed Chrome and ChromeDriver.

Uses the local WebDriver protocol. Never installs a driver or contacts a remote service.
"""
from contextlib import contextmanager
from http.client import HTTPConnection
import json
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
from threading import Thread
import time
import unittest
import zipfile

from workspace_ui.server import Server

DRIVER = shutil.which("chromedriver")
CHROME = shutil.which("google-chrome") or shutil.which("chrome")
ROOT = Path(__file__).resolve().parent


@contextmanager
def driver(folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    def send(method, endpoint, data=None):
        client = HTTPConnection("127.0.0.1", port, timeout=30)
        try:
            client.request(method, endpoint, json.dumps(data) if data is not None else None,
                           {"Content-Type": "application/json"})
            response = client.getresponse()
            value = json.loads(response.read())["value"]
            if response.status >= 400:
                raise AssertionError(value.get("error", "WebDriver command failed"))
            return value
        finally:
            client.close()

    process = subprocess.Popen([DRIVER, f"--port={port}"], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    session = None
    try:
        for _ in range(100):
            try:
                if send("GET", "/status")["ready"]:
                    break
            except OSError:
                time.sleep(.05)
        options = {"binary": CHROME,
                   "args": ["--headless=new", "--disable-dev-shm-usage",
                            "--disable-background-networking", "--no-first-run",
                            "--window-size=1360,960"],
                   "prefs": {"download.default_directory": str(folder),
                             "download.prompt_for_download": False}}
        session = "/session/" + send("POST", "/session", {"capabilities": {
            "alwaysMatch": {"browserName": "chrome", "goog:chromeOptions": options}
        }})["sessionId"]
        yield lambda route, data: send("POST", session + route, data)
    finally:
        try:
            if session:
                send("DELETE", session)
        finally:
            process.terminate()
            process.wait(timeout=10)


@unittest.skipUnless(CHROME and DRIVER, "Chrome and ChromeDriver required for the browser journey")
class BrowserJourney(unittest.TestCase):
    def test_workspace_journey(self):
        with tempfile.TemporaryDirectory() as tmp, Server(Path(tmp)/"data") as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with driver(Path(tmp)) as command:
                    self.journey(server.url, command, Path(tmp))
            finally:
                server.shutdown()
                thread.join()

    def journey(self, url, command, folder):
        def js(script, *args):
            return command("/execute/sync", {"script":script, "args":list(args)})

        def wait(selector):
            for _ in range(160):
                if js("return Boolean(document.querySelector(arguments[0]))", selector):
                    return
                time.sleep(.06)
            self.fail("Missing " + selector + " on " + js("return document.title") + " " +
                      js("return document.querySelector('#notice').innerText").split("ZIP")[0])

        def click(selector):
            wait(selector)
            js("document.querySelector(arguments[0]).click()", selector)

        def upload(selector, file):
            element = command("/element", {"using":"css selector", "value":selector})
            key = next(iter(element.values()))
            command("/element/" + key + "/value", {"text":str(ROOT / file)})

        def compare():
            wait("#mapping #confirm")
            self.assertEqual(js("return document.activeElement.tagName"), "H1")
            self.assertEqual(js("return document.querySelector('[aria-current=step]').innerText.trim().slice(-4)"), "Data")
            click("#confirm")
            click("#mapping button.primary")
            click("#run")
            wait("[data-id=repair]")

        command("/url", {"url":url})
        click("[data-do=sample]")
        compare()
        self.assertTrue(js("return [...document.querySelectorAll('table')].every(t=>t.caption?.textContent)"))
        click("[data-id=repair]")
        click("#pairs [data-index='2']")
        self.assertIn("Lost source · gateway", js("return document.querySelector('#detail').innerText"))
        click("[data-do=results]")
        click("[data-do=exercise]")
        for arm in range(2):
            click("[data-do=startRound]")
            for i in range(4):
                wait("#diagnose")
                js("document.querySelector('#diagnose select').value='-1'")
                click("#diagnose .primary")
        click("#attested")
        click("#score .primary")
        wait("[aria-label='Diagnosis outcomes']")
        self.assertIn("Hold", js("return document.querySelector('main').innerText"))
        click("[data-do=billing]")
        click("#mapped")
        click("#billForm .primary")
        wait("#latestBill")
        scenario = js("return document.querySelector('#latestBill').innerText")
        self.assertIn("Blocked", scenario)
        self.assertIn("1,90,000", scenario)
        self.assertIn("2.50 months", scenario)
        js("document.querySelector('#billForm [name=candidate]').value='80'")
        click("#mapped")
        click("#billForm .primary")
        wait("#billHistory")
        self.assertEqual(js("return document.querySelector('#billHistory table').innerText").count("floor"), 2)
        command("/window/rect", {"width":320, "height":880})
        self.assertTrue(js("return document.documentElement.scrollWidth <= window.innerWidth"),
                        "Billing overflow")
        command("/window/rect", {"width":1280, "height":880})
        click("[data-do=results]")
        click("[data-do=export]")
        wait("#dialog[open]")
        self.assertEqual(js("return document.activeElement.id"), "dialog-title")
        click("#export .primary")
        for _ in range(100):
            packages = list(folder.glob("*.zip"))
            if packages and zipfile.is_zipfile(packages[0]):
                break
            time.sleep(.1)
        self.assertTrue(packages, "Missing report download")
        with zipfile.ZipFile(packages[0]) as z:
            exported = json.loads(z.read("report.json"))
            self.assertNotIn("examples", exported)
            self.assertEqual(exported["billing_revision"], 2)
            self.assertNotIn("billing", exported)
            self.assertNotIn("validation", exported)
        click("#history")
        click("[data-do=open]")
        wait("[data-id=repair]")
        for width in (320, 768, 1280):
            command("/window/rect", {"width":width, "height":880})
            self.assertTrue(js("return document.documentElement.scrollWidth <= window.innerWidth"),
                            "Page overflow at " + str(width))
        click("#new")
        click("[data-do=local]")
        wait("#scope")
        click("#scope .primary")
        wait("#scope [aria-invalid=true]")
        self.assertTrue(js("return !!document.getElementById(document.activeElement.getAttribute('aria-describedby'))"))
        js("""for (const el of document.querySelectorAll('#scope input:not([type=checkbox])'))
              el.value = el.type==='datetime-local' ? '2099-01-01T10:00' : 'Synthetic';""")
        click("#authorized")
        click("#scope .primary")
        wait("#dataset")
        upload("#dataset", "sample.json")
        upload("#challenge", "challenge.json")
        click("#upload .primary")
        wait("#mapping")
        js("document.querySelectorAll('#mapping input').forEach(e=>e.value='Synthetic')")
        click("#confirm")
        click("#mapping button.primary")
        wait("#run")
        js("document.querySelector('[name=origin]').value='Test fixture'")
        click("#run")
        wait("[data-id=repair]")
        click("#history")
        click("[data-do=open]")
        wait("[data-do=reconnect]")
        for source, filename in (("csv", "incidents.csv"), ("otlp", "incidents.jsonl")):
            click("#new")
            click("[data-do=local]")
            wait("#scope")
            js("""for (const el of document.querySelectorAll('#scope input:not([type=checkbox])'))
                  el.value = el.type==='datetime-local' ? '2099-01-01T10:00' : 'Synthetic';""")
            click("#authorized")
            click("#scope .primary")
            wait("#format")
            js("""const input=document.querySelector('#format');
                  input.value=arguments[0]; input.dispatchEvent(new Event('change',{bubbles:true}));
                  document.querySelector('#profile').value='indexed'""", source)
            upload("#dataset", "examples/telemetry/" + filename)
            upload("#challenge", "examples/telemetry/mapping.json")
            click("#upload .primary")
            wait("#mapping")
            self.assertIn("Cut points 100, 400", js("return document.querySelector('#mapping').innerText"))
            js("document.querySelectorAll('#mapping input').forEach(e=>e.value='Synthetic')")
            click("#confirm")
            click("#mapping button.primary")
            wait("#run")
            self.assertTrue(js("return document.querySelector('#l3').disabled"))
            click("[data-do=none]")
            click("#k2")
            js("""document.querySelector('[name=origin]').value='Fixture';
                  document.querySelector('#r3').value='Alert';
                  document.querySelector('#limit').value='12'""")
            click("#run")
            wait("[data-id=manual]")
            self.assertIn("Within · 2 left", js("return document.querySelector('main').innerText"))
            if source == "otlp":
                self.assertIn("Retrospective", js("return document.querySelector('main').innerText"))
            click("[data-id=manual]")
            wait("#detail h2")
            click("[data-do=results]")
        print("Read-only CSV and OTLP journeys passed with locks, budget and conflict inspection.")
        click("#commercial")
        wait("#forecast")
        self.assertIn("16.67%", js("return document.querySelector('#forecast').innerText"))
        js("""const hours=document.querySelector('#economics [name=hours]');
              hours.value='30';hours.dispatchEvent(new Event('input',{bubbles:true}))""")
        click("#economics button.primary")
        wait("#forecast .warn")
        self.assertIn("4,000", js("return document.querySelector('#forecast').innerText"))
        click("[data-do=newPilot]")
        click("#start_pilot .primary")
        for index in range(8):
            wait("#pilotCards progress[value='"+str(index)+"']")
            click("#pilotCards [data-do=advance]")
            wait("#advance")
            js("""const fields=document.querySelector('#advance').elements;
                  fields.reference.value='Browser-'+arguments[0];
                  if(fields.due){fields.due.value='30000';fields.tax.value='0'}
                  if(fields.delivery_cost)fields.delivery_cost.value='25000';
                  if(fields.gross){fields.invoice.value='Browser-5';fields.gross.value='30000';fields.charges.value='100';
                    fields.bank.value='29900';fields.credit.value='Bank-001';fields.status.value='Settled'}
               """, index)
            click("#attested")
            click("#advance .primary")
        wait("#pilotCards progress[value='8']")
        self.assertIn("Simulation only", js("return document.querySelector('#pilotCards').innerText"))
        self.assertIn("4,900", js("return document.querySelector('#pilotCards').innerText"))
        for width in (320, 768, 1280):
            command("/window/rect", {"width":width, "height":880})
            self.assertTrue(js("return document.documentElement.scrollWidth <= window.innerWidth"),
                            "Commercial overflow at " + str(width))
        print("Commercial journey passed with billing, redaction, margin, simulated settlement and widths.")
        self.assertTrue(js("return performance.getEntriesByType('resource').every("
                           "e=>new URL(e.name).origin===location.origin)"))
        print("Browser journey passed: demo, gateway conflict, ZIP, widths, import and history.")
