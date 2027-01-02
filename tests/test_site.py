"""The website around the app."""
import datetime
import functools
import http.server
import pathlib
import re
import sys
import threading

import pytest

SITE = pathlib.Path(__file__).parent.parent / 'site'
sys.path.insert(0, str(SITE.parent / 'tools'))
import blog  # noqa: E402
import demo  # noqa: E402
import languages as tool  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 64  # a busy computer refused some pictures with the usual 5


@pytest.fixture(scope='module')
def url():
    tool.make_pages(tool.load())
    server = Server(('127.0.0.1', 0), functools.partial(Quiet, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{server.server_port}/'
    server.shutdown()


def pick(page, code):
    page.click('#lang')
    page.click(f'#langs a[lang={code}]')


def scene(page):
    """Where the two trains of the first picture are."""
    return page.evaluate("['exp', 'fre'].map((id) => parseFloat(document.getElementById(id).getAttribute('transform').slice(10)))")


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
    page.wait_for_function('[...document.images].every((i) => i.complete)')
    assert problems == []
    assert page.evaluate('document.documentElement.scrollWidth') <= size[0]
    assert page.evaluate("[...document.images].filter((i) => !i.naturalWidth).map((i) => i.src)") == []
    assert 'undefined' not in page.inner_text('body')
    assert page.locator('#github a').get_attribute('href') == blog.GITHUB
    assert page.inner_text('.corner .go') == open_app
    page.click('.corner .go')
    page.wait_for_url('**/play/')
    assert page.locator('#guide').is_visible()
    page.close()


def test_language_switch(browser, url):
    page = browser.new_page(locale='en-US')
    page.goto(url)
    assert page.locator('select').count() == 0  # never the picker of the system
    pick(page, 'cs')
    assert page.inner_text('#features h2') == 'Co všechno umí' and page.inner_text('#code') == 'CS' and page.locator('#langs').is_hidden()
    assert page.url == url + 'cs/' and page.get_attribute('#langs [aria-current]', 'lang') == 'cs'
    page.reload()
    assert page.inner_text('#features h2') == 'Co všechno umí'
    page.goto(url + '?lang=de')
    assert page.inner_text('#features h2') == 'Das kann die App' and page.url == url + 'de/'
    page.close()


@pytest.mark.parametrize('path', ['', 'blog/'])
def test_menu_and_languages_in_the_header(browser, url, path):
    page = browser.new_page(viewport={'width': 390, 'height': 800}, locale='en-US')
    page.goto(url + path)
    page.click('#more')
    assert page.locator('#menu').is_visible() and page.get_attribute('#more', 'aria-expanded') == 'true'
    page.click('#lang')  # only one of them is open
    assert page.locator('#menu').is_hidden() and page.locator('#langs').is_visible()
    page.keyboard.press('ArrowDown')
    assert page.evaluate('document.activeElement.lang') == 'en'  # starts at the one in use
    page.keyboard.press('ArrowDown')
    assert page.evaluate('document.activeElement.lang') == 'cs'
    page.keyboard.press('Escape')
    assert page.locator('#langs').is_hidden() and page.evaluate('document.activeElement.id') == 'lang'
    page.click('#more')
    page.mouse.click(200, 700)
    assert page.locator('#menu').is_hidden()
    page.close()


@pytest.mark.parametrize('width', [340, 390, 900, 1366])
def test_every_language_fits(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, locale='en-US')
    page.goto(url)
    page.click('#ask [value=denied]')
    for code in tool.load():
        pick(page, code)
        assert page.evaluate('document.documentElement.scrollWidth') <= width, code
        assert 'undefined' not in page.inner_text('body')
        clipped = page.evaluate("[...document.querySelectorAll('h1,h2,h3,.go,.facts li>*,.tiles b,.sets small,dt,summary')].filter((e) => e.offsetParent && e.scrollWidth > e.clientWidth + 2).map((e) => e.textContent)")
        assert clipped == [], (code, clipped)
    page.close()


@pytest.mark.parametrize('width,height', [(390, 800), (721, 900), (800, 1100), (900, 700), (1000, 760), (1366, 768), (1440, 900), (1920, 1080)])
def test_title_and_phone_do_not_cover_each_other(browser, url, width, height):
    page = browser.new_page(viewport={'width': width, 'height': height}, locale='en-US', reduced_motion='reduce')
    page.goto(url)
    page.evaluate('document.fonts.ready')
    for code in tool.load():
        pick(page, code)
        title, play, phone, hint, hero = page.evaluate("""() => {
          const words = document.createRange(); words.selectNodeContents(document.querySelector('h1'));
          const box = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
          return [box(words), ...['.corner .go', '.phone', '.over p', '.hero'].map((q) => box(document.querySelector(q)))];
        }""")
        assert all(a[2] <= b[0] or a[3] <= b[1] for a in (title, play) for b in (phone, hint)), code
        assert play[1] >= title[3] and phone[3] <= hero[3] and hint[3] <= phone[1], code
    page.close()


def test_phone_on_the_page_drives_the_trains(browser, url):
    """The first picture: the real app in the phone drives both trains, and the visitor takes it over."""
    page = browser.new_page(viewport={'width': 1440, 'height': 900}, locale='cs-CZ')
    problems = []
    page.on('pageerror', lambda e: problems.append(str(e)))
    page.on('request', lambda r: problems.append(r.url) if not r.url.startswith((url, 'data:')) else None)
    page.goto(url)
    page.click('#ask [value=denied]')
    phone = page.frame_locator('#app iframe')
    phone.locator('.card').nth(1).wait_for()
    assert phone.locator('.name').all_inner_texts() == ['Expres', 'Autovlak']  # the app speaks the language of the page
    page.wait_for_function("document.getElementById('exp').getAttribute('transform').slice(10).split(' ')[0] > -400", timeout=15000)  # it starts by itself
    for stop in phone.locator('.halt').all():
        stop.click()
    page.wait_for_timeout(1500)
    here = scene(page)
    page.wait_for_timeout(500)
    assert scene(page) == here  # from the first touch only the visitor drives
    phone.locator('.fwd').first.click()
    phone.locator('.fwd').first.click()
    phone.locator('.fwd').nth(1).click()
    page.wait_for_timeout(1200)
    there = scene(page)
    assert there[0] > here[0] and there[1] < here[1]  # the second one faces left
    pick(page, 'de')
    page.wait_for_function("document.querySelector('#app iframe').title === 'Die App mit zwei Zügen zum Ausprobieren'")
    phone.locator('.name', has_text='Autozug').wait_for()
    assert problems == []
    page.close()


def test_trains_wait_for_a_button_without_animations(browser, url):
    page = browser.new_page(viewport={'width': 1366, 'height': 768}, locale='en-US', reduced_motion='reduce')
    page.goto(url)
    page.click('#ask [value=denied]')
    page.wait_for_selector('#ride:not([hidden])')
    here = scene(page)
    page.wait_for_timeout(400)
    assert scene(page) == here
    page.click('#ride')
    page.wait_for_function('(x) => parseFloat(document.getElementById("exp").getAttribute("transform").slice(10)) > x + 20', arg=here[0])
    assert page.locator('#ride').is_hidden()
    page.close()


def test_phone_is_the_app_with_pretended_hubs():
    page = demo.phone()
    app = (SITE / 'play/index.html').read_text(encoding='utf-8')
    assert 'noindex' in page and 'property="og:' not in page and 'rel="canonical"' not in page
    assert app[app.index('<style>'):app.rindex('</script>')].replace('"icon.png"', '"/play/icon.png"') in page  # the app itself is not changed
    assert tool.ADDRESS + 'demo' not in tool.sitemap(tool.load())
    for part in ('__VERSION__', '__NEWS__', '__REMEMBER__'):
        assert part not in page


@pytest.mark.parametrize('width', [390, 1366])
def test_tiles_lead_to_an_article_or_to_their_line(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, locale='cs-CZ', reduced_motion='reduce')
    page.goto(url)
    page.click('#ask [value=denied]')
    links = page.evaluate("[...document.querySelectorAll('.tiles a')].map((a) => a.getAttribute('href'))")
    assert len(links) == 12 and all(h[0] == '#' or (SITE / h.strip('/') / 'index.html').exists() for h in links)
    for link in [h for h in links if h[0] == '#']:
        page.click(f'.tiles a[href="{link}"]')
        page.wait_for_timeout(100)
        box = page.locator('.found').bounding_box()
        assert page.get_attribute('.found', 'id') == link[1:] and 56 <= box['y'] and box['y'] + box['height'] <= 800
    page.click('.facts a')  # the note about the iPhone
    assert page.evaluate("document.getElementById('ios').open")
    page.close()


@pytest.mark.parametrize('part', ['ios', 'privacy', 'sets', 'duplo', 'together', 'features', 'start', 'github'])
def test_addresses_of_parts_of_the_page_work(browser, url, part):
    """Articles, the README and the app lead to them."""
    page = browser.new_page(viewport={'width': 390, 'height': 800}, locale='en-US', reduced_motion='reduce')
    page.goto(f'{url}#{part}')
    page.wait_for_load_state('networkidle')
    page.wait_for_function("(id) => { const b = document.getElementById(id).getBoundingClientRect(); return b.top < 500 && b.bottom > 100; }", arg=part)
    assert page.evaluate("(id) => document.getElementById(id).open ?? true", part)
    page.close()


@pytest.mark.parametrize('width', [1141, 1241, 1366, 1536])
def test_logo_moves_into_the_header_and_leads_home(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, locale='de-DE')  # the longest names in the menu
    page.goto(url)
    page.add_style_tag(content='html{scroll-behavior:auto!important}')
    look = lambda: page.evaluate("""() => {
      const box = (q) => { const b = document.querySelector(q).getBoundingClientRect(); return { x: b.left, y: b.top, right: b.right, w: b.width }; };
      return { small: box('#home img'), big: box('#big'), menu: box('nav a'), head: box('header').y };
    }""")
    page.wait_for_function("document.documentElement.classList.contains('flying')")  # measured with the first frame, until then the big one is seen
    start = look()
    assert all(start['small'][k] == pytest.approx(start['big'][k], abs=1) for k in 'xyw')  # it starts exactly on the big one
    for way in range(0, 260, 20):
        page.evaluate('(y) => scrollTo(0, y)', way)
        page.wait_for_timeout(60)
        now = look()
        assert now['menu']['x'] == pytest.approx(start['menu']['x'], abs=1) and now['head'] == 0
        assert now['small']['y'] > 42 or now['small']['right'] < now['menu']['x'] + 1, way
    page.evaluate('scrollTo(0, 2000)')
    page.wait_for_function("document.querySelector('#home img').getBoundingClientRect().width < 101")
    page.click('#home')
    page.wait_for_function('scrollY === 0')
    assert page.url == url + 'de/'
    page.close()


def test_news_start_with_the_version_of_the_app():
    app, page = ((SITE / name).read_text(encoding='utf-8') for name in ('play/index.html', 'index.html'))
    version = re.search(r"const VERSION = '(\d+\.\d+)", app)[1]
    listed = re.findall(r'<p><b>(\d+\.\d+)</b>', page[page.index('data-t="nwH"'):])
    assert listed[0] == version and listed == sorted(listed, key=lambda v: [int(n) for n in v.split('.')], reverse=True)


def test_readme_shows_the_version_of_the_app():
    version = re.search(r"const VERSION = '([\d.]+)'", (SITE / 'play/index.html').read_text(encoding='utf-8'))[1]
    for name in ('README.md', 'README.cs.md'):
        assert re.findall(r'badge/\w+-([\d.]+)-FF7A00', (SITE.parent / name).read_text(encoding='utf-8')) == [version], name


def test_listed_sets_have_a_drawing_in_the_app(browser, url):
    page = browser.new_page(locale='en-US')
    page.goto(url)
    listed = set(page.locator('.sets b').all_inner_texts())
    assert page.locator('.sets a').count() == len(listed) == 16
    assert all(a.get_attribute('href').endswith('/' + a.locator('b').inner_text()) and a.locator('img').get_attribute('src') == f"/img/sets/{a.locator('b').inner_text()}.svg" for a in page.locator('.sets a').all())
    notes = (SITE / 'llms.txt').read_text(encoding='utf-8')  # the summary for AI assistants knows the same sets and its links work
    assert listed == set(re.findall(r'\b(?:60|71|10)\d{3}\b', notes))
    assert all((SITE / path / 'index.html').exists() for path in re.findall(re.escape(tool.ADDRESS) + r'([\w/-]*)', notes))
    page.goto(url + 'play/')
    assert listed == set(page.evaluate('SETS.map((x) => x.num)'))
    page.close()


def test_summary_for_ai_assistants_lists_every_article():
    """The sitemap is made from the list of articles, llms.txt is written by hand."""
    notes = (SITE / 'llms.txt').read_text(encoding='utf-8')
    missing = [path for path in tool.blog.pages(tool.load()) if path.startswith('blog/') and f']({tool.ADDRESS}{path})' not in notes]
    assert not missing, f'add to site/llms.txt: {missing}'


def test_play_stays_at_hand(browser, url):
    page = browser.new_page(viewport={'width': 390, 'height': 800}, locale='cs-CZ')
    page.goto(url)
    page.click('#ask [value=denied]')
    assert not page.locator('#bar.on').count()
    page.locator('#features').scroll_into_view_if_needed()
    page.wait_for_selector('#bar.on')
    page.locator('footer .go').scroll_into_view_if_needed()  # never two of the same buttons on one screen
    page.wait_for_selector('#bar:not(.on)', state='attached')
    page.set_viewport_size({'width': 1366, 'height': 800})
    page.locator('#features').scroll_into_view_if_needed()
    page.wait_for_selector('#up.on')
    page.close()


def test_footer_has_the_author_and_the_years(browser, url):
    for path, home in (('', 'https://www.janpnakovic.cz/en/'), ('cs/', 'https://www.janpnakovic.cz/'), ('blog/', 'https://www.janpnakovic.cz/en/'), ('cs/blog/', 'https://www.janpnakovic.cz/')):
        page = browser.new_page(locale='cs-CZ' if 'cs' in path else 'en-US')
        page.goto(url + path)
        assert page.inner_text('.by span').startswith(f'© 2026–{datetime.date.today().year} Jan') and page.locator('.by a').first.get_attribute('href') == home
        assert page.locator('#privacy summary').is_visible() and page.locator('.by a[href*="github.com"]').is_visible()
        page.close()


def test_every_language_has_its_own_address_and_preview(browser, url):
    languages = tool.load()
    context = browser.new_context(java_script_enabled=False)  # social networks do not run scripts
    page = context.new_page()
    for code, data in languages.items():
        page.goto(url + ('' if code == 'en' else code + '/'))
        get = lambda s, a='content': page.get_attribute(s, a)
        assert get('html', 'lang') == code and page.title() == data['website']['title'] == get('meta[property="og:title"]')
        assert get('meta[name=description]') == data['website']['desc'] == get('meta[property="og:description"]')
        assert get('link[rel=canonical]', 'href') == tool.address(code) == get('meta[property="og:url"]')
        assert page.locator('link[hreflang]').count() == len(languages) + 1
        assert page.inner_text('h1') == data['website']['lead'] and page.locator('[data-t]:empty').count() == 0
        assert page.locator('.sets a').count() == 16 and page.get_attribute('.sets img', 'alt') == data['website']['set_60337']  # the sets are there without scripts too
        assert {a.get_attribute('lang'): a.get_attribute('href') for a in page.locator('#langs a').all()} == {c: tool.address(c).removeprefix(tool.ADDRESS[:-1]) for c in languages}
        assert get('#langs [aria-current]', 'lang') == code and page.locator('#langs [aria-current]').count() == 1
        image = get('meta[property="og:image"]')
        assert (SITE / image.removeprefix(tool.ADDRESS)).exists()
    context.close()
    page = browser.new_page(locale='cs-CZ')
    page.goto(url + '?utm_source=x#sets')  # the address follows the language on the screen
    assert page.url == url + 'cs/?utm_source=x#sets'
    page.goto(url + 'de/')  # a shared link wins over the language of the browser
    assert page.inner_text('#features h2') == 'Das kann die App' and page.url == url + 'de/'
    page.close()


@pytest.mark.parametrize('name', blog.LIST)
@pytest.mark.parametrize('lang,other', [('cs', 'en'), ('en', 'cs')])
def test_article(browser, url, lang, other, name):
    page = browser.new_page(viewport={'width': 340, 'height': 700}, locale=lang)
    problems = []
    page.on('request', lambda r: problems.append(r.url) if not r.url.startswith(url) else None)  # nothing from other servers
    page.on('response', lambda r: problems.append(r.url) if r.status >= 400 else None)
    page.goto(url + ('' if lang == 'en' else lang + '/'))
    page.click('#ask [value=denied]')  # the question covers the footer on a phone
    page.click('#blog2')
    assert page.url == url + blog.PATHS[lang] and page.inner_text('h1') == 'Blog'
    assert page.evaluate("[...document.querySelectorAll('.tiles>li')].map((e) => e.id).sort()") == sorted(blog.LIST)
    page.click(f'#{name} a')
    assert page.url == url + blog.LIST[name][lang]['path']
    page.evaluate("document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })")
    page.wait_for_load_state('networkidle')
    page.wait_for_function('[...document.images].every((i) => i.complete)')
    assert problems == [] and page.evaluate("[...document.images].filter((i) => !i.naturalWidth).map((i) => i.src)") == []
    assert page.evaluate('document.documentElement.scrollWidth') <= 340
    get = lambda s, a='content': page.get_attribute(s, a)
    here = tool.ADDRESS + blog.LIST[name][lang]['path']
    assert page.locator('.tiles>li').count() == 3 and page.locator(f'.tiles #{name}').count() == 0
    assert get('html', 'lang') == lang and page.title() == page.inner_text('h1').replace('\xa0', ' ') == get('meta[property="og:title"]')
    assert get('link[rel=canonical]', 'href') == here == get('meta[property="og:url"]') and f'<loc>{here}</loc>' in tool.sitemap(tool.load())
    inside = page.evaluate("[...document.querySelectorAll('a')].map((a) => a.getAttribute('href')).filter((h) => h.startsWith('/'))")
    assert all((SITE / h.split('#')[0].strip('/') / 'index.html').exists() for h in inside)
    assert all(h.startswith('/' + blog.PATHS[lang]) for h in inside if h.strip('/').split('/')[-1] in {i[lang]['path'].strip('/').split('/')[-1] for i in blog.LIST.values()})
    page.evaluate('scrollTo(0, 0)')
    page.click('#lang')
    assert page.inner_text('#langs [aria-current]') == tool.load()[lang]['language']  # the language of this page, as on the home page
    with page.expect_navigation():
        page.click(f'#langs a[lang={other}]')
    assert page.url == url + blog.LIST[name][other]['path']
    page.click('#home')
    page.wait_for_load_state()
    assert page.url == url + ('' if other == 'en' else other + '/') and page.get_attribute('html', 'lang') == other  # the home page keeps it
    page.close()


def test_tab_icon_is_a_transparent_square(browser, url):
    """Google Search takes only a square picture, and not an SVG. The blue icon is for the installed app."""
    page = browser.new_page()
    for path in ['', 'cs/', 'blog/', 'cs/blog/', 'play/']:
        page.goto(url + path)
        icons = page.eval_on_selector_all('link[rel="icon"]', 'links => links.map((link) => link.getAttribute("href"))')
        assert '/img/icon.png' in icons and set(icons) <= {'/img/icon.png', '/favicon.ico'}, path
    for src in ['/img/icon.png', '/favicon.ico']:
        width, height, corner = page.evaluate("""async (src) => {
          const image = new Image();
          image.src = src;
          await image.decode();
          const pen = new OffscreenCanvas(image.width, image.height).getContext('2d');
          pen.drawImage(image, 0, 0);
          return [image.width, image.height, pen.getImageData(0, 0, 1, 1).data[3]]; }""", src)
        assert width == height >= 48 and corner == 0, src
    page.close()


def test_old_addresses_of_the_articles_lead_to_the_blog(browser, url):
    assert len(blog.MOVED) == 12
    for scripts in (True, False):
        context = browser.new_context(java_script_enabled=scripts)
        page = context.new_page()
        for old, (name, lang) in blog.MOVED.items():
            new = blog.LIST[name][lang]['path']
            page.goto(url + old + '?utm_source=x')
            page.wait_for_url(url + new + ('?utm_source=x' if scripts else ''))
            assert page.locator('h1').count() == 1 and tool.ADDRESS + old + '<' not in tool.sitemap(tool.load())
        context.close()


def test_home_page_leads_to_the_blog(browser, url):
    for code in ('cs', 'de'):
        page = browser.new_page(viewport={'width': 1366, 'height': 800}, locale=code)
        page.goto(url + code + '/')
        links = page.evaluate("[...document.querySelectorAll('a[data-cs]')].map((a) => a.getAttribute('href')).filter((h) => h[0] === '/')")
        lang = 'cs' if code == 'cs' else 'en'
        assert links.count('/' + blog.PATHS[lang]) == 2
        assert set(links) - {'/' + blog.PATHS[lang]} <= {'/' + item[lang]['path'] for item in blog.LIST.values()} and len(set(links)) == 10
        page.click('header #blog')
        assert page.url == url + blog.PATHS[lang]
        page.close()


def test_video_asks_youtube_for_nothing_before_a_click(browser, url):
    czech, english = 'tKTfIgdpsSs', 'Ryf0fMl5lDg'
    context = browser.new_context(viewport={'width': 1366, 'height': 800}, locale='cs-CZ')
    asked = []
    context.route(lambda u: not u.startswith(url), lambda r: (asked.append(r.request.url), r.fulfill(body='', content_type='text/html')))
    page = context.new_page()
    page.goto(url)
    page.locator('#screen').scroll_into_view_if_needed()
    page.wait_for_function("(() => { const i = document.querySelector('#watch img'); return i.complete && i.naturalWidth && i.src.endsWith('video-cs.webp'); })()")
    assert asked == [] and page.get_attribute('#watch', 'href').endswith(czech) and page.get_attribute('#watch', 'aria-label') == 'Přehrát video'
    page.click('#watch')
    page.wait_for_selector('#screen iframe')
    assert page.locator('#watch').is_hidden()
    assert [u.split('?')[0] for u in asked] == [f'https://www.youtube-nocookie.com/embed/{czech}']
    pick(page, 'en')  # another video, so the picture is back
    assert page.locator('#screen iframe').count() == 0 and page.get_attribute('#watch', 'href').endswith(english)
    page.focus('#watch')
    page.keyboard.press('Enter')
    page.wait_for_selector(f'#screen iframe[src*="{english}"]')
    pick(page, 'de')  # the same video goes on
    assert page.locator('#screen iframe').count() == 1
    context.close()
    plain = browser.new_context(java_script_enabled=False)  # a link without scripts
    page = plain.new_page()
    for path, video in (('', english), ('cs/', czech), ('de/', english)):
        page.goto(url + path)
        assert page.get_attribute('#watch', 'href') == f'https://www.youtube.com/watch?v={video}'
    plain.close()


@pytest.mark.parametrize('path', ['blog/', 'cs/blog/pribeh/'])
def test_blog_measures_only_with_consent(browser, url, path):
    context = browser.new_context(locale='cs-CZ', viewport={'width': 390, 'height': 800})
    asked, problems = [], []
    context.route(lambda u: not u.startswith(url), lambda r: (asked.append(r.request.url), r.fulfill(body='')))
    page = context.new_page()
    page.on('pageerror', lambda e: problems.append(str(e)))
    page.goto(url + path)
    page.wait_for_load_state('networkidle')
    words = tool.load()['cs' if path.startswith('cs/') else 'en']['website']
    assert page.inner_text('#askt') == words['ck'] and page.locator('#ask').is_visible() and asked == []
    page.click('#ask [value=denied]')
    page.reload()
    page.wait_for_load_state('networkidle')
    assert page.locator('#ask').is_hidden() and asked == []
    page.click('#privacy summary')
    page.click('#cookies')  # the choice can be changed
    with page.expect_request('https://www.googletagmanager.com/**'):
        page.click('#ask [value=granted]')
    page.goto(url)  # the choice is valid for the home page too
    page.wait_for_load_state('networkidle')
    assert page.locator('#ask').is_hidden() and len(asked) == 2
    page.goto(url + path)
    page.wait_for_load_state('networkidle')
    page.evaluate("document.querySelector('a.go').addEventListener('click', (e) => e.preventDefault())")
    page.evaluate("document.querySelector('a.go').click()")
    assert page.evaluate("window.dataLayer.map((a) => [...(a.length ? a : [])]).filter((a) => a[1] === 'open_app').map((a) => a[2].page_language)") == ['cs' if path.startswith('cs/') else 'en']
    page.evaluate("document.cookie = '_ga=1;path=/'")
    page.click('#privacy summary')
    page.click('#cookies')
    with page.expect_navigation():
        page.click('#ask [value=denied]')
    page.wait_for_load_state('networkidle')
    assert '_ga' not in page.evaluate('document.cookie') and len(asked) == 3 and problems == []
    context.close()


def test_nothing_is_measured_without_consent(browser, url):
    context = browser.new_context(locale='en-US')
    asked = []
    context.route(lambda u: not u.startswith(url), lambda r: (asked.append(r.request.url), r.fulfill(body='')))
    page = context.new_page()
    page.goto(url)
    page.wait_for_load_state('networkidle')
    assert page.locator('#ask').is_visible() and asked == []
    page.click('#ask [value=denied]')
    page.reload()
    page.wait_for_load_state('networkidle')
    assert page.locator('#ask').is_hidden() and asked == []
    page.click('#privacy summary')
    page.click('#cookies')  # the choice can be changed
    with page.expect_request('https://www.googletagmanager.com/**'):
        page.click('#ask [value=granted]')
    page.reload()
    page.wait_for_load_state('networkidle')
    assert len(asked) == 2 and page.locator('#ask').is_hidden()
    page.evaluate("document.cookie = '_ga=1;path=/'")
    page.click('#privacy summary')
    page.click('#cookies')
    with page.expect_navigation():
        page.click('#ask [value=denied]')
    page.wait_for_load_state('networkidle')
    assert '_ga' not in page.evaluate('document.cookie') and len(asked) == 2
    page.goto(url + 'play/')
    page.wait_for_load_state('networkidle')
    assert len(asked) == 2  # never in the app
    context.close()


@pytest.mark.parametrize('path, code', [('', 'en'), ('cs/', 'cs')])
def test_the_app_leads_to_what_data_we_collect(browser, url, path, code):
    page = browser.new_page()
    page.goto(url + path + '#privacy')
    page.wait_for_load_state('networkidle')
    words = tool.load()[code]['website']
    assert page.evaluate("document.getElementById('privacy').open")
    points = [x.replace('\u00a0', ' ') for x in page.locator('#privacy li').all_text_contents()]
    assert points == [words[k].replace('<b>', '').replace('</b>', '') for k in ('prA', 'prB1', 'prC', 'prD', 'prE')]
    page.close()
