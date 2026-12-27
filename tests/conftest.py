import functools
import http.server
import pathlib
import shutil
import threading

import pytest
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
FAKE = (ROOT / 'fake_hub.js').read_text(encoding='utf-8')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def site(tmp_path):
    """The app served from a copy, so that a test may publish a 'new version'."""
    folder = tmp_path / 'app'
    shutil.copytree(ROOT.parent / 'site' / 'play', folder)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield type('Site', (), {'url': f'http://127.0.0.1:{server.server_port}/index.html', 'folder': folder})
    server.shutdown()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def start(browser, site):
    """start(size, remember, trains, guide) opens the app and connects the given number of trains."""
    opened = []

    def run(size=(384, 692), remember=False, trains=0, guide=False, lang='cs-CZ', scale=1):
        context = browser.new_context(viewport={'width': size[0], 'height': size[1]}, locale=lang, device_scale_factor=scale, accept_downloads=True,
                                      permissions=['clipboard-read', 'clipboard-write'])
        context.add_init_script(FAKE.replace('__REMEMBER__', 'true' if remember else 'false'))
        if not guide:
            context.add_init_script("localStorage.setItem('vlaky-guide', '1')")
        page = context.new_page()
        page.errors = []
        page.dialogs = []
        page.on('pageerror', lambda e: page.errors.append(str(e)))
        page.on('dialog', lambda d: (page.dialogs.append(d.message), d.accept()))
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
        context.close()
