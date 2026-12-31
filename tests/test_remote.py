"""The remote control 88010, and trains connected to a phone that joined the game of another one."""
import pytest

from test_together import choose, grown_up, open_family, play, row, speeds, take  # noqa: F401

SPEED, TRAIN = 0, 1  # the two groups of buttons
PLUS, MINUS, RED = 1, -1, 127


def connect_pad(page):
    page.evaluate("fake.pick = 9; connectTrain(null)")
    page.wait_for_function("pad && pad.connected && pad.led !== null")
    page.evaluate("fake.pick = null")


def press(page, port, value, times=1):
    for _ in range(times):
        page.evaluate("([port, value]) => fake.press(port, value)", [port, value])


def light(page):
    """The last color sent to the light of the remote control."""
    return page.evaluate("fake.log.filter((x) => x.n === 9 && x.m[0] === 0x81).pop().m[5]")


def led(page, train=0):
    return page.evaluate("(i) => COLORS[trains[i].color].led", train)


def bring(phone, hub=5, picture=0):
    """The guest connects a train to its own phone."""
    before = phone.evaluate("held.length")
    phone.evaluate("(n) => { fake.pick = n; }", hub)
    phone.click('#bring')
    phone.wait_for_selector('#picker[open]')
    assert phone.evaluate("held.length") == before + 1
    phone.locator('#sets .setrow').nth(picture).click()
    phone.click('#done')


def powers(page, hub):
    return page.evaluate("(n) => fake.log.filter((x) => x.n === n && x.power !== null).map((x) => x.power)", hub)


def test_remote_drives_the_trains_of_this_phone(start):
    page = start(trains=3)
    connect_pad(page)
    assert page.evaluate("trains.length") == 3  # it is not a train
    assert page.locator('.card.onpad').count() == 1
    assert light(page) == led(page, 0)
    press(page, SPEED, PLUS, 2)
    assert speeds(page) == [20, 0, 0]
    press(page, TRAIN, PLUS)
    assert page.evaluate("trains.indexOf(pad.drives)") == 1
    page.wait_for_function("fake.log.filter((x) => x.n === 9 && x.m[0] === 0x81).pop().m[5] === COLORS[trains[1].color].led")
    page.wait_for_function("fake.log.some((x) => x.n === 2 && x.m[0] === 0x81 && x.m[1] === 0x32 && x.m[5] === 0)")  # its hub blinks
    press(page, SPEED, MINUS, 3)
    assert speeds(page) == [20, -30, 0]
    press(page, SPEED, RED)
    assert speeds(page) == [20, 0, 0]
    press(page, TRAIN, MINUS, 2)  # around the end of the list
    assert page.evaluate("trains.indexOf(pad.drives)") == 2
    press(page, SPEED, PLUS)
    press(page, TRAIN, RED)
    assert speeds(page) == [0, 0, 0]


def test_remote_stops_before_it_turns_the_train_around(start):
    page = start(trains=1)
    connect_pad(page)
    page.evaluate("go(trains[0], 5)")
    press(page, SPEED, MINUS)
    assert speeds(page) == [0]
    press(page, SPEED, MINUS)
    assert speeds(page) == [-10]


def test_remote_skips_trains_that_are_off_and_keeps_out_of_the_test_of_motors(start):
    page = start(trains=2)
    connect_pad(page)
    page.evaluate("fake.button(1)")
    page.wait_for_function("!trains[0].connected && pad.drives === trains[1]")
    page.wait_for_function("fake.log.filter((x) => x.n === 9 && x.m[0] === 0x81).pop().m[5] === COLORS[trains[1].color].led")
    page.evaluate("openMotors(trains[1])")
    press(page, SPEED, PLUS)
    assert speeds(page) == [0, 0]
    page.evaluate("document.getElementById('motors').close(); fake.button(2)")
    page.wait_for_function("pad.drives === null")
    press(page, SPEED, PLUS)  # nothing to drive
    press(page, SPEED, RED)
    press(page, TRAIN, PLUS)
    page.wait_for_function("fake.log.filter((x) => x.n === 9 && x.m[0] === 0x81).pop().m[5] === 10")


def test_remote_in_the_child_mode_and_after_the_end_of_play(start):
    page = start(trains=1)
    connect_pad(page)
    page.evaluate("setKid(true)")
    press(page, SPEED, PLUS, 5)
    assert speeds(page) == [60]
    page.evaluate("setEnd(10); end.at = Date.now() - 1; checkEnd()")
    page.wait_for_function("trains[0].sent === 0")
    press(page, SPEED, PLUS)
    assert speeds(page) == [0]


def test_remote_window_connects_and_disconnects(start):
    page = start(trains=1)
    page.click('#app .padbtn')
    assert 'Handset' in page.inner_text('#padstate')
    page.evaluate("fake.pick = 9")
    page.show('#padgo')
    page.click('#padgo')
    page.wait_for_function("pad && pad.connected && pad.led !== null")
    page.wait_for_function("document.getElementById('msg').textContent === T('padReady')")
    page.evaluate("fake.emit[9]([6, 0, 1, 6, 6, 64])")
    page.click('#app .padbtn')
    assert '64' in page.inner_text('#padstate') and page.evaluate("trains[0].name") in page.inner_text('#padstate')
    page.click('#padgo')
    page.click('#askno')
    assert page.evaluate("pad.connected") and page.locator('#padbox').is_visible()
    page.click('#padgo')
    page.click('#askyes')
    page.wait_for_function("!pad && !fake.devices[9].gatt.connected")
    assert page.locator('.card.onpad').count() == 0
    assert page.evaluate("localStorage.getItem('vlaky-pad')") is None


def test_remote_that_lost_the_connection_leaves_the_train_running_and_comes_back(start):
    page = start(trains=1, remember=True)
    connect_pad(page)
    press(page, SPEED, PLUS)
    page.evaluate("fake.devices[9].gatt.disconnect()")
    page.wait_for_function("document.getElementById('msg').textContent === T('padLost')")
    assert speeds(page) == [10]
    page.wait_for_function("pad.connected && pad.led !== null", timeout=8000)
    press(page, SPEED, PLUS)
    assert speeds(page) == [20]
    page.reload()
    page.wait_for_function("pad && pad.connected && pad.led !== null", timeout=8000)


def test_guest_drives_with_its_own_remote(play):
    host, ann, ben = play(trains=3, guests=2)
    choose(ann, 0, 2)
    take(ben, 1)
    connect_pad(ann)
    connect_pad(host)
    press(ann, SPEED, PLUS)
    host.wait_for_function("trains[0].speed === 30")
    press(ann, TRAIN, PLUS)
    ann.wait_for_function("(color) => fake.log.filter((x) => x.n === 9 && x.m[0] === 0x81).pop().m[5] === color", arg=led(host, 2))
    press(ann, SPEED, PLUS, 2)
    host.wait_for_function("trains[2].speed === 45")
    assert host.evaluate("pad.drives") is None  # all three belong to the children
    ben.click('#gfwd')
    host.wait_for_function("trains[1].speed === 30")
    press(ann, TRAIN, RED)  # a child stops only its own trains
    host.wait_for_function("trains[0].speed === 0 && trains[2].speed === 0")
    assert speeds(host)[1] == 30
    press(host, TRAIN, RED)
    host.wait_for_function("trains[1].speed === 0")
    ann.wait_for_function("!document.getElementById('gover').hidden")  # until an adult allows it
    press(ann, SPEED, PLUS)
    ann.wait_for_timeout(300)
    assert speeds(host) == [0, 0, 0] and speeds(ann) == [0, 0]


def test_guest_brings_a_train_and_drives_it(play):
    host, ann = play(trains=2)
    bring(ann)
    host.wait_for_function("trains.length === 3 && trains[2].connected")
    assert host.evaluate("[trains[2].name, trains[2].set, trains[2].color]") == ['Expres', 'expres', 2]
    assert host.locator('.card').count() == 3
    ann.wait_for_function("document.querySelectorAll('.gtrains button[aria-pressed=true]').length === 1")
    ann.click('#gready')
    ann.click('#gfwd')
    ann.wait_for_function("held[0].speed === 30 && held[0].sent === 30")
    host.wait_for_function("trains[2].speed === 30")
    ann.click('#ghalt')
    ann.wait_for_function("held[0].sent === 0")
    host.wait_for_function("trains[2].speed === 0")
    assert host.evaluate("JSON.parse(localStorage.getItem('vlaky')).length") == 2  # only its own trains are saved
    assert ann.evaluate("JSON.parse(localStorage.getItem('vlaky')).map((t) => t.set)") == ['expres']


def test_everybody_drives_a_train_from_another_phone(play):
    host, ann, ben = play(trains=1, guests=2)
    bring(ann)
    host.wait_for_function("trains.length === 2 && trains[1].connected")
    host.locator('.card').nth(1).locator('.fwd').click()  # the phone with the game
    ann.wait_for_function("held[0].sent === 10")
    host.locator('.card').nth(1).locator('.wait').click()  # a station stop
    ann.wait_for_function("held[0].station && held[0].station.arrived !== null")
    host.wait_for_function("trains[1].station && trains[1].station.arrived !== null && trains[1].speed === 0")
    host.locator('.card').nth(1).locator('.halt').click()
    ann.wait_for_function("!held[0].station")
    row(host, 2).locator('.mtrains button').nth(1).click()  # given to another child
    host.click('#family .closer')
    ben.wait_for_selector('#gfwd')
    ben.click('#gfwd')
    ben.click('#gfwd')
    ann.wait_for_function("held[0].sent === 45")
    assert ann.evaluate("trains.length") == 0
    host.click('#stop')
    ann.wait_for_function("held[0].sent === 0")


def test_adult_sets_a_higher_speed_on_a_train_held_by_a_child(play):
    host, ann = play(trains=1)
    bring(ann)
    host.wait_for_function("trains.length === 2 && trains[1].connected")
    host.locator('input[type=range]').nth(1).fill('100')
    ann.wait_for_function("held[0].speed === 100")
    host.wait_for_function("trains[1].speed === 100 && !(trains[1].until > performance.now())")


def test_remote_of_the_main_phone_reaches_a_train_on_another_phone(play):
    host, ann = play(trains=1)
    bring(ann)
    host.wait_for_function("trains.length === 2 && trains[1].connected")
    host.evaluate("giveTrain(null, trains[1])")
    connect_pad(host)
    press(host, TRAIN, PLUS)
    ann.wait_for_function("fake.log.some((x) => x.n === 5 && x.m[0] === 0x81 && x.m[1] === 0x32 && x.m[5] === 0)")
    press(host, SPEED, PLUS, 2)
    ann.wait_for_function("held[0].sent === 20")
    press(host, TRAIN, RED)
    ann.wait_for_function("held[0].sent === 0")


def test_held_train_stops_when_the_game_is_out_of_reach(play):
    host, ann = play(trains=1)
    bring(ann)
    ann.click('#gready')
    ann.click('#gfwd')
    ann.wait_for_function("held[0].sent === 30")
    ann.evaluate("guest.word -= 9500")  # nothing was heard from the phone with the game for ten seconds
    ann.wait_for_function("held[0].sent === 0", timeout=4000)
    host.evaluate("game.link.send({ to: trains[1].from, say: { beat: true } })")
    ann.wait_for_function("performance.now() - guest.word < 9000")
    ann.evaluate("go(held[0], 40)")
    ann.wait_for_function("held[0].sent === 40")
    host.evaluate("endGame()")
    ann.wait_for_function("held[0].sent === 0")
    assert host.evaluate("trains.length") == 1


def test_stop_does_not_wait_for_the_other_phone(play):
    host, ann = play(trains=1)
    bring(ann)
    ann.click('#gready')
    ann.click('#gfwd')
    ann.wait_for_function("held[0].sent === 30")
    ann.evaluate("guest.link.send = () => {}")  # sent, but it never arrives
    ann.click('#ghalt')
    ann.wait_for_function("held[0].sent === 0")
    ann.evaluate("obey({ do: 'go', no: held[0].no, speed: 30, n: 1 })")  # sent before the stop, arrived after it
    assert ann.evaluate("held[0].speed") == 0
    ann.evaluate("obey({ do: 'halt', no: held[0].no, n: 2 }); obey({ do: 'go', no: held[0].no, speed: 45, n: 3 })")
    assert ann.evaluate("held[0].speed") == 45


def test_train_of_a_phone_that_left(play):
    host, ann = play(trains=1)
    bring(ann)
    ann.click('#gready')
    ann.click('#gfwd')
    host.wait_for_function("trains[1].speed === 30")
    assert host.evaluate("setPresent([...game.people.keys()][0], [...game.people.values()][0], false), [trains[1].connected, trains[1].speed]") == [False, 0]
    host.evaluate("game.link.send({ who: true })")  # it was only a moment without signal
    host.wait_for_function("trains[1].connected", timeout=8000)
    person = row(host, 1)
    person.locator('.mout').click()
    assert host.inner_text('#asktext').endswith(host.evaluate("T('outOwn')"))  # its train leaves with it
    host.click('#askyes')
    host.wait_for_function("trains.length === 1")
    ann.wait_for_function("held[0].sent === 0")
    assert host.locator('.card').count() == 1


def test_guest_takes_its_train_back_and_page_loaded_again_holds_none(play):
    host, ann = play(trains=1)
    bring(ann)
    bring(ann, hub=6, picture=1)
    host.wait_for_function("trains.length === 3 && trains[2].connected")
    ann.locator('#held button').first.click()
    assert ann.inner_text('#remove') == 'Odebrat ze hry'
    ann.click('#remove')
    ann.click('#askno')
    assert ann.evaluate('held.length') == 2 and ann.locator('#edit').is_visible()
    ann.click('#remove')
    ann.click('#askyes')
    host.wait_for_function("trains.length === 2 && trains[1].set === 'osobni'")
    assert ann.evaluate("JSON.parse(localStorage.getItem('vlaky')).length") == 2  # still remembered for the next time
    ann.reload()
    host.wait_for_function("trains.length === 1")
    ann.wait_for_selector('#bring')
    ann.evaluate("fake.pick = 5")
    ann.click('#bring')
    host.wait_for_function("trains.length === 2 && trains[1].name === 'Expres'")  # known, so nobody asks which one it is
    assert ann.locator('dialog[open]').count() == 0


def test_game_loaded_again_finds_the_trains_of_the_others(play):
    host, ann = play(trains=1)
    bring(ann)
    host.wait_for_function("trains.length === 2 && trains[1].connected")
    host.reload()
    host.wait_for_function("trains.length === 2 && trains[1].connected", timeout=10000)
    host.locator('.card').nth(1).locator('.fwd').click()
    ann.wait_for_function("held[0].sent === 10")


def test_at_most_eight_trains_and_every_one_has_its_color(play):
    host, ann = play(trains=6)
    bring(ann, hub=5)
    bring(ann, hub=6, picture=1)
    host.wait_for_function("trains.length === 8")
    ann.wait_for_function("!document.getElementById('bring')")
    assert host.evaluate("new Set(trains.map((t) => t.color)).size") == 8
    ann.evaluate("fake.pick = 7; connectTrain(null)")
    ann.wait_for_function("document.getElementById('gsay').textContent === T('fullGame', { n: 8 })")
    host.evaluate("fake.pick = 7; connectTrain(null)")
    host.wait_for_function("document.getElementById('msg').textContent.includes('8')")
    assert host.evaluate("trains.length") == 8


def test_nonsense_from_a_guest_is_refused(play):
    host, ann = play(trains=1)
    ann.evaluate("""guest.link.send({ do: 'bring' });
        guest.link.send({ do: 'bring', no: 'x', name: 'x' });
        guest.link.send({ do: 'bring', no: 3, name: '<img src=x onerror=alert(1)>', set: '<b>', icon: 'length', color: 'length', on: true, speed: 9999, battery: '<i>', light: {}, station: { speed: 'x' } })""")
    host.wait_for_function("trains.length === 2")
    assert host.evaluate("(({ set, icon, color, speed, battery, light }) => [set, icon, color, speed, battery, light])(trains[1])") == [None, 0, 0, 0, None, 0]
    assert host.locator('.card').nth(1).locator('img').count() == 0


def test_phone_without_bluetooth_is_not_offered_trains_and_remotes(play):
    host, ann = play(trains=1)
    assert ann.locator('#bring').is_visible() and ann.locator('#ghead .padbtn').is_visible()
    ann.evaluate("Object.defineProperty(navigator, 'bluetooth', { value: undefined }); guest.view = ''; drawGuest()")
    assert ann.locator('#bring').count() == 0 and not ann.locator('#ghead .padbtn').is_visible()


def test_older_phone_with_the_game_is_not_asked_for_what_it_does_not_know(play):
    host, ann = play(trains=1)
    ann.evaluate("delete guest.world.room; guest.view = ''; drawGuest()")
    assert ann.locator('#bring').count() == 0


def test_screen_off_stops_the_trains_held_here(play):
    host, ann = play(trains=1)
    bring(ann)
    ann.click('#gready')
    ann.click('#gfwd')
    ann.wait_for_function("held[0].sent === 30")
    ann.evaluate("Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange'))")
    ann.wait_for_function("held[0].sent === 0")
    host.wait_for_function("!trains[1].connected")
    ann.evaluate("Object.defineProperty(document, 'hidden', { value: false, configurable: true }); document.dispatchEvent(new Event('visibilitychange'))")
    host.wait_for_function("trains[1].connected")


def test_message_about_a_train_fits_through_the_worker(play):
    host, ann = play(trains=1)
    bring(ann)
    host.wait_for_function("trains.length === 2")
    size = ann.evaluate("""() => { const sent = [], real = guest.link.send;
        guest.link.send = (data) => { sent.push(JSON.stringify(data).length); real(data); };
        Object.assign(held[0], { name: '"'.repeat(20), set: 'historicky', no: 1000, speed: -100, light: 100, battery: 100, got: 100000, station: { speed: -100, arrived: null }, told: -9999, timer: null, lightPort: 1 });
        report(held[0]); return sent[0]; }""")
    assert 200 < size <= 300  # MOST.fromGuest in together/worker.mjs


@pytest.mark.parametrize('size', [(320, 568), (384, 692), (692, 384), (800, 1280), (1280, 800)])
def test_windows_and_buttons_fit(play, size):
    host, ann = play(trains=4, size=size)
    bring(ann)
    bring(ann, hub=6, picture=1)
    host.wait_for_function("trains.length === 6")
    connect_pad(ann)
    ann.wait_for_timeout(100)
    inside = "(s) => [...document.querySelectorAll(s)].every((e) => { const r = e.getBoundingClientRect(); return r.height > 20 && r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; })"
    assert ann.evaluate(inside, '#gready, #held button, #ghead .padbtn')
    ann.click('#ghead .padbtn')
    assert ann.evaluate("(({ scrollWidth, clientWidth }) => scrollWidth <= clientWidth)(document.getElementById('padbox'))")
    ann.locator('#padbox .closer').scroll_into_view_if_needed()
    ann.click('#padbox .closer')
    ann.click('#gready')
    connect_pad(host)
    assert host.evaluate(inside, '.card.onpad, #stop')


# A game controller, as the browser shows it
A, B, X, Y, LB, RB, LT, RT, MENU, UP, DOWN = 0, 1, 2, 3, 4, 5, 6, 7, 9, 12, 13


def controllers(page, count=1):
    page.evaluate("""(count) => {
      window.pads = Array.from({ length: count }, (_, index) => ({ index, connected: true, mapping: 'standard', buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }));
      navigator.getGamepads = () => pads;
      dispatchEvent(new Event('gamepadconnected'));
    }""", count)
    page.wait_for_function("(count) => players.size === count", arg=count)


def hold(page, button, value=1, index=0):
    page.evaluate("([i, b, value]) => { pads[i].buttons[b] = { pressed: value > 0, value }; }", [index, button, value])
    page.evaluate("() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))")


def tap(page, button, index=0):
    hold(page, button, 1, index)
    hold(page, button, 0, index)


def test_controller_drives_in_steps_and_changes_trains(start):
    page = start(trains=3)
    controllers(page)
    assert page.locator('.card.onpad').count() == 1
    tap(page, UP), tap(page, UP)
    assert speeds(page) == [20, 0, 0]
    tap(page, RB), tap(page, DOWN)
    assert speeds(page) == [20, -10, 0]
    tap(page, LB), tap(page, B)
    assert speeds(page) == [0, -10, 0]
    tap(page, MENU)
    assert speeds(page) == [0, 0, 0]


def test_triggers_of_the_controller(start):
    page = start(trains=1)
    page.evaluate("prefs.ramp = 0")
    controllers(page)
    hold(page, RT)
    page.wait_for_function("trains[0].speed >= 40")
    hold(page, RT, 0)
    speed = speeds(page)[0]
    page.wait_for_timeout(300)
    assert speeds(page) == [speed]  # it goes on
    hold(page, LT)
    page.wait_for_function("trains[0].speed === 0")
    page.wait_for_timeout(400)
    assert speeds(page) == [0]  # not straight into the other direction
    hold(page, LT, 0), hold(page, LT)
    page.wait_for_function("trains[0].speed <= -20")
    page.click('.halt')  # stopped on the screen while the trigger is still held
    page.wait_for_timeout(400)
    assert speeds(page) == [0]


def test_controller_of_a_child_and_a_lost_one(start):
    page = start(trains=1)
    controllers(page)
    page.evaluate("setKid(true)")
    hold(page, RT)
    page.wait_for_timeout(400)
    assert speeds(page) == [30]
    hold(page, RT, 0)
    tap(page, X)
    assert page.evaluate("trains[0].station") is None  # no stations for children
    page.evaluate("pads[0].connected = false")
    page.wait_for_function("players.size === 0")
    assert page.evaluate("$('msg').textContent === T('padLost')")
    assert speeds(page) == [30]


def test_held_trigger_does_not_set_off_another_train(start):
    page = start(trains=2)
    controllers(page)
    hold(page, RT)
    page.wait_for_function("trains[0].speed >= 20")
    page.evaluate("fake.devices[1].gatt.disconnect()")  # the controller now has the other train
    page.wait_for_function("[...players.values()][0].drives === trains[1]")
    page.wait_for_timeout(400)
    assert speeds(page)[1] == 0
    hold(page, RT, 0), hold(page, RT)
    page.wait_for_function("trains[1].speed >= 10")


def test_two_controllers_have_their_own_trains(start):
    page = start(trains=2)
    controllers(page, 2)
    tap(page, UP, 0), tap(page, DOWN, 1)
    assert speeds(page) == [10, -10]
    assert page.locator('.card.onpad').count() == 2
