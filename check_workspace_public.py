"""Read-only production acceptance test. A fresh Chrome profile visits a fixed public origin."""
import base64
import hashlib
import json
import re
from pathlib import Path
import tempfile
import time
from urllib.request import urlopen

from test_workspace_browser import driver

URL = 'https://signaltrial-workspace.sagepony4096.chatgpt.site/'


def require(value, message):
    if not value:
        raise AssertionError(message)


def read(path):
    with urlopen(URL + path, timeout=20) as response:
        require(response.status == 200 and response.url == URL + path, "Unexpected HTTP result for " + path)
        return response.read(100000).decode("utf-8")


def assets():
    health = json.loads(read('health.json'))
    require(health['mode'] == 'browser-only' and health['release'] == 'workspace-3', 'Unexpected service profile')
    for name in ['model.js', 'app.js', 'sample.js', 'style.css']:
        require(read(name) == (Path('public_workspace/web') / name).read_text(encoding='utf8'),
                'Source mismatch for ' + name)
    require(URL + 'sitemap.xml' in read('robots.txt'), "Missing crawler reference")
    require('<loc>' + URL + '</loc>' in read('sitemap.xml'), "Unexpected sitemap")
    html = read('')
    require('href="' + URL + '" rel="canonical"' in html, "Unexpected canonical")
    # Identify a possible hosting injection using fixed, non-personal signatures only.
    for source in re.findall(r'<script[^>]*>(.*?)</script>', html, flags=re.S | re.I):
        if not source.strip():
            continue
        digest = base64.b64encode(hashlib.sha256(source.encode()).digest()).decode()
        labels = [label for label in ['cloudflare','/cdn-cgi/','__CF','challenge-platform','postMessage',
                  'window.parent','chatgpt','iframe','resize','cookie','fetch(','XMLHttpRequest',
                  'localStorage','navigator','sendBeacon','WebSocket','analytics','document','location',
                  'addEventListener','console.','top.', 'window.self', 'robots', 'openai'] if label in source]
        print('Extra script signature', len(source), digest, labels, flush=True)
    print('PASS anonymous HTTPS, health, robots, sitemap and canonical', flush=True)


def journey(send, folder):
    def js(script):
        return send('/execute/sync', {'script': 'return ' + script, 'args': []})

    def wait(test, name):
        for _ in range(120):
            if test():
                return
            time.sleep(.08)
        raise AssertionError(name)

    def element(selector):
        return '/element/' + next(iter(send('/element', {'using':'css selector', 'value':selector}).values()))

    def click(selector):
        send(element(selector) + '/click', {})

    def file(path):
        send(element('#file')+'/value', {'text':str(path), 'value':list(str(path))})

    def status(text):
        wait(lambda: text in js("document.getElementById('live').textContent"), text)

    send('/url', {'url':URL})
    require(js('location.href') == URL, 'Unexpected redirect')
    status('Weight 29. 3 of 63')
    require('502' in js("document.querySelector('#detail').innerText"), 'Inspector')
    click('#presets button:nth-child(2)')
    status('Weight 20. 12 of 63')
    click('#pin')
    click('#presets button:nth-child(4)')
    status('Weight 73. 0 of 63')
    require('-12 conflicts' in js("document.querySelector('#pinned').innerText"), 'Pin')
    click('#export')
    path = folder / 'signaltrial-replay.txt'
    wait(path.is_file, 'Report download')
    contents = path.read_text(encoding='utf8')
    require(all(line in contents for line in ('Weight: 73 of 100','Pinned comparison','Weight: 20 of 100',
                                              'Holdout: 2 of 17','Later challenge: 10 of 33')), 'Report values')
    require('502' not in contents and '503' not in contents, 'Unexpected raw values')
    click('#signals .field:nth-child(3) button')
    click('#fit')
    status('Weight 38. 2 of 63')
    require(js("document.querySelector('#field-2').disabled"), 'Lock')
    print('PASS incident inspector, pin, real report bytes, required signal and fit', flush=True)
    click('#import')
    click('#fileDialog a[download]')
    template = folder / 'signaltrial-template.csv'
    wait(template.is_file, 'Download CSV')
    expected = Path('public_workspace/web/checkout.csv').read_text(encoding='utf8')
    require(template.read_text(encoding='utf8') == expected, 'Unexpected template')
    bad = folder / 'invalid.csv'
    bad.write_text(expected.replace('01,normal', '02,normal'), encoding='utf8')
    file(bad)
    click('#fileForm button[type=submit]')
    wait(lambda:'unique incident' in js("document.querySelector('#fileError').innerText"), 'Reject duplicate')
    status('Weight 38. 2 of 63')
    file(template)
    click('#fileForm button[type=submit]')
    wait(lambda:js("document.querySelector('#headline').innerText") == 'CSV replay', 'Import')
    status('Weight 100. 0 of 63')
    click('#fit')
    status('Weight 29. 3 of 63')
    print('PASS real CSV bytes, rejected duplicate, preserved state, valid file import and refit', flush=True)
    click("nav a[href='#billing']")
    wait(lambda:js("document.querySelector('#forecast .net').innerText").endswith('1,90,000'), 'INR example')
    send(element('#candidate')+'/clear', {})
    send(element('#candidate')+'/value', {'value':list('100'), 'text':'100'})
    click('#terms button')
    require('-' in js("document.querySelector('#forecast .net').innerText") and
            '50,000' in js("document.querySelector('#forecast .net').innerText"), 'Negative net')
    click('#billReset')
    require('2.5 months' in js("document.querySelector('#forecast').innerText"), 'Reset example')
    click("nav a[href='#guide']")
    wait(lambda:js("document.querySelector('#guide').hidden") is False, 'Guide')
    require(js("document.querySelector('header .about').href") ==
            "https://signaltrial.bonnyflounder128.chatgpt.site/#pilot", 'Support destination')
    print('PASS positive and negative estimates, reset, guide and pilot link', flush=True)


if __name__ == '__main__':
    assets()
    with tempfile.TemporaryDirectory() as tmp, driver(Path(tmp)) as send:
        journey(send, Path(tmp))
