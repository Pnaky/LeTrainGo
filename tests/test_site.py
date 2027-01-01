"""The website around the app."""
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


@pytest.mark.parametrize('width', [360, 821, 1000, 1240, 1241, 1366, 1920])
def test_buttons_are_laid_out_the_same_in_every_language(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 900}, locale='en-US')
    page.goto(url)
    page.evaluate('document.fonts.ready')
    for code in page.evaluate("[...document.querySelectorAll('#lang option')].map((o) => o.value)"):
        page.select_option('#lang', code)
        found = page.evaluate("""() => {
          const box = (q) => document.querySelector(q).getBoundingClientRect(), panel = box('.corner');
          const play = box('.corner .go'), news = box('.corner .cta a:not(.go)'), own = box('.own .go'), note = box('.own .go + *');
          return { news: news.top >= play.bottom ? 'below' : news.left >= play.right ? 'beside' : 'over', lines: news.height,
            room: panel.right - news.right, note: note.top >= own.bottom ? 'below' : note.left >= own.right ? 'beside' : 'over' };
        }""")
        assert found['news'] == ('beside' if width > 1240 else 'below'), (code, found)
        assert found['note'] == ('beside' if width > 1000 else 'below'), (code, found)
        assert found['lines'] < 50 and (width <= 820 or found['room'] >= 8), (code, found)
    page.close()


@pytest.mark.parametrize('width', [390, 700, 1000, 1150, 1240, 1440, 1800, 2200])
def test_pictures_are_aligned_and_the_train_passes_below_the_phones(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 900}, locale='cs-CZ')
    page.goto(url)
    found = page.evaluate("""() => {
      const box = (q) => document.querySelector(q).getBoundingClientRect();
      const train = Math.min(...[...document.querySelectorAll('.passing img')].map((e) => e.getBoundingClientRect().top));
      return { c: [box('.c .fr').top, box('.c .fr').bottom], d: [box('.d .fr').top, box('.d .fr').bottom], train,
        phones: Math.max(...[...document.querySelectorAll('.devices img')].map((e) => e.getBoundingClientRect().bottom)) };
    }""")
    if width > 620:
        assert found['c'] == pytest.approx(found['d'], abs=1)
    assert found['phones'] <= found['train'], found
    page.close()


@pytest.mark.parametrize('width', [390, 1021, 1366, 1920])
def test_trains_in_the_part_about_duplo_stay_below_the_text(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 900}, locale='en-US', reduced_motion='reduce')
    page.goto(url)
    for code in page.evaluate("[...document.querySelectorAll('#lang option')].map((o) => o.value)"):
        page.select_option('#lang', code)
        text, trains, menu = page.evaluate("""() => {
          const box = (q) => document.querySelector(q).getBoundingClientRect();
          return [Math.max(box('#duplo .say').bottom, box('#pad88 [value=previous]').bottom), Math.min(...[...document.querySelectorAll('#yard .chip')].map((e) => e.getBoundingClientRect().top)), box('header').height];
        }""")
        assert text <= trains and menu <= 62, code
    page.close()


@pytest.mark.parametrize('width', [340, 390, 768, 1337, 1920])
def test_both_trains_and_their_labels_are_in_view(browser, url, width):
    look = """() => { const box = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.right]; };
      return ['big', 'small'].map((n) => { const t = document.querySelector('.ride.' + n); return { train: box(t), label: box(t.querySelector('.chip')) }; }); }"""
    page = browser.new_page(viewport={'width': width, 'height': 860}, locale='en-US', reduced_motion='reduce')
    page.goto(url)
    page.locator('#yard').scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    duplo, city = page.evaluate(look)
    assert all(0 <= t['label'][0] and t['label'][1] <= width and width * .4 < t['train'][1] <= width for t in (duplo, city))
    assert duplo['label'][1] < city['label'][0] and duplo['train'][1] < city['train'][1] - 150  # the locomotive of the other train is not hidden
    for _ in range(5):
        page.click('#pad88 [value="1"]')  # DUPLO alone, all the way out of the view
    page.wait_for_function("""(width) => { const t = document.querySelector('.ride.big'), b = t.getBoundingClientRect(), c = t.querySelector('.chip').getBoundingClientRect();
      if (b.right > width + 20 && b.left < width - 150) return (window.seen = c.left >= 0 && c.right <= width) || 'lost'; }""", arg=width, timeout=20000)
    assert page.evaluate('window.seen')  # the label waits at the edge for the rest of the train
    page.close()


def test_remote_control_on_the_page(browser, url):
    page = browser.new_page(viewport={'width': 1366, 'height': 860}, locale='cs-CZ')
    page.goto(url)
    page.locator('#yard').scroll_into_view_if_needed()
    page.wait_for_function("document.querySelector('.ride.big b').textContent === '▶40'")  # the trains start by themselves
    speeds = lambda: [page.inner_text(f'.ride.{t} b') for t in ('big', 'small')]
    press = lambda *names: [page.click(f'#pad88 [value="{n}"]') for n in names]
    light = lambda: page.evaluate("getComputedStyle(document.getElementById('pad88')).getPropertyValue('--led')")
    red = light()
    press('1', '1', 'next', '-1')
    assert speeds() == ['▶80', '▶40'] and light() != red and page.locator('.ride.small.on').count() == 1
    press('-1', '-1')
    assert speeds() == ['▶80', '■']  # never from one direction straight into the other
    press('-1', 'previous', '0')
    assert speeds() == ['■', '◀20'] and light() == red
    press('all')
    assert speeds() == ['■', '■']
    where = lambda: page.evaluate("[...document.querySelectorAll('.ride')].map((e) => e.style.transform)")
    page.wait_for_timeout(1300)
    here = where()
    page.wait_for_timeout(300)
    assert where() == here
    press('1', '1', '1', '1', '1')
    page.wait_for_selector('.says.on', state='attached', timeout=15000)  # DUPLO went over a colored brick
    assert page.get_attribute('#pad88 [value="1"]', 'aria-label') == 'Rychleji'
    page.close()


@pytest.mark.parametrize('width', [1141, 1241, 1366, 1536])
def test_logo_moves_into_the_header_and_leads_home(browser, url, width):
    page = browser.new_page(viewport={'width': width, 'height': 800}, locale='de-DE')  # the longest names in the menu
    page.goto(url)
    page.add_style_tag(content='html{scroll-behavior:auto!important}')
    look = lambda: page.evaluate("""() => {
      const box = (q) => { const b = document.querySelector(q).getBoundingClientRect(); return { x: b.left, y: b.top, right: b.right, w: b.width }; };
      return { small: box('#home img'), big: box('.corner .home img'), menu: box('nav a'), head: box('header').y };
    }""")
    page.wait_for_function("document.documentElement.classList.contains('flying')")  # measured with the first frame, until then the big one is seen
    start = look()
    assert all(start['small'][k] == pytest.approx(start['big'][k], abs=1) for k in 'xyw')  # it starts exactly on the big one
    for way in range(0, 260, 20):
        page.evaluate('(y) => scrollTo(0, y)', way)
        page.wait_for_timeout(60)
        now = look()
        assert now['menu']['x'] == pytest.approx(start['menu']['x'], abs=1) and now['head'] == 0
        assert now['small']['y'] > 42 or now['small']['right'] < now['menu']['x'], way
    page.evaluate('scrollTo(0, 2000)')
    page.wait_for_function("document.querySelector('#home img').getBoundingClientRect().width < 95")
    page.click('#home')
    page.wait_for_function('scrollY === 0')
    assert page.url == url + 'de/'
    page.close()


def test_news_start_with_the_version_of_the_app():
    app, page = ((SITE / name).read_text(encoding='utf-8') for name in ('play/index.html', 'index.html'))
    version = re.search(r"const VERSION = '(\d+\.\d+)", app)[1]
    listed = re.findall(r'<i>(\d+\.\d+)\.\d+</i>', page[page.index('id="news"'):])
    assert listed[0] == version and listed == sorted(listed, key=lambda v: [int(n) for n in v.split('.')], reverse=True)


def test_readme_shows_the_version_of_the_app():
    version = re.search(r"const VERSION = '([\d.]+)'", (SITE / 'play/index.html').read_text(encoding='utf-8'))[1]
    for name in ('README.md', 'README.cs.md'):
        assert re.findall(r'badge/\w+-([\d.]+)-FF7A00', (SITE.parent / name).read_text(encoding='utf-8')) == [version], name


def test_listed_sets_have_a_drawing_in_the_app(browser, url):
    page = browser.new_page(locale='en-US')
    page.goto(url)
    listed = {t for t in page.locator('.line b').all_inner_texts() if t.isdigit()}
    assert all(a.get_attribute('href').endswith('/' + a.inner_text()) for a in page.locator('a.num').all()) and page.locator('.line a.num').count() == len(listed)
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


def test_control_on_the_page_looks_like_the_app(browser, url):
    """The website shows the control of the app, so a change of the card has to come to both."""
    fake = (pathlib.Path(__file__).parent / 'fake_hub.js').read_text(encoding='utf-8').replace('__REMEMBER__', 'false')
    context = browser.new_context(viewport={'width': 1700, 'height': 900}, locale='cs-CZ')
    site = context.new_page()
    site.goto(url)
    app = browser.new_page(viewport={'width': 500, 'height': 800}, locale='cs-CZ')
    app.add_init_script(fake + "\nlocalStorage.setItem('vlaky-guide', '1')")
    app.goto(url + 'play/')
    app.click('#add')
    app.locator('#sets .setrow', has_text='60336').click()
    app.click('#colors .pick:nth-child(2)')
    app.click('#done')
    pairs = {'.card': '#card', '.badge': '#card .badge', '.badge svg': '#card .badge svg', '.badge .rails': '#card .rails', '.name': '#card b', '.info': '#card .info',
             '.lamp': '#light', '.wait': '#wait', '.halt': '#halt', '.back': '#back', '.fwd': '#ahead', 'input': '#speed',
             **{f'.card > .wind i:nth-child({i})': f'#card .wind i:nth-child({i})' for i in (1, 2, 3)}}
    style = '''(all) => all.map((s) => { const c = getComputedStyle(document.querySelector(s));
      return ['height', 'backgroundColor', 'backgroundImage', 'borderRadius', 'opacity'].map((k) => c[k]).join('|'); })'''
    differ = lambda: [(a, x, y) for (a, b), x, y in zip(pairs.items(), app.evaluate(style, list(pairs)), site.evaluate(style, list(pairs.values()))) if x != y]
    assert not differ()
    drawing = "(s) => document.querySelector(s).innerHTML"
    assert app.evaluate(drawing, '.badge svg') == site.evaluate(drawing, '#card .badge svg')
    for page, forward, clock in ((app, '.fwd', '.wait'), (site, '#ahead', '#wait')):
        page.click(forward)
        page.click(clock)
    for page, ring in ((app, '.wait .ring'), (site, '#wait .ring')):
        page.wait_for_selector(ring)
    pairs['.ring svg'] = '#wait .ring svg'  # the countdown on the button
    assert not differ()
    assert app.inner_text('.state') == site.inner_text('#state')
    app.close()
    context.close()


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
    here = way()
    page.wait_for_function("(x) => parseFloat(document.querySelector('.rail').style.backgroundPositionX) !== x", arg=here)  # it rolls a little like a real train
    page.wait_for_function("!document.getElementById('halt').classList.contains('go2')", timeout=2500)
    here = way()
    page.wait_for_timeout(300)
    assert way() == here and page.inner_text('#now') == '' and page.is_disabled('#wait')
    page.click('#back')
    page.click('#back')
    page.wait_for_timeout(500)
    assert page.inner_text('#now') == '◀20' and way() != here
    page.click('#wait')
    page.wait_for_function("document.getElementById('state').textContent === 'v zastávce' && /^(10|9)$/.test(document.getElementById('wait').textContent)")
    page.click('#wait')  # a second tap leaves right away
    assert page.inner_text('#now') == '◀20'
    levels = [page.click('#light') or page.get_attribute('#light', 'data-level') for _ in range(3)]
    assert levels == ['100', '30', '0']
    page.locator('footer .go').scroll_into_view_if_needed()  # never two of the same buttons on one screen
    page.wait_for_selector('#bar:not(.on)', state='attached')
    assert page.get_attribute('#author', 'href') == 'https://www.janpnakovic.cz/'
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
        assert page.locator('.line a.num').count() == 16 and data['website']['set_60337'] in page.inner_text('.line')  # the sets are there without scripts too
        image = get('meta[property="og:image"]')
        assert (SITE / image.removeprefix(tool.ADDRESS)).exists()
    context.close()
    page = browser.new_page(locale='cs-CZ')
    page.goto(url + '?utm_source=x#sets')  # the address follows the language on the screen
    assert page.url == url + 'cs/?utm_source=x#sets'
    page.goto(url + 'de/')  # a shared link wins over the language of the browser
    assert page.inner_text('#features h2') == 'Funktionen' and page.url == url + 'de/'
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
    assert page.evaluate("[...document.querySelectorAll('.card')].map((e) => e.id).sort()") == sorted(blog.LIST)
    page.click(f'#{name} a')
    assert page.url == url + blog.LIST[name][lang]['path']
    page.evaluate("document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })")
    page.wait_for_load_state('networkidle')
    page.wait_for_function('[...document.images].every((i) => i.complete)')
    assert problems == [] and page.evaluate("[...document.images].filter((i) => !i.naturalWidth).map((i) => i.src)") == []
    assert page.evaluate('document.documentElement.scrollWidth') <= 340
    get = lambda s, a='content': page.get_attribute(s, a)
    here = tool.ADDRESS + blog.LIST[name][lang]['path']
    assert page.locator('.next .card').count() == 3 and page.locator(f'.next #{name}').count() == 0
    assert get('html', 'lang') == lang and page.title() == page.inner_text('h1').replace('\xa0', ' ') == get('meta[property="og:title"]')
    assert get('link[rel=canonical]', 'href') == here == get('meta[property="og:url"]') and f'<loc>{here}</loc>' in tool.sitemap(tool.load())
    inside = page.evaluate("[...document.querySelectorAll('a')].map((a) => a.getAttribute('href')).filter((h) => h.startsWith('/'))")
    assert all((SITE / h.split('#')[0].strip('/') / 'index.html').exists() for h in inside)
    assert all(h.startswith('/' + blog.PATHS[lang]) for h in inside if h.strip('/').split('/')[-1] in {i[lang]['path'].strip('/').split('/')[-1] for i in blog.LIST.values()})
    assert page.locator('#lang option:checked').inner_text() == tool.load()[lang]['language']  # the language of this page, as on the home page
    with page.expect_navigation():
        page.select_option('#lang', '/' + blog.LIST[name][other]['path'])
    assert page.url == url + blog.LIST[name][other]['path']
    page.click('header .home')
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
        links = page.evaluate("Object.fromEntries([...document.querySelectorAll('a[data-cs]')].map((a) => [a.id, a.getAttribute('href')]))")
        lang = 'cs' if code == 'cs' else 'en'
        assert links['blog'] == links['blog2'] == '/' + blog.PATHS[lang]
        assert all(links[name] == '/' + blog.LIST[name][lang]['path'] for name in blog.LIST if name in links) and len(links) == 7
        page.click('header #blog')
        assert page.url == url + blog.PATHS[lang]
        page.close()


def test_video_asks_youtube_for_nothing_before_a_click(browser, url):
    czech, english = '22MZKCF_u28', 'HpzEqhczbP0'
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
    page.select_option('#lang', 'en')  # another video, so the picture is back
    assert page.locator('#screen iframe').count() == 0 and page.get_attribute('#watch', 'href').endswith(english)
    page.focus('#watch')
    page.keyboard.press('Enter')
    page.wait_for_selector(f'#screen iframe[src*="{english}"]')
    page.select_option('#lang', 'de')  # the same video goes on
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
    page.click('a.go >> nth=0')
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
