import datetime
import functools
import http.server
import json
import pathlib
import re
import shutil
import threading

import pytest
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
# The trains sleep until the next day, so for the app it is always 11 o'clock and no test runs over midnight
NOON = f'Etc/GMT{datetime.datetime.now(datetime.timezone.utc).hour - 11:+d}'
FAKE = (ROOT / 'fake_hub.js').read_text(encoding='utf-8')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):  # stands in for counter/worker.mjs
        text = self.rfile.read(int(self.headers['Content-Length'])).decode()
        if self.path == '/usagelog':
            self.server.logs.append(text)
            code = b'K7F3A' if self.server.answer == 204 else b''
            self.send_response(200 if code else self.server.answer)
            self.send_header('Content-Length', str(len(code)))
            self.end_headers()
            self.wfile.write(code)
            return
        (self.server.opened if 'opened' in json.loads(text) else self.server.received).append(text)
        self.send_response(self.server.answer)
        self.send_header('Content-Length', '0')
        self.end_headers()


@pytest.fixture
def site(tmp_path):
    """The app served from a copy, so that a test may publish a 'new version'."""
    folder = tmp_path / 'app'
    shutil.copytree(ROOT.parent / 'site' / 'play', folder)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(folder)))
    server.received, server.opened, server.logs, server.answer = [], [], [], 204
    address = f'http://127.0.0.1:{server.server_port}/'
    page = folder / 'index.html'
    text = re.sub(r"const HOME = '[^']+'", f"const HOME = '{address[:-1]}'", page.read_text(encoding='utf-8'))
    page.write_text(re.sub(r"const USAGE = '[^']+'", f"const USAGE = '{address}usage'", text), encoding='utf-8')
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield type('Site', (), {'url': address + 'index.html', 'folder': folder, 'server': server})
    server.shutdown()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def show(page, what):
    """Opens the group of rows the element is in."""
    fold = page.locator('.fold', has=page.locator(what)).first
    if fold.get_attribute('open') is None:
        fold.locator('summary').click()


@pytest.fixture
def start(browser, site):
    """start(size, remember, trains, guide) opens the app and connects the given number of trains."""
    opened = []

    def run(size=(384, 692), remember=False, trains=0, guide=False, lang='cs-CZ', scale=1):
        context = browser.new_context(viewport={'width': size[0], 'height': size[1]}, locale=lang, device_scale_factor=scale, accept_downloads=True, timezone_id=NOON,
                                      permissions=['clipboard-read', 'clipboard-write'])
        context.add_init_script(FAKE.replace('__REMEMBER__', 'true' if remember else 'false'))
        if not guide:
            context.add_init_script("localStorage.setItem('vlaky-guide', '1')")
        page = context.new_page()
        page.errors = []
        page.show = lambda what: show(page, what)
        page.dialogs = []
        page.on('pageerror', lambda e: page.errors.append(str(e)))
        page.on('dialog', lambda d: (page.dialogs.append(d.message), d.dismiss()))
        page.goto(site.url)
        page.wait_for_function("navigator.serviceWorker.controller")
        for n in range(trains):
            page.evaluate('connectTrain(null)')
            page.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length === {n + 1}")
            page.locator('#sets .setrow').last.click()  # another train, icon only
            page.click('#done')
        opened.append((context, page))
        return page

    yield run
    for context, page in opened:
        assert page.errors == []
        assert page.dialogs == []  # the app has its own
        context.close()
