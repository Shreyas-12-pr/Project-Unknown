"""Independent public smoke test. Never attach to an existing browser profile."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import time
from urllib.parse import unquote

from check_public import ORIGIN
from demo_reference import reference
from test_workspace_browser import CHROME, DRIVER, driver

REPORT = "SignalTrial-synthetic-replay.txt"


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def verify(mask, expected, status, href):
    cost, windows, pairs = expected
    verdict = "Blocked" if pairs else "Review only"
    check(f"{verdict}. Weight {cost} of 100 units. {len(pairs)} of 63 pairs in conflict." in status,
          f"Unexpected visible outcome for policy {mask}")
    check(href.startswith("data:text/plain;charset=utf-8,"), "Unexpected report type")
    report = unquote(href.partition(",")[2])
    check(f"Weight: {cost} of 100 modeled units." in report and f"Outcome: {verdict}" in report,
          f"Report mismatch for policy {mask}")
    for name, (total, failed) in zip(("Training", "Holdout", "Later challenge"), windows):
        check(f"{name}: {failed} of {total} pairs conflict." in report, f"{name} report mismatch")
    actual = []
    for line in report.splitlines():
        if " | " in line:
            match = re.fullmatch(r"[^|]+ \| (\d+) \(\w+\) and (\d+) \(\w+\) \| (?:lost (\w+)|already identical)", line)
            check(match, "Unexpected conflict row")
            actual.append(list(match.groups()))
    check(sorted(actual) == pairs, f"Conflict or lost source mismatch for policy {mask}")
    return report


def journey(send, folder):
    def js(source):
        return send("/execute/sync", {"script": source, "args": []})

    def click(selector):
        target = send("/element", {"using": "css selector", "value": selector})
        send("/element/" + next(iter(target.values())) + "/click", {})

    def read():
        return js("""return [document.querySelector('#findings [role=status]').textContent,
                             document.querySelector('#demo a[download]').getAttribute('href')]""")

    send("/url", {"url": ORIGIN + "/"})
    check(js("return location.href") == ORIGIN + "/", "Unexpected redirect")
    click("button.switch")
    check(js("return document.querySelector('button.switch').getAttribute('aria-checked')") == "false",
          "Gateway did not respond")
    click("button.switch")
    policies = list(reference())
    check(len(policies) == 255, "Review new fixture size")
    expected = verify(99, policies[98], *read())
    click("#demo a[download]")
    path = folder / REPORT
    for _ in range(150):
        if path.is_file():
            break
        time.sleep(.1)
    check(path.is_file() and path.read_bytes() == expected.encode("utf8"), "Downloaded report mismatch")
    print("PASS: fresh Chrome, gateway and byte-equivalent text report", flush=True)
    # Gray-code order changes one checkbox at a time after the first selection.
    # The browser loads one public page. The replay itself is entirely in memory.
    inputs = js("""return [...document.querySelectorAll('#demo input[type=checkbox]')].map(
        (e,i)=>e.checked ? (1<<i) : 0).reduce((a,b)=>a+b,0)""")
    check(inputs == 99, "Check initial selection")
    for index in range(1, 256):
        mask = index ^ (index >> 1)
        changed = inputs ^ mask
        for i in range(8):
            if changed & (1 << i):
                js(f"document.querySelectorAll('#demo input[type=checkbox]')[{i}].click()")
        verify(mask, policies[mask - 1], *read())
        inputs = mask
    print("PASS: all 255 live results, report weights, split counts, conflict IDs and lost sources")


if __name__ == "__main__":
    check(CHROME and DRIVER, "Chrome and ChromeDriver required")
    with TemporaryDirectory() as temp, driver(Path(temp)) as command:
        journey(command, Path(temp))
