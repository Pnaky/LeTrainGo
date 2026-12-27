"""The website around the app."""
import functools
import http.server
import pathlib
import re
import threading

import pytest

SITE = pathlib.Path(__file__).parent.parent / 'site'


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope='module')
def url():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{server.server_port}/'
    server.shutdown()


@pytest.mark.parametrize('lang,open_app', [('cs-CZ', 'Hrát'), ('en-US', 'Play')])
@pytest.mark.parametrize('size', [(1366, 768), (390, 800), (340, 640)])
def test_page(browser, url, lang, open_app, size):
    page = browser.new_page(viewport={'width': size[0], 'height': size[1]}, locale=lang)
    problems = []
    page.on('pageerror', lambda e: problems.append(str(e)))
    page.on('response', lambda r: problems.append(r.url) if r.status >= 400 else None)
    page.goto(url)
    page.evaluate("document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })")
    page.wait_for_load_state('networkidle')
    assert problems == []
    assert page.evaluate('document.documentElement.scrollWidth') <= size[0]
    assert page.evaluate("[...document.images].every((i) => i.naturalWidth > 0)")
    assert 'undefined' not in page.inner_text('body')
    assert page.locator('#github').is_visible() == bool(re.search(r"const REPO = '.+'", (SITE / 'index.html').read_text(encoding='utf-8')))
    assert page.inner_text('.corner .go') == open_app
    page.click('.corner .go')
    page.wait_for_url('**/play/')
    assert page.locator('#guide').is_visible()
    page.close()


def test_language_switch(browser, url):
    page = browser.new_page(locale='en-US')
    page.goto(url)
    page.select_option('#lang', 'cs')
    assert page.inner_text('#features h2') == 'Funkce'
    page.reload()
    assert page.inner_text('#features h2') == 'Funkce' and page.inner_text('#sum') == 'V pohybu 0 z 1'
    page.goto(url + '?lang=de')
    assert page.inner_text('#features h2') == 'Funktionen'
    page.close()


@pytest.mark.parametrize('width', [340, 390, 900, 1366])
def test_every_language_fits(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, locale='en-US')
    page.goto(url)
    for code in page.evaluate("[...document.querySelectorAll('#lang option')].map((o) => o.value)"):
        page.select_option('#lang', code)
        assert page.evaluate('document.documentElement.scrollWidth') <= width, code
        assert 'undefined' not in page.inner_text('body')
        clipped = page.evaluate("[...document.querySelectorAll('h1,h2,h3,.go,.app button,dt,select')].filter((e) => e.offsetParent && e.scrollWidth > e.clientWidth + 2).map((e) => e.textContent)")
        assert clipped == [], (code, clipped)
    page.close()


def test_listed_sets_have_a_drawing_in_the_app(browser, url):
    page = browser.new_page(locale='en-US')
    page.goto(url)
    listed = {t for t in page.locator('.line b').all_inner_texts() if t.isdigit()}
    assert all(a.get_attribute('href').endswith('/' + a.inner_text()) for a in page.locator('a.num').all()) and page.locator('.line a.num').count() == len(listed)
    page.goto(url + 'play/')
    assert listed == set(page.evaluate('SETS.map((x) => x.num)'))
    page.close()


def test_train_on_the_page(browser, url):
    page = browser.new_page(viewport={'width': 390, 'height': 800}, locale='cs-CZ')
    page.goto(url)
    way = lambda: float(page.evaluate("parseFloat(document.querySelector('.rail').style.backgroundPositionX) || 0"))
    assert not page.locator('#bar.on').count()
    page.locator('#stage').scroll_into_view_if_needed()
    page.wait_for_selector('#bar.on')  # the button stays at hand while you scroll
    page.fill('#speed', '90')
    page.click('#ahead')  # steps of 10 like in the app
    page.wait_for_timeout(600)
    assert page.inner_text('#now') == '▶100' and page.is_disabled('#ahead') and way() != 0
    page.click('#halt')
    page.wait_for_timeout(100)
    here = way()
    page.wait_for_timeout(300)
    assert way() == here and page.inner_text('#now') == '' and page.is_disabled('#wait')
    page.click('#back')
    page.click('#back')
    page.wait_for_timeout(500)
    assert page.inner_text('#now') == '◀20' and way() != here
    page.click('#wait')
    page.wait_for_function("document.getElementById('state').textContent.startsWith('odjezd za')")
    page.click('#wait')  # a second tap leaves right away
    assert page.inner_text('#now') == '◀20'
    levels = [page.click('#light') or page.get_attribute('#light', 'data-level') for _ in range(3)]
    assert levels == ['100', '30', '0']
    page.locator('footer .go').scroll_into_view_if_needed()  # never two of the same buttons on one screen
    page.wait_for_selector('#bar:not(.on)', state='attached')
    assert page.get_attribute('#author', 'href') == 'https://www.janpnakovic.cz/'
    page.close()
