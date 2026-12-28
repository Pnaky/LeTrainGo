import pytest
import json
import re


def powers(page, n):
    return page.evaluate("n => fake.log.filter(x => x.n === n && x.power !== null).map(x => x.power)", n)


BRAKE = 127


def names(page):
    return page.locator('.name').all_inner_texts()


def fits(page):
    """Nothing sticks out of its card, no sideways scrolling."""
    return page.evaluate("""() => {
      const box = e => e.getBoundingClientRect(), bad = [];
      document.querySelectorAll('.card').forEach((c, i) => { const b = box(c); c.querySelectorAll('button,input,.info').forEach(e => {
        if (e.offsetHeight && getComputedStyle(e).visibility !== 'hidden') { const q = box(e); if (q.bottom > b.bottom + 1 || q.right > b.right + 1) bad.push(i + e.className); } }); });
      if (document.documentElement.scrollWidth > innerWidth) bad.push('sideways');
      return bad; }""")


# --- driving ---

def test_choosing_a_train_sets_the_direction_of_its_motor(start):
    page = start(trains=1)
    swapped = page.locator('#reversed')

    def choose(name):
        page.click('#choose')
        page.locator('#sets .setrow', has_text=name).click()
        page.click('#picked')

    page.locator('input[type=range]').fill('30')
    page.wait_for_function("fake.log.some(x => x.power === 30)")
    page.click('.name')
    choose('60509')
    assert swapped.is_checked()
    page.wait_for_timeout(150)
    assert powers(page, 1)[-1] == 0  # a running train stops first
    page.click('#done')
    page.locator('input[type=range]').fill('30')
    page.wait_for_function("fake.log.some(x => x.power === -30)")
    page.click('.halt')

    page.click('.name')
    swapped.set_checked(False, force=True)  # built differently: tapping the same train again keeps it
    choose('60509')
    assert not swapped.is_checked()
    choose('60337')
    choose('60509')
    assert swapped.is_checked()
    choose('jen ikona')  # says nothing about the motor
    assert swapped.is_checked()
    choose('60337')
    assert not swapped.is_checked()


def test_speed_changes_smoothly_and_stop_is_immediate(start):
    page = start(trains=1)
    page.locator('input[type=range]').fill('60')
    page.wait_for_function("fake.log.some(x => x.power === 60)")
    ramp = powers(page, 1)
    assert max(b - a for a, b in zip([0] + ramp, ramp)) <= 13
    page.click('.halt')
    page.wait_for_timeout(1300)
    assert powers(page, 1)[-2:] == [60, 0]  # no braking with the motor unless switched on


def test_braking_with_the_motor_is_optional(start):
    page = start(trains=1)
    page.click('#gear')
    assert not page.locator('[data-pref=brake]').is_checked()
    page.locator('[data-pref=brake]').check()
    page.reload()
    page.evaluate('fake.pick = 1')
    page.click('.again')
    page.wait_for_function("document.querySelectorAll('.card:not(.offline)').length === 1")
    page.locator('input[type=range]').fill('60')
    page.wait_for_function("fake.log.some(x => x.power === 60)")
    page.click('.halt')
    page.wait_for_timeout(150)
    assert powers(page, 1)[-2:] == [60, BRAKE]
    page.wait_for_timeout(1200)
    assert powers(page, 1)[-2:] == [BRAKE, 0]  # the train can be pushed by hand again
    page.locator('input[type=range]').fill('20')
    page.wait_for_function("fake.log.at(-1).power === 20")
    page.click('.halt')
    page.wait_for_timeout(300)
    page.locator('input[type=range]').fill('20')  # leaves before the brake is released
    page.wait_for_timeout(1500)
    assert powers(page, 1)[-1] == 20 and 0 not in powers(page, 1)[-3:]


def test_stop_button_is_red_only_while_the_train_moves(start):
    page = start(trains=2)
    color = lambda i: page.evaluate("i => getComputedStyle(document.querySelectorAll('.halt')[i]).backgroundColor", i)
    red = 'rgb(211, 47, 47)'
    assert color(0) != red
    page.locator('.fwd').nth(0).click()
    assert color(0) == red and color(1) != red
    page.locator('.back').nth(0).click()  # slowing down, the motor still turns
    assert color(0) == red
    page.wait_for_timeout(600)
    assert color(0) != red


def test_stop_all_and_hidden_page_stop_every_train(start):
    page = start(trains=2)
    for stop in ("document.querySelector('#stop').click()",
                 "Object.defineProperty(document, 'hidden', { value: true, configurable: true }), document.dispatchEvent(new Event('visibilitychange')), delete document.hidden"):
        for i in (0, 1):
            page.locator('input[type=range]').nth(i).fill('40')
        page.wait_for_timeout(900)
        page.evaluate(stop)
        page.wait_for_timeout(200)
        assert powers(page, 1)[-1] == 0 and powers(page, 2)[-1] == 0


def test_station_stop_leaves_by_itself(start):
    page = start(trains=1)
    page.click('#gear')
    page.locator('[data-pref=wait]').select_option(label='5 s')
    page.locator('#settings .closer').click()
    page.locator('input[type=range]').fill('30')
    page.wait_for_timeout(700)
    page.click('.wait')
    page.wait_for_timeout(1500)
    assert page.inner_text('.state') == 'v zastávce' and powers(page, 1)[-1] == 0
    page.wait_for_timeout(5500)
    assert powers(page, 1)[-1] == 30


def test_battery_stays_in_place_when_the_train_starts(start):
    page = start(trains=1)
    place = "(() => { const b = document.querySelector('.bat').getBoundingClientRect(); return [b.left, b.top, b.right]; })()"
    before = page.evaluate(place)
    page.locator('input[type=range]').fill('-100')
    assert page.evaluate(place) == before and fits(page) == []


def test_held_train_is_stopped_and_free_train_is_not(start):
    page = start(trains=1)
    page.click('.badge')
    page.click('#guardrow')
    page.click('#done')
    page.locator('input[type=range]').fill('40')
    page.wait_for_timeout(6500)
    assert powers(page, 1)[-1] == 40
    page.evaluate('fake.stall = 1')
    page.wait_for_function("document.querySelector('.stuck')", timeout=4000)
    assert powers(page, 1)[-1] == 0


def test_weak_signal_warns_and_never_stops_the_train(start):
    page = start(trains=2)
    far = page.locator('#far')
    signal = lambda dbm: page.evaluate('x => { for (let i = 0; i < 6; i++) fake.signal(1, x); }', dbm)
    state = lambda: page.locator('.state').nth(0).inner_text()
    signal(-95)
    assert state() == 'slabý signál' and far.is_hidden()  # a standing train says it only on its card
    page.locator('input[type=range]').nth(0).fill('40')
    page.wait_for_timeout(900)
    assert 'Vlak 1 je skoro mimo dosah' in far.inner_text() and powers(page, 1)[-1] == 40
    assert page.evaluate("document.querySelector('#far').getBoundingClientRect().bottom <= document.querySelector('#stop').getBoundingClientRect().top")
    signal(-85)  # a little better is not enough, the warning would flicker
    assert far.is_visible()
    signal(0)  # the hub does not know
    assert far.is_visible()
    signal(-60)
    assert far.is_hidden() and '77' in state()
    signal(-95)
    page.locator('.halt').nth(0).click()
    assert far.is_hidden()


def test_lost_connection_tells_how_to_stop_the_train(start):
    page = start(trains=2)
    far = page.locator('#far')
    page.evaluate('trains[1].device.gatt.disconnect()')
    assert far.is_hidden()  # it was standing
    page.locator('input[type=range]').nth(0).fill('40')
    page.evaluate('trains[0].device.gatt.disconnect()')
    assert 'Vlak 1 ztratil spojení' in far.inner_text() and 'zeleným tlačítkem' in far.inner_text()
    page.locator('.again').nth(0).click()
    page.wait_for_function("trains[0].connected")
    page.wait_for_function("document.querySelector('#far').hidden")
    page.locator('input[type=range]').nth(0).fill('40')
    page.evaluate('trains[0].device.gatt.disconnect()')
    far.click()
    assert far.is_hidden()


def test_turning_the_hub_off_by_its_button_is_no_lost_connection(start):
    page = start(trains=1)
    page.locator('input[type=range]').fill('40')
    page.evaluate('fake.button(1)')
    page.wait_for_selector('.card.offline')
    assert page.locator('#far').is_hidden()


# --- name in the hub ---

def test_name_is_saved_in_the_hub(start):
    page = start()
    hub = lambda: page.evaluate('fake.names[1] ?? null')
    page.click('#add')
    page.locator('#sets .setrow', has_text='60509').click()
    assert page.locator('#hubname').is_checked() and page.inner_text('#hubnote') == 'v seznamu při připojení bude „Pristavni“'
    page.fill('#ename', 'Žluťoučký kůň 12345')
    assert page.inner_text('#hubnote') == 'v seznamu při připojení bude „Zlutoucky kun“'
    assert hub() is None  # nothing is written before the dialog closes
    page.click('#done')
    page.wait_for_function("fake.names[1] === 'Zlutoucky kun'")
    assert names(page) == ['Žluťoučký kůň 12345']

    page.click('.name')
    page.locator('#hubname').set_checked(False, force=True)
    assert page.inner_text('#hubnote') == 'hub si nechá dosavadní jméno'
    page.fill('#ename', 'Jiný')
    page.click('#done')
    page.wait_for_timeout(200)
    assert hub() == 'Zlutoucky kun'

    page.click('.name')  # renamed without a connection, written when the train connects
    page.locator('#hubname').set_checked(True, force=True)
    page.evaluate('trains[0].device.gatt.disconnect()')
    page.fill('#ename', 'Expres')
    page.click('#done')
    page.wait_for_timeout(200)
    assert hub() == 'Zlutoucky kun'
    page.click('.again')
    page.wait_for_function("fake.names[1] === 'Expres'")


def test_name_in_the_hub_of_a_saved_train_stays_until_allowed(start):
    page = start(trains=1)
    page.wait_for_function("fake.log.filter(x => x.m.slice(0, 3).join() === '1,1,1').length === 2")  # the name of the new train is written twice
    page.evaluate("const old = JSON.parse(localStorage.getItem('vlaky')); delete old[0].hubName; localStorage.setItem('vlaky', JSON.stringify(old)); localStorage.setItem('fake-names', '{\"1\":\"HUB NO.4\"}')")
    page.reload()  # saved by a version that did not know this
    page.evaluate('fake.pick = 1')
    page.click('.again')
    page.wait_for_selector('.card:not(.offline)')
    page.click('.name')
    assert not page.locator('#hubname').is_checked()
    page.fill('#ename', 'Expres')
    page.click('#done')
    page.wait_for_timeout(200)
    assert page.evaluate('fake.names[1]') == 'HUB NO.4'


# --- settings ---

def test_top_speed_limits_slider_buttons_and_a_running_train(start):
    page = start(trains=1)
    page.locator('input[type=range]').fill('100')
    page.click('#gear')
    page.locator('[data-pref=max]').select_option(label='40 %')
    page.locator('[data-pref=step]').select_option(label='20 %')
    page.locator('#settings .closer').click()
    assert page.inner_text('.speed') == '▶40' and page.locator('.fwd').is_disabled()
    page.wait_for_timeout(1500)
    assert powers(page, 1)[-1] == 40
    for _ in range(4):
        if page.locator('.back').is_enabled():
            page.click('.back')
    assert page.inner_text('.speed') == '◀40'
    page.reload()
    assert page.get_attribute('input[type=range]', 'max') == '40'


def test_language_follows_the_device_and_can_be_changed(start):
    page = start(trains=1, lang='en-US')
    assert page.inner_text('#stop') == 'STOP ALL' and names(page) == ['Train 1']
    page.click('#gear')
    page.locator('[data-pref=lang]').select_option(label='Čeština')
    assert page.inner_text('#settings h2') == 'Nastavení' and page.inner_text('#stop') == 'ZASTAVIT VŠE'
    page.reload()
    assert page.inner_text('#stop') == 'ZASTAVIT VŠE' and page.get_attribute('html', 'lang') == 'cs'


def test_website_link_looks_like_the_other_rows(start):
    page = start()
    page.click('#gear')
    look = "(id) => { const s = getComputedStyle(document.getElementById(id)); return [s.color, s.textDecorationLine, s.backgroundColor, s.fontSize]; }"
    assert page.evaluate(look, 'web') == page.evaluate(look, 'openguide')


def test_every_language_fits_the_phone(start):
    page = start(trains=1, lang='en-US')
    page.click('#gear')
    for code, name in page.evaluate('Object.entries(LANGUAGES)'):
        page.locator('[data-pref=lang]').select_option(label=name)
        assert page.get_attribute('html', 'lang') == code
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#settings button, #settings label, #stop')].every((e) => e.scrollWidth <= e.clientWidth + 1)"), code


def test_new_train_asks_which_one_it_is(start):
    page = start()
    shown = lambda s: page.locator(s).is_visible()
    choose = lambda text: page.locator('#sets .setrow', has_text=text).click()
    page.click('#add')
    page.wait_for_selector('#picker')
    assert not shown('#picked') and page.locator('#sets [aria-pressed=true]').count() == 0
    page.keyboard.press('Escape')
    assert shown('#picker')  # the answer cannot be skipped
    choose('60509')
    page.wait_for_selector('#edit')
    assert not shown('#picker') and not shown('#efoot') and page.inner_text('#etitle') == 'Nový vlak'
    assert page.input_value('#ename') == 'Přístavní' and page.locator('#reversed').is_checked() and 'obráceně' in page.inner_text('#swapnote')
    page.click('#choose')  # a mistake, back to the list
    choose('jen ikona')
    assert page.input_value('#ename') == 'Vlak 1' and not page.locator('#reversed').is_checked()
    page.click('#choose')
    choose('60337')
    page.locator('#colors .pick').nth(4).click()
    page.locator('#reversed').check(force=True)  # the direction can be changed
    page.click('#done')
    assert page.evaluate('[trains[0].name, trains[0].set, trains[0].color, trains[0].reversed]') == ['Expres', 'expres', 4, True]

    page.click('#add')  # another one of the same type
    choose('60337')
    assert page.input_value('#ename') == 'Expres 2'
    assert page.locator('#colors .pick').nth(4).is_disabled()
    page.fill('#ename', 'Rychlík')
    page.click('#choose')
    choose('60197')
    assert page.input_value('#ename') == 'Rychlík'  # typed by hand
    page.click('#done')
    assert names(page) == ['Expres', 'Rychlík']

    page.reload()  # a saved train asks nothing
    page.evaluate('fake.pick = 1')
    page.locator('.again').nth(0).click()
    page.wait_for_function("document.querySelectorAll('.card:not(.offline)').length === 1")
    page.wait_for_timeout(200)
    assert page.locator('dialog[open]').count() == 0
    page.locator('.name').nth(0).click()
    assert shown('#efoot') and page.inner_text('#etitle') == 'Upravit vlak'
    page.click('#choose')
    assert shown('#picked')


def test_order_can_be_changed_by_buttons_and_dragging(start):
    page = start(trains=3)
    page.click('#gear')
    page.locator('.orow .down').nth(0).click()
    assert names(page) == ['Vlak 2', 'Vlak 1', 'Vlak 3']
    page.locator('.grip').nth(2).scroll_into_view_if_needed()
    a, b = page.locator('.grip').nth(2).bounding_box(), page.locator('.grip').nth(0).bounding_box()
    page.mouse.move(a['x'] + 20, a['y'] + 25)
    page.mouse.down()
    for step in range(1, 11):
        page.mouse.move(a['x'] + 20, a['y'] + 25 + (b['y'] - a['y'] - 10) * step / 10)
    page.mouse.up()
    assert names(page) == ['Vlak 3', 'Vlak 2', 'Vlak 1']
    page.reload()
    assert names(page) == ['Vlak 3', 'Vlak 2', 'Vlak 1']


def test_backup_moves_trains_to_another_device(start, tmp_path):
    page = start(trains=2)
    page.locator('.badge').nth(1).click()
    page.fill('#ename', 'Expres <b>')
    page.click('#choose')
    page.locator('#sets .setrow').nth(0).click()
    page.click('#picked')
    page.click('#done')
    page.click('#gear')
    page.locator('.orow .down').nth(0).click()
    with page.expect_download() as download:
        page.click('#export')
    file = tmp_path / 'backup.txt'
    download.value.save_as(file)

    other = start()
    other.click('#gear')
    other.set_input_files('#backup', file)
    other.wait_for_function("document.querySelectorAll('.card').length === 2")
    assert names(other) == ['Expres <b>', 'Vlak 1'] and other.locator('.num').nth(0).text_content() == 'set 60337 · '

    bad = {'app': 'LeTrainGo', 'trains': [{'mac': '<img>'}, {'mac': '01:02:03:04:05:09', 'color': 99, 'set': 'x', 'photo': 'javascript:1', 'name': 5}], 'prefs': {'max': 5000}}
    file.write_text(json.dumps(bad))
    other.set_input_files('#backup', file)
    other.wait_for_function("document.querySelectorAll('.card').length === 3")
    assert other.evaluate('[prefs.max, trains[0].photo, trains[0].set, trains[0].name]') == [100, None, None, 'Vlak 3']
    file.write_text('nonsense')
    other.set_input_files('#backup', file)
    other.wait_for_timeout(200)
    assert 'není záloha' in other.dialogs[-1]


# --- guide ---

def test_guide_opens_only_on_the_first_start_and_connects_a_train(start):
    page = start(guide=True)
    for _ in range(3):
        page.keyboard.press('Escape')
    assert page.locator('#guide').is_visible()
    assert not page.locator('#gclose').is_visible() and not page.locator('#gprev').is_visible()  # it has to be read to the end
    page.click('[data-lang=en]')
    assert page.inner_text('#gbody h2') == 'Welcome!'
    page.click('[data-lang=cs]')
    page.click('#gnext')
    page.wait_for_selector('#gbody .ok')
    page.click('#gnext')
    page.click('[data-act=add]')
    page.locator('#sets .setrow', has_text='60509').click()
    page.click('#done')
    page.wait_for_selector('#gtrains p')
    assert page.inner_text('#gtrains') == '✓ Přístavní'
    page.click('[data-act=edit]')
    page.fill('#ename', 'Expres')
    page.click('#done')
    assert page.inner_text('#gtrains') == '✓ Expres'
    page.click('#gnext')
    page.click('#gnext')
    page.locator('.copy button').nth(0).click()
    page.wait_for_timeout(100)
    assert page.evaluate('navigator.clipboard.readText()') == 'chrome://flags/#enable-web-bluetooth-new-permissions-backend'
    page.click('#gnext')
    page.click('#gnext')
    page.click('#gnext')
    assert not page.locator('#guide').is_visible()
    page.reload()
    assert not page.locator('#guide').is_visible() and names(page) == ['Expres']


def test_guide_can_be_closed_on_every_page(start):
    page = start()
    for at in range(page.evaluate('PAGES.length')):
        page.evaluate('(at) => openGuide(at)', at)
        assert page.evaluate("(() => { const h = document.querySelector('#gbody h2').getBoundingClientRect(), x = document.querySelector('#gclose').getBoundingClientRect(); return h.right <= x.left || h.top >= x.bottom })()"), at
        page.click('#gclose')
        assert not page.locator('#guide').is_visible()


def test_settings_open_only_the_page_about_automatic_connection(start):
    page = start()
    page.click('#gear')
    page.click('#openauto')
    assert page.inner_text('#gbody h2') == 'Ať se připojují samy' and page.inner_text('#gnext') == 'Zavřít'
    assert not any(page.locator(x).is_visible() for x in ('#gprev', '#gdots'))
    page.click('#gnext')
    assert not page.locator('#guide').is_visible()
    page.click('#gear')
    page.click('#openauto')
    page.click('#gclose')
    assert not page.locator('#guide').is_visible()
    page.click('#gear')
    page.click('#openguide')  # the whole guide again
    assert page.inner_text('#gnext') == 'Další' and page.locator('#gdots').is_visible()
    page.keyboard.press('Escape')
    assert not page.locator('#guide').is_visible()


def test_guide_explains_a_browser_without_bluetooth(start):
    page = start()
    page.evaluate("Object.defineProperty(navigator, 'bluetooth', { value: undefined, configurable: true })")
    page.click('#gear')
    page.click('#openguide')
    page.click('#gnext')
    assert 'Bluetooth neumí' in page.inner_text('#gbody .no')


# --- connecting ---

def test_trains_reconnect_by_themselves_when_chrome_remembers_them(start):
    page = start(remember=True, trains=2)
    page.reload()
    page.wait_for_function("document.querySelectorAll('.card:not(.offline)').length === 2", timeout=6000)
    page.click('#off')
    page.wait_for_function("document.querySelectorAll('.offline').length === 2", timeout=6000)
    page.wait_for_timeout(3300)
    assert page.locator('.state').nth(0).inner_text() == 'zapněte vlak'
    page.evaluate('fake.on[1] = true')
    page.wait_for_function("document.querySelectorAll('.card:not(.offline)').length === 1", timeout=6000)


def test_saved_trains_stay_and_connect_by_hand_without_the_flags(start):
    page = start(trains=2)
    page.reload()
    assert page.locator('.offline').count() == 2
    page.evaluate('fake.pick = 2')
    page.locator('.again').nth(0).click()
    page.wait_for_function("document.querySelectorAll('.card')[1].className === 'card'")
    assert page.locator('.card').count() == 2


def test_four_trains_fill_a_phone_and_more_are_added_in_settings(start):
    page = start(trains=4)
    assert not page.locator('#add').is_visible()
    assert page.evaluate('document.documentElement.scrollHeight') == 692
    for count in (5, 6):
        page.click('#gear')
        page.click('#addmore')
        page.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length === {count}")
        page.locator('#sets .setrow').last.click()
        page.click('#done')
    page.click('#gear')
    assert not page.locator('#addmore').is_visible()
    page.locator('[data-pref=more]').check()
    for count in (7, 8):
        if not page.locator('#settings').is_visible():
            page.click('#gear')
        page.click('#addmore')
        page.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length === {count}")
        page.locator('#sets .setrow').last.click()
        page.click('#done')
    page.click('#gear')
    assert not page.locator('#addmore').is_visible()
    assert page.evaluate('new Set(trains.map(t => t.color)).size') == 8
    page.locator('[data-pref=more]').uncheck()  # trains already saved stay
    assert page.locator('.card').count() == 8


def test_a_phone_that_cannot_hold_more_trains_says_so(start):
    page = start(trains=6)
    page.evaluate("prefs.more = true; fake.on[7] = false; fake.pick = 7; connectTrain(null)")
    page.wait_for_function("document.querySelector('#msg').textContent.includes('hodinky')")


def test_small_card_drives_and_opens_a_large_one(start):
    page = start(trains=5)
    first = page.locator('.card').first
    assert first.locator('.lamp').is_visible() and not first.locator('input').is_visible()
    place = page.locator('.card').nth(1).bounding_box()
    first.locator('.fwd').click()
    page.wait_for_function("fake.log.some(x => x.n === 1 && x.power === 10)")
    first.locator('.badge').click()
    assert first.locator('input').is_visible() and first.locator('.lamp').is_visible() and not page.locator('#edit').is_visible()
    assert page.locator('.card').nth(1).bounding_box() == place  # the others do not move
    first.locator('input').fill('50')
    page.wait_for_function("fake.log.some(x => x.n === 1 && x.power === 50)")
    page.click('#stop')  # stays within reach
    page.wait_for_function("trains.every(t => t.speed === 0)")
    first.locator('.pic').click()  # the picture of the large card opens the editing
    page.click('#done')
    first.locator('.all').click()
    assert not first.locator('input').is_visible() and page.locator('.card').first.locator('.name').inner_text() == names(page)[0]
    first.locator('.name').click()
    page.mouse.click(190, 20)  # beside the card
    assert not first.locator('input').is_visible() and page.locator('.hole').count() == 0
    first.locator('.name').click()
    page.keyboard.press('Escape')
    assert not first.locator('input').is_visible()
    first.locator('.name').click()
    first.locator('.name').click()
    page.click('#remove')
    page.wait_for_function("document.querySelectorAll('.card').length === 4")
    assert page.locator('#shade').is_hidden() and page.locator('input[type=range]').first.is_visible()


RIDE = '''() => { const t = trains[0], q = s => t.el.querySelector(s), big = !!t.scene.width, wind = q(big ? '.pic .wind' : '.card > .wind');
  return { big, air: Number(wind.children[2].style.opacity), back: wind.classList.contains('back'), rails: q(big ? '.pic .rails' : '.badge .rails').style.transform,
           platform: getComputedStyle(q('.platform')).visibility === 'visible' && getComputedStyle(q('.platform')).display !== 'none', far: new DOMMatrix(getComputedStyle(q('.platform')).transform).e, frame }; }'''


@pytest.mark.parametrize('size', [(384, 692), (1280, 800)])
def test_air_flows_around_a_moving_train(start, size):
    page = start(size=size, trains=1)
    page.wait_for_function('frame === 0')  # nothing is redrawn while everything stands
    assert page.evaluate(RIDE)['air'] == 0
    page.locator('input[type=range]').fill('30')
    page.wait_for_timeout(900)
    slow = page.evaluate(RIDE)
    page.locator('input[type=range]').fill('100')
    page.wait_for_timeout(1500)
    fast = page.evaluate(RIDE)
    assert slow['big'] == (size[0] == 1280) and 0 < slow['air'] < fast['air'] and not fast['back'] and slow['rails'] != fast['rails']
    page.locator('input[type=range]').fill('-50')
    page.wait_for_timeout(2700)
    assert page.evaluate(RIDE)['back']
    page.click('.halt')
    page.wait_for_function('frame === 0 && trains[0].scene.now === 0')
    assert page.evaluate(RIDE)['air'] == 0

    page.click('#gear')
    page.locator('[data-pref=motion]').uncheck()
    page.locator('#settings .closer').click()
    page.locator('input[type=range]').fill('80')
    page.wait_for_timeout(700)
    off = page.evaluate(RIDE)
    assert off['air'] == 0 and off['rails'] == ''
    page.reload()
    assert page.evaluate('prefs.motion') is False


def test_every_train_stands_in_the_middle_of_its_picture(start):
    page = start(size=(1280, 800), trains=1)
    off = page.evaluate("""() => SETS.map((set) => {
      trains[0].set = set.id; render(trains[0]);
      const pic = document.querySelector('.pic').getBoundingClientRect();
      const parts = [...document.querySelectorAll('.view svg *')].map(e => e.getBoundingClientRect()).filter(b => b.width);
      return [set.id, (Math.min(...parts.map(b => b.left)) + Math.max(...parts.map(b => b.right)) - pic.left - pic.right) / 2]; })""")
    assert [x for x in off if abs(x[1]) > 3] == []


def test_station_fits_in_every_language(start):
    page = start(size=(1280, 800), trains=6)
    page.evaluate("() => { prefs.wait = 60; for (const t of trains) go(t, 30); }")
    page.wait_for_timeout(300)
    page.evaluate("() => document.querySelectorAll('.wait').forEach(b => b.click())")
    page.wait_for_function('trains.every(t => t.station && t.station.arrived !== null)')
    for size in ((1280, 800), (800, 1208), (384, 692)):
        page.set_viewport_size({'width': size[0], 'height': size[1]})
        for lang in page.evaluate('Object.keys(LANGUAGES)'):
            page.evaluate('(l) => { prefs.lang = l; applyPrefs(); }', lang)
            assert fits(page) == [] and page.evaluate("[...document.querySelectorAll('.state')].every(e => e.scrollWidth <= e.clientWidth)"), (size, lang)


def test_platform_arrives_with_the_train_and_counts_down(start):
    page = start(size=(1280, 800), trains=1)
    page.locator('input[type=range]').fill('60')
    page.wait_for_timeout(1300)
    assert not page.evaluate(RIDE)['platform']
    page.click('.wait')
    page.wait_for_timeout(300)
    coming = page.evaluate(RIDE)
    assert coming['platform'] and coming['far'] > 0
    page.wait_for_function('trains[0].station && trains[0].station.arrived !== null')
    page.wait_for_timeout(300)
    assert abs(page.evaluate(RIDE)['far']) < 1
    assert int(page.inner_text('.wait')) >= 9 and page.inner_text('.state') == 'v zastávce'
    assert not re.search(r'\d', page.inner_text('.title .state') + page.inner_text('.pic'))  # the countdown is only on the button
    page.click('.wait')  # leaves right away
    page.wait_for_timeout(400)
    leaving = page.evaluate(RIDE)
    assert leaving['far'] < 0 and page.inner_text('.wait') == ''
    page.wait_for_timeout(3000)
    assert not page.evaluate(RIDE)['platform']


def test_opening_screen_is_one_color(start):
    """Android puts the icon in the middle of background_color, so the edge of the icon must not be seen."""
    edge, color = start().evaluate("""async () => {
      const image = await createImageBitmap(await (await fetch('icon.png')).blob()), n = image.width - 1;
      const pen = new OffscreenCanvas(n + 1, n + 1).getContext('2d');
      pen.drawImage(image, 0, 0);
      const at = (x, y) => '#' + [...pen.getImageData(x, y, 1, 1).data].slice(0, 3).map(v => v.toString(16).padStart(2, '0')).join('');
      return [[at(0, 0), at(n, 0), at(0, n), at(n, n), at(n >> 1, 0), at(0, n >> 1)], (await (await fetch('manifest.json')).json()).background_color]; }""")
    assert set(edge) == {color}


def test_round_mask_does_not_cut_the_logo(start):
    """Android 12 and newer shows only a circle of the maskable icon, 80 % of its width."""
    page = start()
    icon = next(i for i in page.evaluate("fetch('manifest.json').then(r => r.json())")['icons'] if i['purpose'] == 'maskable')
    outside = page.evaluate("""async (src) => {
      const image = await createImageBitmap(await (await fetch(src)).blob()), n = image.width;
      const pen = new OffscreenCanvas(n, n).getContext('2d');
      pen.drawImage(image, 0, 0);
      const data = pen.getImageData(0, 0, n, n).data, colors = new Set();
      for (let i = 0; i < n * n; i++) if (Math.hypot(i % n - n / 2, Math.floor(i / n) - n / 2) > n * 0.4) colors.add([...data.slice(i * 4, i * 4 + 3)].map(v => v.toString(16).padStart(2, '0')).join(''));
      return [...colors]; }""", icon['src'])
    assert ['#' + c for c in outside] == [page.evaluate("fetch('manifest.json').then(r => r.json())")['background_color']]


def test_animation_is_off_for_those_who_do_not_want_motion(start):
    page = start(trains=1)
    page.evaluate("localStorage.removeItem('vlaky-settings')")
    page.emulate_media(reduced_motion='reduce')
    page.reload()
    assert page.evaluate('prefs.motion') is False


def test_nothing_can_be_selected_by_a_child(start):
    page = start(trains=1)
    selected = 'getSelection().toString().trim()'
    page.locator('h1').dblclick()
    page.click('.name')
    assert page.evaluate(selected) == ''
    page.keyboard.press('Control+a')
    page.fill('#ename', 'Rychlík')  # writing a name still works
    page.locator('#ename').dblclick()
    assert page.evaluate("document.activeElement.selectionEnd - document.activeElement.selectionStart") == 7
    menu = "s => !document.querySelector(s).dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))"
    assert page.evaluate(menu, '.pic') and page.evaluate(menu, 'input[type=range]') and not page.evaluate(menu, '#ename')


# --- updates and offline ---

def publish(site, version):
    file = site.folder / 'index.html'
    file.write_text(re.sub(r"const VERSION = '[\d.]+'", f"const VERSION = '{version}'", file.read_text(encoding='utf-8')), encoding='utf-8')


RETURN = "document.dispatchEvent(new Event('visibilitychange'))"


def test_running_app_updates_itself_when_nobody_plays(start, site):
    page = start(trains=1)
    page.reload()
    publish(site, '9.0.0')
    page.evaluate('lastCheck = 0')
    page.evaluate(RETURN)
    page.wait_for_function("typeof VERSION !== 'undefined' && VERSION === '9.0.0'", timeout=8000)
    assert 'Aktualizováno na verzi 9.0.0' in page.inner_text('#msg') and names(page) == ['Vlak 1']


def test_running_app_only_offers_the_update_during_play(start, site):
    page = start(trains=1)
    publish(site, '9.0.0')
    page.evaluate('lastCheck = 0')
    page.evaluate(RETURN)
    page.wait_for_selector('#update')
    page.wait_for_timeout(800)
    assert page.evaluate('VERSION') != '9.0.0' and '9.0.0' in page.inner_text('#newversion') and fits(page) == []
    page.locator('input[type=range]').fill('50')
    page.click('#updatenow')
    page.wait_for_function("typeof VERSION !== 'undefined' && VERSION === '9.0.0'", timeout=8000)


def test_settings_install_the_update(start, site):
    page = start(trains=1)
    page.click('#gear')
    page.click('#check')
    page.wait_for_function("document.querySelector('#checked').textContent === 'Máte nejnovější verzi.'")
    assert page.inner_text('#check') == 'Zkontrolovat aktualizace'
    publish(site, '9.0.0')
    page.click('#check')
    page.wait_for_function("document.querySelector('#check').textContent === 'Aktualizovat'")
    assert '9.0.0' in page.inner_text('#checked') and page.evaluate('VERSION') != '9.0.0'  # nothing is installed without another tap
    page.click('#settings button.primary')
    page.click('#gear')
    assert page.inner_text('#check') == 'Aktualizovat' and '9.0.0' in page.inner_text('#checked')  # still offered after reopening
    page.click('#check')
    page.wait_for_function("typeof VERSION !== 'undefined' && VERSION === '9.0.0'", timeout=8000)
    assert names(page) == ['Vlak 1']


def test_settings_offer_an_update_found_in_the_background(start, site):
    page = start(trains=1)
    page.click('#gear')
    publish(site, '9.0.0')
    page.evaluate('lastCheck = 0')
    page.evaluate(RETURN)
    page.wait_for_function("document.querySelector('#check').textContent === 'Aktualizovat'")
    page.locator('[data-pref=lang]').select_option(label='English')
    assert page.inner_text('#check') == 'Update'
    assert page.evaluate("(() => { const d = document.querySelector('#settings'); return d.scrollWidth <= d.clientWidth })()")


def test_stale_server_copy_does_not_cause_a_reload_loop(start, site):
    page = start()
    loads = []
    page.on('load', lambda: loads.append(1))
    page.route('**/index.html?check=*', lambda route: route.fulfill(body="const VERSION = '9.0.0'"))
    page.evaluate('lastCheck = 0')
    page.evaluate(RETURN)
    page.wait_for_timeout(3000)
    assert len(loads) == 1  # tried once, then only offers it
    assert page.locator('#update').is_visible()


def test_works_offline(start):
    page = start(trains=1)
    page.context.set_offline(True)
    page.reload()
    assert names(page) == ['Vlak 1']
    page.click('#gear')
    page.click('#check')
    page.wait_for_function("document.querySelector('#checked').textContent.includes('Nepodařilo')")


# --- layout ---

def test_six_trains_fit_on_tablets(start):
    for size in ((1280, 728), (1280, 800), (1024, 768), (800, 1208)):
        page = start(size=size, trains=6)
        page.evaluate("trains.forEach(t => { t.battery = 100; setSpeed(t, -100); })")
        assert fits(page) == [], size
        assert page.evaluate("[...document.querySelectorAll('.state')].every(e => e.scrollWidth <= e.clientWidth)"), size


@pytest.mark.parametrize('size', [(360, 640), (384, 692), (412, 860), (740, 360), (962, 601), (700, 1000), (1280, 728), (1280, 800), (1024, 768), (800, 1208), (1600, 900), (1000, 1400)])
def test_eight_trains_fit_without_scrolling(start, size):
    page = start(size=size, trains=6)
    page.evaluate("prefs.more = true")
    for n in (7, 8):
        page.evaluate('connectTrain(null)')
        page.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length === {n}")
        page.locator('#sets .setrow').last.click()
        page.click('#done')
    page.evaluate("trains.forEach(t => { t.battery = 100; setSpeed(t, -90); })")
    for banner in ('', "$('update').hidden = false; $('newversion').textContent = T('updateReady', { v: '9.9.9' })"):
        page.evaluate(banner)
        assert fits(page) == []
        assert page.evaluate("document.documentElement.scrollHeight <= innerHeight")
        boxes = page.evaluate("[...document.querySelectorAll('.card,footer')].map(e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.right, b.bottom]; })")
        assert all(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1] for i, a in enumerate(boxes) for b in boxes[i + 1:])
        small = page.evaluate("[...document.querySelectorAll('.card button')].filter(e => e.offsetHeight && !e.matches('.name,.badge,.pic')).map(e => Math.min(e.offsetWidth, e.offsetHeight)).sort((a, b) => a - b)[0]")
        assert small >= 34, small
        assert page.evaluate("[...document.querySelectorAll('.state')].every(e => e.scrollWidth <= e.clientWidth)")
    if size == (384, 692):
        page.click('#updatenow', trial=True)


def test_everything_fits_on_common_screens(start):
    for size in ((360, 640), (384, 692), (412, 780), (1280, 728), (1280, 800), (1024, 768), (800, 1208), (962, 601)):
        page = start(size=size, trains=4)
        for i, speed in enumerate(('-100', '100', '10', '-50')):
            page.locator('input[type=range]').nth(i).fill(speed)
        assert fits(page) == [], size
        page.click('#gear')
        assert page.evaluate("(() => { const d = document.querySelector('#settings'); return d.scrollWidth <= d.clientWidth })()"), size


@pytest.mark.parametrize('kind', [1, 2, 38, 46, 47, 48, 49, 65, 75, 76])
def test_every_motor(start, kind):
    page = start()
    page.evaluate('fake.motor = ' + str(kind))
    page.evaluate('connectTrain(null)')
    page.wait_for_function("document.querySelectorAll('.card:not(.offline)').length === 1")
    page.evaluate('setSpeed(trains[0], 40)')
    page.wait_for_function('fake.log.some((x) => x.power === 40)')


def test_every_train_has_a_name_and_a_drawing(start):
    page = start(trains=1)
    for lang in page.evaluate('Object.keys(LANGUAGES)'):
        assert page.evaluate("(l) => SETS.every((x) => (TEXT[l]['set_' + x.id] ?? TEXT.en['set_' + x.id]) && x.art.includes('{c}'))", lang)
    long = page.evaluate("Object.values(TEXT).flatMap((t) => SETS.map((x) => t['set_' + x.id] ?? '')).filter((name) => name.length > 10)")
    assert long == []  # it is also the name on the card, longer ones do not fit there
    assert {'60470', '60508', '60337', '60336', '60197', '60198', '60509', '71044', '10277', '60511'} == set(page.evaluate('SETS.map((x) => x.num)'))
