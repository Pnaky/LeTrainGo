"""DUPLO trains 10874 and 10875. Their hub is only simulated by what other projects found out, see docs/protocol.md."""
import json

import pytest

from test_app import fits, powers

LOWEST = 33  # the power for 10 %, a real train does not move below about 25
WATER_BRICK, GREEN_BRICK, YELLOW_BRICK, RED_BRICK, WHITE_BRICK = 3, 5, 7, 9, 10
HORN, STEAM, DEPART, WATER, BRAKES = 9, 10, 5, 7, 3


def connect(page, duplo=(), silent=(), count=1, choose=True):
    """Connects trains 1 to count, the given ones are DUPLO."""
    page.evaluate("([d, s]) => { fake.duplo = Object.fromEntries(d.map(n => [n, 0])); fake.silent = s; }", [list(duplo), list(silent)])
    for n in range(1, count + 1):
        page.evaluate('connectTrain(null)')
        page.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length === {n}")
        page.wait_for_selector('#picker[open]')
        if choose:
            page.locator('#sets .setrow').last.click()
            page.click('#done')


def sent(page, n=1):
    return page.evaluate("n => fake.log.filter(x => x.n === n).map(x => x.m)", n)


def sounds(page, n=1):
    return [m[5] for m in sent(page, n) if m[:5] == [0x81, 1, 0x11, 0x51, 1]]


def test_duplo_drives_plays_and_never_gets_the_brake(start):
    page = start()
    page.evaluate("prefs.brake = true; prefs.ramp = 0")
    connect(page, duplo=[1])
    assert page.locator('input[type=range]').is_hidden()
    page.click('.fwd')
    page.wait_for_function(f"fake.log.some(x => x.power === {LOWEST})")
    page.click('.halt')
    page.wait_for_function("fake.log.filter(x => x.power === 0).length >= 4")  # after connecting, the stop and its two repeats
    page.wait_for_timeout(600)
    after = powers(page, 1)[len(powers(page, 1)) - powers(page, 1)[::-1].index(LOWEST):]
    assert after == [0, 0, 0]  # 127 is the brake of the City hub, nobody knows what DUPLO does with it
    for button in page.locator('.snd button').all():
        button.click()
    page.wait_for_function("fake.log.filter(x => x.m[0] === 0x81 && x.m[1] === 1).length === 4")
    assert sounds(page) == [HORN, STEAM, DEPART, WATER]
    all_sent = sent(page)
    assert all_sent[all_sent.index([0x81, 1, 0x11, 0x51, 1, HORN]) - 1] == [0x41, 1, 1, 1, 0, 0, 0, 1]
    assert not [m for m in all_sent if m[0] in (0x41, 0x81) and m[1] in (0x32, 0x3b)]  # ports of the City hub


def test_duplo_that_does_not_tell_its_address_is_known_again(start):
    page = start()
    connect(page, duplo=[1, 2], silent=[1, 2], count=2)
    assert [m[:3] for m in page.evaluate("trains.map(t => t.mac)")] == ['id:', 'id:']
    page.reload()
    page.evaluate("fake.duplo = { 1: 0, 2: 0 }; fake.silent = [1, 2]; fake.pick = 2")
    page.evaluate("fake.devices = {}; void 0")
    page.locator('.again').nth(1).click()
    page.wait_for_selector('.card:not(.offline)')
    assert page.evaluate("trains.map(t => t.connected)") == [False, True]
    page.evaluate("trains[0].deviceId = 'changed by Chrome'; fake.pick = 1")  # then the tapped card decides
    page.locator('.again').nth(0).click()
    page.wait_for_function("trains.every(t => t.connected)")
    assert page.evaluate("trains.length") == 2


def test_city_hub_without_an_address_is_still_refused(start):
    page = start()
    page.evaluate("fake.silent = [1]; void connectTrain(null)")
    page.wait_for_function("document.querySelector('#msg').textContent.includes(T('noAnswer'))", timeout=8000)
    assert page.evaluate("trains.length") == 0


def test_station_has_its_sounds(start):
    page = start()
    page.evaluate("prefs.ramp = 0; prefs.wait = 5")
    connect(page, duplo=[1])
    page.click('.fwd')
    page.click('.wait')
    page.wait_for_function("trains[0].station && trains[0].station.arrived")
    assert sounds(page) == [BRAKES]
    page.evaluate("trains[0].station.arrived -= 5000")
    page.wait_for_function("trains[0].speed === 10 && trains[0].sent === 10")
    assert sounds(page) == [BRAKES, DEPART]
    page.click('.wait')
    page.click('.halt')  # a stop is no departure
    page.wait_for_function("trains[0].sent === 0")
    page.wait_for_timeout(100)
    assert sounds(page) == [BRAKES, DEPART, BRAKES]


def test_front_light_has_the_color_of_the_card_and_can_be_off(start):
    page = start()
    connect(page, duplo=[1])
    light = lambda: [m[5] for m in sent(page) if m[:5] == [0x81, 0x11, 0x11, 0x51, 0]][-1]
    color = page.evaluate("COLORS[trains[0].color].led")
    assert light() == color
    page.click('.lamp')
    page.wait_for_timeout(100)
    assert light() == 0
    page.click('.lamp')
    page.wait_for_timeout(100)
    assert light() == color
    assert [0x41, 0x11, 0, 1, 0, 0, 0, 0] in sent(page)


def test_choice_and_settings_of_duplo(start):
    page = start()
    connect(page, duplo=[1], choose=False)
    assert page.locator('#sets .setrow small').all_inner_texts()[:2] == ['10874', '10875'] and page.locator('#sets .setrow').count() == 4
    page.locator('#sets .setrow', has_text='10874').click()
    assert page.locator('#ename').input_value() == 'Parní'
    for row in ('#hubname', '#reversed', '#guard', '#share'):
        assert page.locator(row).is_hidden(), row
    page.click('#done')
    page.wait_for_timeout(300)
    assert not [m for m in sent(page) if m[:3] == [1, 1, 1]]  # its name is not touched
    page.evaluate("fake.pick = 2; void connectTrain(null)")
    page.wait_for_selector('#picker[open]')
    assert '10874' not in page.locator('#sets').inner_text() and '60337' in page.locator('#sets').inner_text()


def test_kind_is_shown_only_when_mixed(start):
    page = start()
    connect(page, duplo=[1, 2], count=2)
    assert page.locator('.kind').first.is_hidden()
    page.evaluate("fake.pick = 3; void connectTrain(null)")
    page.wait_for_selector('#picker[open]')
    page.locator('#sets .setrow', has_text='60337').click()
    page.click('#done')
    assert page.evaluate("[...document.querySelectorAll('.kind')].map(e => e.getAttribute('aria-label'))") == ['DUPLO', 'DUPLO', 'City']
    assert page.locator('.kind').first.is_visible()


def test_motor_of_the_new_duplo_is_on_another_port(start):
    """10427 and 10428 from 2025. Port 0x32 is the light of a City hub, a color sent there would move the train."""
    page = start()
    page.evaluate("fake.duplo = { 1: 0x32 }; prefs.ramp = 0")
    page.evaluate('void connectTrain(null)')
    page.wait_for_selector('#picker[open]')
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    page.click('.fwd')
    page.wait_for_function(f"fake.log.some(x => x.power === {LOWEST})")
    assert set(powers(page, 1)) == {0, LOWEST}


def test_child_mode_has_no_sounds(start):
    page = start()
    connect(page, duplo=[1])
    page.evaluate("setKid(true)")
    assert page.locator('.snd').is_hidden() and page.locator('.fwd').is_visible()
    assert fits(page) == []


def test_backup_keeps_duplo(start, tmp_path):
    page = start()
    connect(page, duplo=[1], silent=[1])
    mac = page.evaluate("trains[0].mac")
    file = tmp_path / 'b.txt'
    file.write_text(json.dumps({'app': 'Le Train Go', 'trains': [{'mac': mac, 'duplo': True, 'name': 'Zajíc', 'set': 'duploparni', 'color': 1}, {'mac': 'id:<img>', 'name': 'x'}]}), encoding='utf-8')
    page.set_input_files('#backup', str(file))
    page.wait_for_function("trains[0].name === 'Zajíc'")
    assert page.evaluate("trains.map(t => [t.duplo, t.set])") == [[True, 'duploparni']]


@pytest.mark.parametrize('size', [(360, 640), (384, 692), (740, 360), (962, 601), (1024, 768), (1280, 800), (800, 1208), (700, 1000)])
@pytest.mark.parametrize('lang', ['cs-CZ', 'hu-HU', 'pl-PL'])
def test_mixed_trains_fit(start, size, lang):
    page = start(size=size, lang=lang)
    page.evaluate("prefs.more = true; fake.duplo = { 1: 0, 3: 0, 5: 0, 7: 0 }")
    sets = ['duploparni', 'expres', 'duplonakladni', 'krokodyl', 'duploparni', 'historicky', 'duplonakladni', 'policejni']
    for n in range(1, 9):
        page.evaluate('connectTrain(null)')
        page.wait_for_selector('#picker[open]')
        page.locator('#sets .setrow').last.click()
        page.click('#done')
        page.evaluate("([i, set]) => { setPicture(trains[i], set); trains[i].battery = 100; setSpeed(trains[i], -90); }", [n - 1, sets[n - 1]])
        if n in (4, 6, 8):
            page.wait_for_timeout(50)
            assert fits(page) == [], n
            if n > 4:
                assert page.evaluate("document.documentElement.scrollHeight <= innerHeight"), n
            over = page.evaluate("""() => { const bad = [];
              for (const c of document.querySelectorAll('.card')) { const b = [...c.querySelectorAll('.controls button,.row>button,.card button.badge')].filter(e => e.offsetHeight).map(e => [e.className || e.dataset.s, e.getBoundingClientRect()]);
                for (const [i, [x, p]] of b.entries()) { if (Math.min(p.width, p.height) < 30) bad.push(['small', x, p.width, p.height]);
                  for (const [y, q] of b.slice(i + 1)) if (p.right > q.left + 1 && q.right > p.left + 1 && p.bottom > q.top + 1 && q.bottom > p.top + 1) bad.push([x, y]); } }
              for (const e of document.querySelectorAll('.snd span')) if (e.offsetHeight && e.scrollWidth > e.parentNode.clientWidth) bad.push(e.textContent);
              return bad; }""")
            assert over == [], n


def test_parts_announced_after_the_address(start):
    """The order on a real train 10874: first the address, then what is built in."""
    page = start()
    page.evaluate("fake.late = true")
    connect(page, duplo=[1])
    assert page.evaluate("[trains[0].duplo, trains[0].light, trains[0].hubName, JSON.parse(localStorage.getItem('vlaky'))[0].duplo]") == [True, 100, False, True]
    lights = [m for m in sent(page) if m[0] == 0x81 and m[3:5] == [0x51, 0] and m[1] != 0]
    assert lights and all(m[1] == 0x11 for m in lights) and lights[-1][5] == page.evaluate("COLORS[trains[0].color].led")


def test_battery_of_a_running_duplo_is_not_shown(start):
    page = start()
    page.evaluate("prefs.ramp = 0")
    connect(page, duplo=[1])
    level = lambda n: page.evaluate("n => { fake.emit[1]([6, 0, 1, 6, 6, n]); return trains[0].battery; }", n)
    assert page.evaluate('trains[0].battery') == 77  # the first level after connecting
    page.click('.fwd')
    page.wait_for_function("trains[0].sent === 10")
    assert level(65) == 77
    page.click('.halt')
    page.wait_for_function("trains[0].sent === 0")
    assert level(76) == 77  # it still recovers
    page.wait_for_function('trains[0].battery === 76', timeout=8000)


def test_speed_is_spread_over_the_power_that_moves_the_train(start):
    page = start()
    page.evaluate("prefs.ramp = 0")
    connect(page, duplo=[1])
    for speed in (100, 50, -50, 5, 0):
        page.evaluate("s => go(trains[0], s)", speed)
        page.wait_for_function("s => trains[0].sent === s", arg=speed)
    assert [p for i, p in enumerate(powers(page, 1)) if i == 0 or powers(page, 1)[i - 1] != p] == [0, 100, 48, -48, 30, 0]


def test_train_that_stopped_by_itself_stops_in_the_app(start):
    page = start()
    page.evaluate("prefs.ramp = 0")
    connect(page, duplo=[1])
    speed = lambda: page.evaluate("trains[0].speed")
    page.evaluate("go(trains[0], 60)")
    page.wait_for_function("trains[0].ran")
    page.evaluate("fake.wheels(1, 0)")
    page.wait_for_timeout(300)
    page.evaluate("fake.wheels(1, 90)")  # only for a moment, for example in a curve
    page.wait_for_timeout(1100)
    assert speed() == 60
    page.evaluate("fake.wheels(1, 0)")
    page.wait_for_function("trains[0].speed === 0 && trains[0].sent === 0")
    assert not page.locator('.halt').evaluate("e => e.classList.contains('go')")
    page.evaluate("go(trains[0], -40)")  # and it can go on
    page.wait_for_function("trains[0].sent === -40")
    page.wait_for_timeout(1100)
    assert speed() == -40


def test_station_and_a_silent_meter_are_no_unexpected_stop(start):
    page = start()
    page.evaluate("prefs.ramp = 30")
    connect(page, duplo=[1])
    page.evaluate("trains[0].wheels = null; trains[0].meter = null; go(trains[0], 20)")
    page.wait_for_function("trains[0].sent === 20")
    page.wait_for_timeout(1200)
    assert page.evaluate("trains[0].speed") == 20
    page.evaluate("trains[0].meter = 0x13; fake.wheels(1, 50)")
    page.wait_for_function("trains[0].ran")
    page.click('.wait')
    page.evaluate("fake.wheels(1, 0)")  # stands sooner than the app sends the last zero
    page.wait_for_function("trains[0].station && trains[0].station.arrived")
    page.wait_for_timeout(1000)
    assert page.evaluate("!!trains[0].station")


def running(start, speed=40):
    page = start()
    page.evaluate("prefs.ramp = 0")
    connect(page, duplo=[1])
    page.evaluate("s => go(trains[0], s)", speed)
    page.wait_for_function("s => trains[0].sent === s", arg=speed)
    return page


def over(page, *bricks):
    for color in bricks:
        page.evaluate("c => fake.brick(1, c)", color)


def test_every_step_adds_the_same_speed(start):
    page = start()
    powers_ = page.evaluate("DUPLO_POWER")
    measured = {33: 130, 40: 161, 48: 195, 55: 218, 63: 237, 70: 243, 85: 255, 100: 272}  # power and speed of the wheels of a real train

    def wheels(power):
        low = max(p for p in measured if p <= power)
        high = min(p for p in measured if p >= power)
        return measured[low] + (measured[high] - measured[low]) * (power - low) / max(1, high - low)
    speeds = [wheels(p) for p in powers_[1:]]
    steps = [b - a for a, b in zip(speeds, speeds[1:])]
    assert 10 <= min(steps) and max(steps) <= 20, steps


def test_bricks_play_sounds_and_switch_the_light(start):
    page = running(start)
    assert [0x41, 0x12, 1, 1, 0, 0, 0, 1] in sent(page)
    over(page, YELLOW_BRICK, 0, 6)
    page.wait_for_function("fake.log.some(x => x.m[0] === 0x81 && x.m[1] === 1)")
    assert sounds(page) == [HORN]
    assert page.evaluate("trains[0].speed") == 40
    over(page, WHITE_BRICK)
    page.wait_for_function("fake.log.some(x => x.m.join() === '129,17,17,81,0,0')")
    assert page.evaluate("trains[0].light") == 0


def test_one_brick_seen_twice_counts_once(start):
    page = running(start)
    over(page, YELLOW_BRICK, YELLOW_BRICK)
    page.wait_for_timeout(1700)
    assert sounds(page) == [HORN]
    over(page, YELLOW_BRICK)  # the next lap
    page.wait_for_timeout(200)
    assert sounds(page) == [HORN, HORN]


def test_red_brick_stops_and_the_train_can_leave_it(start):
    page = running(start)
    page.evaluate("fake.emit[1]([5, 0, 0x45, 0x12, 9])")  # it stays above the brick
    page.wait_for_function("trains[0].sent === 0")
    assert page.evaluate("trains[0].speed") == 0 and sounds(page) == [BRAKES]
    over(page, YELLOW_BRICK)  # moved by hand
    page.evaluate("fake.emit[1]([5, 0, 0x45, 0x12, 9]); go(trains[0], 30)")
    page.wait_for_function("trains[0].sent === 30")
    over(page, RED_BRICK)
    page.wait_for_timeout(300)
    assert page.evaluate("trains[0].speed") == 30 and sounds(page) == [BRAKES]


def test_green_brick_turns_the_train_back_once(start):
    page = running(start)
    over(page, GREEN_BRICK)
    page.wait_for_function("trains[0].sent === 0")
    page.wait_for_function("trains[0].sent === -40")
    page.wait_for_timeout(1600)
    over(page, GREEN_BRICK)  # the same brick on the way back
    page.wait_for_timeout(900)
    assert page.evaluate("trains[0].speed") == -40
    page.wait_for_timeout(1200)
    over(page, GREEN_BRICK)  # another one at the other end
    page.wait_for_function("trains[0].sent === 40")
    over(page, 0)


def test_stop_during_the_turn_wins(start):
    page = running(start)
    over(page, GREEN_BRICK)
    page.wait_for_function("trains[0].turn")
    page.click('#stop')
    page.wait_for_timeout(1000)
    assert page.evaluate("[trains[0].speed, trains[0].sent, trains[0].turn]") == [0, 0, None]


def test_remote_drives_duplo_and_the_light_of_the_train_blinks(start):
    page = start()
    page.evaluate("prefs.ramp = 0; fake.late = true")
    connect(page, duplo=[1], count=2)
    page.evaluate("fake.pick = 9; connectTrain(null)")
    page.wait_for_function("pad && pad.connected && pad.led !== null")
    assert page.evaluate("[trains.length, pad.duplo]") == [2, False]
    page.evaluate("pad.drives = trains[0]; fake.press(0, 1)")
    page.wait_for_function(f"fake.log.some(x => x.n === 1 && x.power === {LOWEST})")
    page.evaluate("fake.log.length = 0; fake.press(1, 1); fake.press(1, 1)")
    page.wait_for_function("fake.log.filter(x => x.n === 1 && x.m[0] === 0x81 && x.m[1] === 0x11 && x.m[5] === 0).length === 2")
    assert not [m for m in sent(page) if m[1] == 0x32]
    page.evaluate("fake.press(0, 127)")
    page.wait_for_function("trains[0].sent === 0")


@pytest.mark.parametrize('by_hand', [True, False])
def test_card_made_for_a_remote_control_goes_away(start, by_hand):
    """The versions that did not know the remote control took it for a train."""
    page = start(trains=1)
    page.evaluate("""hand => { fake.late = hand; const t = newTrain({ mac: 'fc:de:c5:01:02:03', duplo: true, name: 'Handset', color: 3, icon: 0, deviceId: 'device-9' });
        trains.push(t); createCard(t); save(); summary();
        fake.pick = 9;
        if (hand) connectTrain(null); else navigator.bluetooth.requestDevice().then(d => { t.device = d; t.used = true; connectTrain(t); }); }""", by_hand)
    page.wait_for_function("pad && pad.connected && pad.led !== null && trains.length === 1")
    assert page.locator('.card').count() == 1
    assert 'Handset' not in page.evaluate("localStorage.getItem('vlaky')")
    page.evaluate("fake.press(0, 1)")
    assert page.evaluate("trains[0].speed") == 10


def test_blue_brick_stops_for_water_and_goes_on(start):
    page = running(start)
    began = page.evaluate("(fake.brick(1, 3), performance.now())")
    page.wait_for_function("trains[0].station && trains[0].station.arrived")
    assert page.evaluate("[trains[0].speed, trains[0].sent]") == [0, 0] and sounds(page) == [WATER]  # at once, not after it stops
    wait = page.evaluate("""() => { const i = fake.log.findIndex(x => x.m[0] === 0x81 && x.m[1] === 1); return fake.log.slice(i).find(x => x.power === 0).time - fake.log[i].time; }""")
    assert 200 < wait < 600  # and it brakes a moment later, so that the sound is over before it stands
    page.wait_for_function("document.querySelector('.state').textContent === T('refuel')")
    assert page.inner_text('.wait') in ('3', '2') and fits(page) == []
    page.wait_for_function("trains[0].sent === 40", timeout=5000)
    assert 2800 < page.evaluate("performance.now()") - began < 4200
    over(page, WATER_BRICK)  # it stood right above it
    page.wait_for_timeout(300)
    assert page.evaluate("trains[0].speed") == 40 and sounds(page) == [WATER]


def test_command_before_the_water_stop_wins(start):
    page = running(start)
    page.evaluate("fake.brick(1, 3); go(trains[0], 60)")
    page.wait_for_timeout(700)
    assert page.evaluate("[trains[0].speed, trains[0].sent, trains[0].station]") == [60, 60, None]


def test_stop_while_taking_water_wins(start):
    page = running(start)
    over(page, WATER_BRICK)
    page.wait_for_function("trains[0].station && trains[0].station.arrived")
    page.click('.halt')
    page.wait_for_timeout(3600)
    assert page.evaluate("[trains[0].speed, trains[0].station]") == [0, None]


@pytest.mark.parametrize('lang', ['en', 'cs', 'de', 'es', 'fr', 'hu', 'pl', 'pt'])
@pytest.mark.parametrize('size', [(320, 568), (390, 780), (692, 384), (1280, 800)])
def test_remote_control_is_in_the_header(start, size, lang):
    page = start(size=size)
    page.evaluate("l => { prefs.lang = l; applyPrefs(); }", lang)
    button = page.locator('#app .padbtn')
    assert not button.is_visible()  # no train, nothing to drive
    connect(page, duplo=[1], count=2)
    assert button.is_visible() and fits(page) == []
    cut = page.evaluate("""() => { const h = document.querySelector('#app header'), r = [...h.querySelectorAll('h1,button')].filter(e => e.offsetWidth).map(e => e.getBoundingClientRect());
        const s = document.getElementById('summary');
        return [r.every((a, i) => a.left >= 0 && a.right <= innerWidth && (!i || r[i - 1].right <= a.left)), s.scrollWidth <= s.clientWidth]; }""")
    assert cut == [True, True]
    page.evaluate("setKid(true)")
    assert not button.is_visible()


# Trains 10427 and 10428 from 2025, their hub is simulated by what other projects found out.
YOUNG_MOTOR, YOUNG_PLAY = 0x32, 0x34


def connect_young(page, unpaired=False):
    page.evaluate("(u) => { fake.young = [1]; fake.unpaired = u ? [1] : []; prefs.ramp = 0; void connectTrain(null); }", unpaired)
    if unpaired:
        page.wait_for_function("fake.asked === 1", timeout=8000)
        assert page.evaluate("trains.length") == 0
        page.evaluate("fake.pair(1)")
    page.wait_for_selector('#picker[open]', timeout=8000)
    page.locator('#sets .setrow').last.click()
    page.click('#done')


def test_new_duplo_drives_and_plays_only_the_horn(start):
    page = start()
    connect_young(page)
    assert page.evaluate("[trains[0].duplo, trains[0].port, trains[0].play]") == [True, YOUNG_MOTOR, YOUNG_PLAY]
    page.click('.fwd')
    page.wait_for_function(f"fake.log.some(x => x.power === {LOWEST})")
    assert page.locator('.snd button:visible').count() == 1
    page.locator('.snd button:visible').click()
    page.wait_for_function("fake.log.some(x => x.m.join() === [0x81, 0x34, 0x11, 0x51, 1, 7, 1, 0, 0].join())")
    page.click('.lamp')
    page.wait_for_function("fake.log.some(x => x.m.join() === [0x81, 0x34, 0x11, 0x51, 1, 4, 1, 0, 0].join())")
    page.click('.halt')
    page.wait_for_function("trains[0].sent === 0")
    page.wait_for_timeout(500)
    assert not [m for m in sent(page) if m[:2] == [0x81, YOUNG_MOTOR] and (m[3:5] != [0x51, 0] or m[5] == 127)]  # no color and no brake for the motor
    assert not [m for m in sent(page) if m[1] in (0, 1) and m[0] in (0x41, 0x81)]


def orders(page):
    """Commands that move a train from 2025: the power for its motor, and the orders for its other part."""
    return [[m[1], m[5] - 256 if m[5] > 127 else m[5]] if m[1] == YOUNG_MOTOR else [m[1], {1: 1, 2: -1, 3: 0}[m[5]] * m[7]]
            for m in sent(page) if m[0] == 0x81 and (m[1] == YOUNG_MOTOR or (m[1] == YOUNG_PLAY and m[5] < 4))]


def test_new_duplo_that_answers_gets_no_second_kind_of_command(start):
    page = start()
    connect_young(page)
    page.evaluate("go(trains[0], 50)")
    page.wait_for_function("fake.engine === 48")
    page.wait_for_timeout(1500)
    page.evaluate("go(trains[0], -50)")
    page.wait_for_function("fake.engine === -48")
    page.wait_for_timeout(1500)
    page.evaluate("halt(trains[0])")
    page.wait_for_function("fake.engine === 0")
    page.wait_for_timeout(1500)
    moving = [x for x in orders(page) if x[1]]
    assert moving == [[YOUNG_MOTOR, 48], [YOUNG_MOTOR, -48]]  # once each, repeating would make it set off again
    assert page.evaluate("[trains[0].path, trains[0].sure, trains[0].doubt]") == [0, 0, None]


@pytest.mark.parametrize('mute', [False, True])
@pytest.mark.parametrize('moves', ['order', 'power'])
def test_new_duplo_is_driven_in_the_way_it_obeys(start, moves, mute):
    page = start()
    page.evaluate("([moves, mute]) => Object.assign(fake, { moves, mute })", [moves, mute])
    connect_young(page)
    page.evaluate("go(trains[0], 50)")
    page.wait_for_function("fake.engine === 48", timeout=4000)
    page.wait_for_timeout(2300 if mute else 0)  # without an answer both ways are tried first
    for speed, power in ((80, 67), (-50, -48), (0, 0), (30, 40)):
        page.evaluate("(x) => x ? go(trains[0], x) : halt(trains[0])", speed)
        page.wait_for_function("(x) => fake.engine === x", arg=power, timeout=4000)
        assert page.evaluate("trains[0].speed") == speed
        page.wait_for_timeout(2300)
        assert page.evaluate("[fake.engine, trains[0].speed]") == [power, speed]


def test_first_stop_of_a_new_duplo_goes_both_ways_at_once(start):
    page = start()
    page.evaluate("fake.moves = 'order'; fake.mute = true")
    connect_young(page)
    page.evaluate("fake.engine = 48; go(trains[0], 50)")  # it moves and the app does not know yet why
    page.wait_for_function("trains[0].sent === 50")
    page.click('#stop')
    page.wait_for_function("fake.engine === 0", timeout=400)


def test_new_duplo_without_an_announced_motor_still_drives(start):
    page = start()
    page.evaluate("""() => { fake.moves = 'order'; fake.young = [1]; prefs.ramp = 0; void connectTrain(null); }""")
    page.wait_for_selector('#picker[open]')
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    page.evaluate("""() => { const t = trains[0]; Object.assign(t, { port: null, play: null, path: 0 }); fake.emit[1]([15, 0, 4, 0x34, 1, 90, 0, 0, 0, 0, 0, 0, 0, 0, 0]); go(t, 50); }""")
    page.wait_for_function("fake.engine === 48", timeout=700)


def test_new_duplo_gets_at_most_five_speeds_a_second_and_a_stop_at_once(start):
    page = start()
    connect_young(page)
    page.evaluate("""async () => { for (let i = 0; i < 60; i++) { go(trains[0], 40 + i % 50); await new Promise((r) => setTimeout(r, 20)); } }""")
    times = page.evaluate("fake.log.filter((x) => x.power).map((x) => x.time)")
    assert 4 <= len(times) <= 9 and all(b - a > 180 for a, b in zip(times, times[1:]))
    page.evaluate("window.at = performance.now(); go(trains[0], 90); setTimeout(() => halt(trains[0]), 30)")
    page.wait_for_function("fake.log.some((x) => x.power === 0 && x.time > at)")
    assert page.evaluate("fake.log.find((x) => x.power === 0 && x.time > at).time - at") < 150


def test_colors_of_a_new_duplo_differ_from_those_of_a_hub(start):
    page = start()
    connect_young(page)
    lamp = "fake.log.map((x) => x.m).filter((m) => m[0] === 0x81 && m[1] === 0x34 && m[5] === 4).at(-1)[7]"
    for name, light in (('#ff6b6b', 12), ('#6ea8ff', 15), ('#97d163', 7), ('#ff9446', 8)):
        page.evaluate("(hex) => { trains[0].color = COLORS.findIndex((c) => c.hex === hex); trains[0].light = 100; void setLed(trains[0]); }", name)
        page.wait_for_function(f"{lamp} === {light}")
    page.evaluate("trains[0].light = 0; void setLed(trains[0])")
    page.wait_for_function(f"{lamp} === 0")
    page.evaluate("void blink(trains[0], 2)")  # it blinks even with the light off
    page.wait_for_function(f"{lamp} === 8")


def test_volume_of_a_new_duplo(start):
    page = start()
    connect_young(page)
    page.wait_for_function("trains[0].volume === 50")
    assert 1 not in page.evaluate("fake.log.filter((x) => x.m[0] === 1 && x.m[1] === 0x12).map((x) => x.m[2])")  # only read, nothing changed by itself
    page.evaluate("openEdit(trains[0])")
    assert page.input_value('#volume') == '50'
    page.select_option('#volume', '25')
    page.wait_for_function("""() => { const all = fake.log.map((x) => x.m.join()), set = all.indexOf([1, 0x12, 1, 25].join());  // and it honks after that
        return fake.volume === 25 && set >= 0 && all.indexOf([0x81, 0x34, 0x11, 0x51, 1, 7, 1, 0, 0].join(), set) > set; }""")
    page.click('#done')
    page.evaluate("fake.volume = 50; trains[0].device.gatt.disconnect()")  # the train forgot it
    page.wait_for_function("!trains[0].connected")
    page.evaluate("void connectTrain(trains[0])")
    page.wait_for_function("fake.volume === 25")
    assert page.evaluate("JSON.parse(localStorage.getItem('vlaky'))[0].loud") == 25


def test_volume_is_only_for_the_new_duplo(start):
    page = start()
    connect(page, duplo=[1])
    page.evaluate("openEdit(trains[0])")
    assert not page.is_visible('#volumerow')
    assert not [m for m in sent(page) if m[:2] == [1, 0x12]]


def test_card_follows_a_new_duplo_that_obeys_a_tile(start):
    page = start()
    connect_young(page)
    page.evaluate("go(trains[0], 50)")
    page.wait_for_function("trains[0].sent === 50")
    page.wait_for_timeout(1100)  # the echo and the repeats are over
    before = len(sent(page))
    page.evaluate("fake.tile(1, 0)")
    assert page.evaluate("trains[0].speed") == 0
    page.wait_for_timeout(1200)
    page.evaluate("fake.tile(1, 48)")
    assert page.evaluate("trains[0].speed") == 50
    page.evaluate("fake.tile(1, -100)")
    assert page.evaluate("trains[0].speed") == -100
    page.wait_for_timeout(1000)
    assert len(sent(page)) == before  # the app does not fight with the train
    page.click('#stop')
    page.wait_for_function("fake.log.filter(x => x.power !== null).at(-1).power === 0")


def test_new_duplo_waits_for_pairing(start):
    page = start()
    connect_young(page, unpaired=True)
    assert page.evaluate("trains.length === 1 && trains[0].connected && trains[0].port") == YOUNG_MOTOR


def test_new_duplo_that_is_never_paired_says_what_to_do(start):
    page = start()
    page.evaluate("setHelp(true)")
    page.evaluate("() => { fake.young = fake.unpaired = [1]; const real = setTimeout; window.setTimeout = (f, ms, ...rest) => real(f, ms === 3000 ? 60 : ms, ...rest); void connectTrain(null); }")
    page.wait_for_function("$('msg').textContent.includes('10427')", timeout=12000)
    page.wait_for_function("$('msg').textContent.includes(T('pairFirst'))", timeout=12000)
    assert page.evaluate("trains.length") == 0
    assert page.evaluate("[play.counts['connect failed NotPaired address 0'], fake.devices[1].gatt.connected]") == [1, False]


def test_pictures_belong_to_the_generation_of_the_train(start):
    numbers = "[...document.querySelectorAll('#sets small')].map(x => x.textContent).filter(x => /^\\d+$/.test(x))"
    page = start()
    page.evaluate("fake.young = [1]; void connectTrain(null)")
    page.wait_for_selector('#picker[open]')
    assert page.evaluate(numbers) == ['10427', '10428']
    page.locator('#sets .setrow').first.click()
    assert page.evaluate("trains[0].set") == 'duplozeleny'
    page = start()
    connect(page, duplo=[1], choose=False)
    assert page.evaluate(numbers) == ['10874', '10875']
