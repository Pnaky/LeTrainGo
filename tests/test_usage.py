"""Helping with development: what the app counts, when it asks and what it sends. The counter itself is in test_counter.py."""
import json

HIDE = "Object.defineProperty(document, 'hidden', { value: true, configurable: true }), document.dispatchEvent(new Event('visibilitychange')), delete document.hidden"


def drive(page, speed='40', train=0):
    page.locator('input[type=range]').nth(train).fill(speed)
    page.wait_for_timeout(500)


def long_ride(page):
    drive(page)
    page.evaluate('trains[0].ride.since -= 31000')
    page.click('.halt')


def received(page, site, count=1):
    for _ in range(40):
        if len(site.server.received) >= count:
            break
        page.wait_for_timeout(50)
    page.wait_for_timeout(200)
    assert len(site.server.received) == count
    return [json.loads(x) for x in site.server.received]


def test_nothing_is_kept_or_sent_without_consent(start, site):
    page = start(trains=1)
    long_ride(page)
    page.wait_for_selector('#helpask')
    page.evaluate(HIDE)
    page.click('#helpno')
    drive(page)
    page.evaluate(HIDE)
    page.wait_for_timeout(500)
    assert site.server.received == [] and page.evaluate("localStorage.getItem('vlaky-unsent')") is None
    page.reload()  # asked only once
    page.evaluate('connectTrain(null)')
    page.wait_for_selector('.card:not(.offline)')
    long_ride(page)
    page.wait_for_timeout(500)
    assert page.locator('#helpask').is_hidden()


def test_the_question_waits_for_a_longer_ride_and_for_all_trains_to_stop(start):
    page = start(trains=2)
    drive(page)
    page.click('.halt >> nth=0')
    page.wait_for_timeout(400)
    assert page.locator('#helpask').is_hidden()
    drive(page, train=1)
    long_ride(page)
    page.wait_for_timeout(400)
    assert page.locator('#helpask').is_hidden()
    page.click('#stop')
    page.wait_for_timeout(300)
    long_ride(page)
    page.wait_for_selector('#helpask')
    drive(page)  # gives way to playing
    assert page.locator('#helpask').is_hidden()


def test_summary_of_a_play(start, site):
    page = start(trains=2)
    long_ride(page)
    page.click('#helpyes')
    assert 'Nastavení' in page.inner_text('#msg')
    page.evaluate("setPicture(trains[0], 'expres'); trains[0].name = 'Tajné jméno'; save(); play.time = 22 * 60000")
    drive(page, '60')
    drive(page, '30', train=1)
    page.click('.wait >> nth=0')
    page.wait_for_timeout(300)
    page.click('.wait >> nth=0')  # leaves the station, still the same ride
    page.wait_for_timeout(300)
    page.click('.halt >> nth=0')
    page.wait_for_timeout(300)
    drive(page, '-20')
    page.click('#stop')
    page.wait_for_timeout(300)
    page.click('.lamp >> nth=0')
    drive(page)
    page.evaluate('trains[0].device.gatt.disconnect()')  # out of range while moving
    drive(page, '20', train=1)
    page.evaluate(HIDE)
    [sent] = received(page, site)
    assert sent.pop('counts') == {'go': 5, 'stop station': 1, 'stop button': 1, 'back': 1, 'stop all': 2, 'light': 1, 'lost': 1, 'stop hidden': 1}
    assert sent == {'version': page.evaluate('VERSION'), 'lang': 'cs', 'icon': False, 'minutes': 22, 'trains': 2, 'moving': 2, 'top': 60, 'kid': False, 'guests': 0,
                    'motors': [2, 2], 'pictures': ['expres', 'icon']}
    assert 'Tajn' not in site.server.received[0] and page.evaluate('trains[0].mac') not in site.server.received[0]
    page.evaluate(HIDE)  # nothing happened since
    page.wait_for_timeout(300)
    assert len(site.server.received) == 1


def test_child_mode_and_the_end_of_play(start, site):
    page = start(trains=1)
    page.evaluate('setHelp(true)')
    page.click('#play')
    page.click('#ends button >> nth=2')
    page.click('#ends button >> nth=0')  # no end, nothing to count
    page.click('#ends button >> nth=2')
    page.click('#kidon')
    page.click('.fwd')
    page.wait_for_timeout(300)
    page.evaluate('end.at = Date.now()')
    page.wait_for_selector('#sleep[open]')
    page.locator('#more5').focus()
    page.keyboard.press('Enter')
    page.wait_for_selector('#sleep', state='hidden')
    page.evaluate('end.at = Date.now()')  # the five minutes are over
    page.wait_for_selector('#sleep[open]')
    page.wait_for_timeout(300)
    page.evaluate(HIDE)
    [sent] = received(page, site)
    assert sent['kid'] is True and sent['counts'] == {'end 20': 2, 'go': 1, 'stop off': 1, 'end reached': 1, 'end more': 1}
    page.evaluate("localStorage.setItem(END, JSON.stringify({ at: Date.now() - 60000, minutes: 20 }))")
    page.reload()  # opened again later that day, the trains still sleep
    page.wait_for_selector('#sleep[open]')
    page.wait_for_timeout(300)
    page.evaluate(HIDE)
    page.wait_for_timeout(300)
    assert len(site.server.received) == 1


def test_connection_problems_and_closing_the_page(start, site):
    page = start()
    page.evaluate('setHelp(true)')
    page.evaluate("navigator.bluetooth.requestDevice = async () => { throw new DOMException('x', 'NotFoundError') }, 1")
    page.evaluate('connectTrain(null)')
    page.evaluate("navigator.bluetooth.requestDevice = async () => { throw new DOMException('x', 'NetworkError') }, 1")
    page.evaluate('connectTrain(null)')
    page.reload()
    assert received(page, site)[0]['counts'] == {'connect cancelled': 1, 'connect failed NetworkError': 1}


def test_play_without_internet_is_sent_later(start, site):
    page = start(trains=1)
    page.evaluate('setHelp(true)')
    page.context.set_offline(True)
    for _ in range(2):
        drive(page)
        page.evaluate(HIDE)
    assert site.server.received == [] and page.evaluate('readUnsent().length') == 2
    site.server.answer = 503  # the counter does not work, nothing is lost
    page.context.set_offline(False)
    received(page, site, 1)
    assert page.evaluate('readUnsent().length') == 2
    site.server.answer = 204
    page.reload()
    received(page, site, 3)
    assert page.evaluate('readUnsent().length') == 0


def test_switch_in_settings(start, site):
    page = start(trains=1)
    page.click('#gear')
    assert not page.locator('#help').is_checked()
    page.check('#help')
    page.reload()
    page.click('#gear')
    assert page.locator('#help').is_checked()
    page.evaluate("saveUnsent(['{}'])")
    page.uncheck('#help')
    assert page.evaluate("[play, localStorage.getItem('vlaky-help'), localStorage.getItem('vlaky-unsent')]") == [None, 'no', None]


def open_question(page):
    for _ in range(5):
        page.click('#gnext')
    return page.evaluate("[...document.querySelectorAll('[data-help]')].map((b) => b.getAttribute('aria-pressed'))")


def test_guide_asks_too(start, site):
    page = start(guide=True)
    assert open_question(page) == ['false', 'false']  # nothing is chosen in advance
    page.click('[data-help=yes]')
    assert page.evaluate("[!!play, localStorage.getItem('vlaky-help')]") == [True, 'yes']
    assert page.get_attribute('[data-help=yes]', 'aria-pressed') == 'true' and 'Děkujeme' in page.inner_text('#gmsg')
    page.click('[data-help=no]')
    assert page.evaluate("[play, localStorage.getItem('vlaky-help')]") == [None, 'no'] and page.inner_text('#gmsg') == ''


def test_guide_without_an_answer_leaves_the_question_for_later(start, site):
    page = start(guide=True)
    open_question(page)
    page.click('#gnext')
    page.click('#gnext')
    assert page.evaluate("[play, localStorage.getItem('vlaky-help')]") == [None, None]
    page.evaluate('offerHelp()')
    assert page.locator('#helpask').is_visible()


def test_question_in_the_guide_fits_in_every_language(start):
    page = start(size=(360, 640), guide=True)
    page.add_style_tag(content='* { font-family: Verdana, "DejaVu Sans", sans-serif !important }')  # a wide font, phones have different ones
    open_question(page)
    for lang in page.evaluate('Object.keys(LANGUAGES)'):
        page.evaluate('(l) => { prefs.lang = l; applyPrefs(); }', lang)
        assert page.evaluate("(() => { const d = document.querySelector('#guide'); return d.scrollWidth <= d.clientWidth && document.querySelector('#gnext').getBoundingClientRect().top < d.getBoundingClientRect().bottom - 10 && document.querySelectorAll('[data-help]').length === 2 })()"), lang


def test_question_fits_in_every_language(start):
    from test_app import fits
    for size in ((360, 640), (384, 692), (1280, 728), (1024, 768), (800, 1208), (962, 601)):
        page = start(size=size, trains=4)
        page.evaluate('offerHelp()')
        for lang in page.evaluate('Object.keys(LANGUAGES)'):
            page.evaluate('(l) => { prefs.lang = l; applyPrefs(); }', lang)
            assert fits(page) == [], (size, lang)
            assert page.evaluate("[...document.querySelectorAll('#helpask button')].every((b) => b.scrollWidth <= b.clientWidth)"), (size, lang)


def test_openings_are_counted(start, site):
    page = start()
    page.reload()  # not a new start
    page.wait_for_timeout(300)
    page.context.new_page().goto(site.url)
    page.wait_for_timeout(300)
    assert [json.loads(x) for x in site.server.opened] == [{'opened': 'first'}, {'opened': 'start'}] and site.server.received == []


def test_a_copy_on_another_address_counts_nothing(start, site):
    file = site.folder / 'index.html'
    file.write_text(file.read_text(encoding='utf-8').replace("const HOME = 'http://127", "const HOME = 'https://127"), encoding='utf-8')
    page = start(trains=1)
    long_ride(page)
    page.wait_for_timeout(400)
    assert page.locator('#helpask').is_hidden() and site.server.opened == []
    assert page.evaluate('PAGES.length') == 6  # no question in the guide either
    page.click('#gear')
    assert page.locator('#helprow').is_hidden()


def test_a_copy_from_a_disk_only_shows_the_question(start, site):
    page = start()
    site.server.opened.clear()
    page.goto((site.folder / 'index.html').as_uri())
    page.evaluate('connectTrain(null)')
    page.wait_for_selector('.card:not(.offline)')
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    assert page.evaluate('PAGES.length') == 7
    page.evaluate('openGuide(5)')
    page.click('[data-help=yes]')
    assert page.get_attribute('[data-help=yes]', 'aria-pressed') == 'true'
    page.click('#gclose')
    page.click('#gear')
    assert page.locator('#helprow').is_visible() and page.locator('#help').is_checked()
    page.click('#settings .closer')
    long_ride(page)
    page.evaluate(HIDE)
    page.reload()  # the answer is saved now
    page.wait_for_timeout(300)
    assert page.evaluate("[play, localStorage.getItem('vlaky-unsent')]") == [None, None]
    assert site.server.opened == site.server.received == []
