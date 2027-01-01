"""Switches on the track: a box by Trixbrix that connects like a hub with a motor."""
import json
import re

import pytest

THROWN = "(n) => fake.log.filter((x) => x.n === n && x.m[0] === 0x81 && x.m[1] === 0).map((x) => x.power)"


def make_point(page, hub=1):
    """Connects a new hub and says that it is a switch."""
    page.evaluate('connectTrain(null)')
    page.wait_for_function("document.querySelector('#picker[open]')")
    page.locator('#sets .setrow', has_text='Trixbrix').click()
    page.wait_for_function("document.querySelector('#pointbox[open]')")
    page.click('#pointbox .closer')
    page.wait_for_timeout(50)
    page.evaluate('fake.log.length = 0')


def test_box_becomes_a_switch_and_a_tap_throws_it(start):
    page = start()
    make_point(page)
    assert page.evaluate('[trains.length, points.length]') == [0, 1]
    tile = page.locator('.throw')
    assert 'Výhybka 1' in tile.inner_text() and 'poloha?' in tile.inner_text()
    assert page.evaluate(THROWN, 1) == []  # nothing moves by itself
    for state, power in (('rovně', [100]), ('odbočka', [100, -100]), ('rovně', [100, -100, 100])):
        tile.click()
        page.wait_for_function('(n) => fake.log.filter((x) => x.power !== null).length === n', arg=len(power))
        assert page.evaluate(THROWN, 1) == power and state in tile.inner_text()  # at once, no gradual start


def test_nothing_that_stops_trains_touches_the_switch(start):
    page = start()
    make_point(page)
    page.click('.throw')
    page.wait_for_timeout(50)
    page.evaluate('connectTrain(null)')
    page.wait_for_function("document.querySelector('#picker[open]')")
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    page.evaluate('go(trains[0], 50)')
    page.click('#stop')
    page.evaluate("prefs.brake = true; go(trains[0], 50); stopAll('hidden'); setKid(true)")
    page.click('#stop')
    page.evaluate('setKid(false); setEnd(1); end.at = Date.now() - 1; checkEnd(); setEnd(5); $("sleep").close()')
    page.wait_for_timeout(1500)
    assert page.evaluate(THROWN, 1) == [100]
    assert page.evaluate('points[0].side') == 1


def test_edited_switch_is_remembered(start):
    page = start(remember=True)
    make_point(page)
    page.click('.throw')
    page.click('.tune')
    page.fill('#pname', 'Do depa')
    page.locator('#kinds button').nth(2).click()
    page.locator('#pcolors button').nth(3).click()
    page.locator('#pswap').check()
    assert page.locator('#kinds [aria-pressed=true]').count() == 1
    page.click('#pointbox .closer')
    assert 'odbočka' in page.inner_text('.throw')  # the sides are swapped, it lies as it did
    page.reload()
    page.wait_for_function('points.length === 1 && points[0].live', timeout=8000)
    assert page.evaluate('[points[0].name, points[0].color, points[0].track]') == ['Do depa', 3, {'hand': 'R', 'from': 'right', 'swap': True}]
    assert 'poloha?' in page.inner_text('.throw') and page.evaluate('trains.length') == 0
    page.evaluate('fake.log.length = 0')
    page.click('.throw')
    page.wait_for_function("fake.log.some((x) => x.power !== null)")
    assert page.evaluate(THROWN, 1) == [-100] and 'rovně' in page.inner_text('.throw')


def test_switch_that_dropped_out_comes_back_as_it_lay(start):
    page = start(remember=True)
    make_point(page)
    page.click('.throw')
    page.wait_for_timeout(50)
    page.evaluate('fake.gone(points[0])')
    page.wait_for_function('!points[0].connected')
    assert 'gone' in page.get_attribute('.tile', 'class')
    page.wait_for_function('points[0].live', timeout=8000)
    assert 'rovně' in page.inner_text('.throw') and page.evaluate(THROWN, 1) == [100]  # connecting throws nothing
    assert page.is_hidden('#far')
    page.evaluate('points[0].device.gatt.disconnect(); points[0].missed = Date.now() - 100000')
    page.wait_for_function('points[0].live', timeout=8000)


def test_silent_box_does_not_lie_about_its_position(start):
    page = start(remember=True)
    make_point(page)
    page.click('.throw')
    page.wait_for_timeout(50)
    page.evaluate('fake.hush = [1]')
    page.click('.throw')
    page.wait_for_function("document.querySelector('#msg').textContent.includes('nepřehodila')", timeout=6000)
    assert page.evaluate('points[0].side') == 0
    page.evaluate('fake.hush = []')
    page.wait_for_function('points[0].live && !points[0].hung', timeout=8000)
    assert 'switch 1' in page.evaluate("localStorage.getItem('vlaky-diary')")


def test_train_taken_for_a_switch_returns(start):
    page = start(trains=1)
    page.evaluate("setPicture(trains[0], 'expres'); go(trains[0], 40)")
    page.wait_for_timeout(300)
    page.click('.name')
    page.click('#choose')
    page.locator('#sets .setrow', has_text='Trixbrix').click()
    page.wait_for_timeout(200)
    assert page.evaluate(THROWN, 1)[-1] == 0  # it was running, so it stopped
    page.click('.pointbox .closer' if page.locator('.pointbox').count() else '#pointbox .closer')
    page.click('.throw')
    page.click('.tune')
    page.click('#ptrain')
    page.wait_for_function('trains.length === 1 && !points.length && trains[0].sent === 0')
    assert page.evaluate(THROWN, 1)[-1] == 0 and page.is_hidden('#points')
    page.evaluate('go(trains[0], 20)')
    page.wait_for_function('trains[0].sent === 20')


def test_switch_is_removed_after_a_question(start):
    page = start(remember=True)
    make_point(page)
    page.click('.tune')
    page.click('#premove')
    page.click('#askno')
    assert page.evaluate('points.length') == 1
    page.click('#premove')
    page.click('#askyes')
    page.wait_for_function("!points.length && localStorage.getItem('vlaky-vyhybky') === '[]'")
    assert page.is_hidden('#points')


def test_backup_has_the_switches(start):
    page = start()
    make_point(page)
    page.evaluate("points[0].name = 'Nádraží'; points[0].track = { hand: 'R', from: 'left', swap: true }; navigator.canShare = undefined")
    with page.expect_download() as saved:
        page.evaluate('exportBackup()')
    data = json.loads(open(saved.value.path(), encoding='utf-8').read())
    assert [(x['name'], x['track']) for x in data['points']] == [('Nádraží', {'hand': 'R', 'from': 'left', 'swap': True})]
    other = start()
    data['points'] += [{'mac': 'x'}, None, {'mac': '00:00:00:00:00:99', 'name': '<img src=x>', 'color': 99, 'track': {'hand': '<b>', 'from': 1}}]
    other.evaluate("(text) => importBackup(new File([text], 'x.txt'))", json.dumps(data))
    other.wait_for_function('points.length === 2')
    assert other.evaluate('points.map((t) => [t.name, t.color, t.track])') == [['Nádraží', 0, {'hand': 'R', 'from': 'left', 'swap': True}], ['<img src=x>', 0, {'hand': 'L', 'from': 'left', 'swap': False}]]
    assert other.locator('#points img').count() == 0
    other.click('#askyes')


@pytest.mark.parametrize('size', [(384, 692), (320, 568), (740, 360), (800, 1280), (1280, 800)])
def test_switches_fit_next_to_the_trains(start, size):
    page = start(size=size)
    names = ['Před nádražím', 'Za nádražím', 'Do depa', 'K mostu', 'Vlečka', 'Točna']
    for trains, count in ((2, 3), (6, 3), (6, 6), (8, 6)):
        page.evaluate("""([n, names]) => {
            while (trains.length < n) { const t = newTrain({ mac: '00:' + trains.length, name: 'Vlak ' + (trains.length + 1), color: trains.length, icon: 0 }); trains.push(t); createCard(t); Object.assign(t, { connected: true, port: 0, battery: 50, characteristic: { writeValueWithResponse: async () => {} } }); }
            for (const name of names.slice(points.length)) points.push(Object.assign(newTrain({ mac: 'v' + name, name, color: points.length, track: trackOf(((l) => ({ hand: l[0], from: l[1] }))(LIES[points.length % 4])) }), { connected: true, port: 0, battery: 88, side: points.length % 2 ? 1 : -1 }));
            trains.forEach(render); drawPoints(); }""", [trains, names[:count]])
        for kid in (False, True):
            page.evaluate('(on) => setKid(on)', kid)
            page.wait_for_timeout(50)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            box = page.locator('#points').bounding_box()
            stop = page.locator('footer').bounding_box()
            fixed = kid or trains > 4 or size[0] >= 800
            if fixed:
                page.evaluate('scrollTo(0, 9999)')  # on a small phone with many trains it scrolls
                box = page.locator('#points').bounding_box()
                assert box['y'] + box['height'] <= stop['y'] + 9, (size, trains, count, kid, box, stop)
                assert size != (384, 692) or trains > 6 or page.evaluate('scrollY') == 0
                last = page.evaluate("Math.max(...trains.map((t) => t.el.getBoundingClientRect().bottom))")
                assert last <= box['y'] + 1, (size, trains, count, kid)
                small = page.evaluate("Math.min(...[...document.querySelectorAll('.card .halt')].filter((x) => x.offsetWidth).map((x) => x.offsetHeight))")
                assert small >= 30, (size, trains, count, kid, small)
            low = page.evaluate("[...document.querySelectorAll('.throw')].map((x) => [x.offsetHeight, x.scrollHeight - x.clientHeight, x.scrollWidth - x.clientWidth])")
            assert all(h >= 42 and over <= 0 and wide <= 0 for h, over, wide in low), (size, trains, count, kid, low)
        page.evaluate('setKid(false)')
