"""Two locomotives, each with its own hub, as one train."""
import json

from test_app import powers


def couple(page, first=False, second=True):
    """Through the dialogs. True = this one is turned the other way."""
    page.evaluate("prefs.ramp = 0; TRY.time = 80; window.lamps = (n) => (fake.log.filter((x) => x.n === n && x.m[0] === 0x81 && x.m[1] === 1).at(-1) || { m: [] }).m[5]")
    page.locator('.name').first.click()
    page.click('#tworow')
    page.locator('#others .setrow').first.click()
    page.click('#mnext')
    for back in (first, second):
        page.wait_for_selector('#mback:not(:disabled)')
        page.click('#mback' if back else '#mfwd')
    page.wait_for_selector('#mnext')
    assert page.evaluate("$('mtitle').textContent === T('twoOk')")
    page.click('#mnext')


def test_two_locomotives_run_as_one(start):
    page = start(trains=3)
    couple(page)
    assert page.locator('.card').count() == 2
    page.evaluate("fake.log.length = 0")
    page.locator('.fwd').first.click()
    page.wait_for_function("trains[0].sent === 10")
    runs = lambda n: [x for x in powers(page, n) if x]  # a standing one may be told to stand once more after the coupling
    assert (runs(1), runs(2), runs(3)) == ([10], [-10], [])  # the other one is built in the other way
    times = page.evaluate("fake.log.filter((x) => x.power).map((x) => x.time)")
    assert abs(times[0] - times[1]) < 20
    page.locator('.lamp').first.click()
    page.wait_for_function("lamps(1) === 100 && !lamps(2)")  # the one in front
    page.locator('.halt').first.click()
    page.wait_for_function("[1, 2].every((n) => fake.log.filter((x) => x.n === n && x.power !== null).at(-1).power === 0)")
    page.locator('.fwd').first.click()
    page.click('#stop')
    page.wait_for_function("[1, 2].every((n) => fake.log.filter((x) => x.n === n && x.power !== null).at(-1).power === 0)")
    page.evaluate("fake.log.length = 0")
    page.evaluate("setLed(trains[0])")
    page.wait_for_timeout(100)
    leds = page.evaluate("fake.log.filter((x) => x.m[1] === 0x32).map((x) => [x.n, x.m[5]])")
    assert sorted(leds) == [[1, leds[0][1]], [2, leds[0][1]]]


def test_both_stop_when_one_is_lost(start):
    for lost, other in ((1, 2), (2, 1)):
        page = start(trains=2)
        couple(page)
        page.evaluate("go(trains[0], 50)")
        page.wait_for_function("trains[0].sent === 50")
        page.evaluate("(n) => { fake.on[n] = false; fake.gone(devices().find((t) => t.device === fake.devices[n])); }", lost)
        page.wait_for_function("(n) => fake.log.filter((x) => x.n === n && x.power !== null).at(-1).power === 0", arg=other)
        assert page.evaluate("trains[0].speed === 0 && trains[0].lost && !$('far').hidden")
        assert page.locator('.state').first.inner_text() == page.evaluate("T('twoWaits')")
        page.evaluate("go(trains[0], 50)")  # half of the train does not set off
        page.wait_for_timeout(200)
        assert page.evaluate("trains[0].speed") == 0
        page.evaluate("(n) => { fake.on[n] = true; }", lost)
        page.locator('.again').first.click()
        page.wait_for_function("rides(trains[0])")
        page.evaluate("fake.log.length = 0; go(trains[0], 20)")
        page.wait_for_function("trains[0].sent === 20 && [1, 2].every((n) => fake.log.some((x) => x.n === n && Math.abs(x.power) === 20))")


def test_couple_is_remembered_parked_and_split(start):
    page = start(trains=2)
    names = page.evaluate("trains.map((t) => t.name)")
    couple(page)
    page.reload()
    page.wait_for_selector('.card')
    assert page.evaluate("[trains.length, trains[0].second.name, trains[0].second.reversed]") == [1, names[1], True]
    page.evaluate("fake.pick = 2")
    page.locator('.again').click()  # the second one answers first
    page.wait_for_function("trains[0].second.connected && !trains[0].connected && !connecting")
    page.evaluate("fake.pick = 1")
    page.locator('.again').click()
    page.wait_for_function("rides(trains[0])")
    assert page.evaluate("trains.length") == 1
    page.evaluate("devices().forEach((t) => t.device.gatt.disconnect())")
    page.evaluate("toDepot(trains[0]); save()")
    page.reload()
    page.wait_for_function("depot.length === 1 && depot[0].second && !trains.length")
    page.evaluate("fake.pick = 2; void connectTrain(null)")
    page.wait_for_function("trains.length === 1 && trains[0].second.connected && !depot.length && !connecting")
    page.evaluate("fake.pick = 1; void connectTrain(trains[0])")
    page.wait_for_function("rides(trains[0])")
    page.locator('.name').click()
    assert page.locator('#remove').is_hidden() and page.locator('#tworow').is_hidden()
    page.show('#splitrow')
    page.click('#splitrow')
    page.click('#askno')
    assert page.evaluate("trains.length") == 1 and page.locator('#edit').is_visible()
    page.click('#splitrow')
    assert all(name in page.inner_text('#asktext') for name in names)
    page.click('#askyes')
    page.wait_for_function("trains.length === 2")
    assert page.evaluate("trains.map((t) => [t.name, t.reversed, t.second, t.first])") == [[names[0], False, None, None], [names[1], False, None, None]]
    assert page.locator('.state').nth(1).inner_text()
    page.evaluate("fake.log.length = 0; go(trains[1], 30)")
    page.wait_for_function("trains[1].sent === 30")
    assert powers(page, 1) in ([], [0]) and powers(page, 2)[-1] == 30


def test_couple_in_a_backup(start):
    page = start(trains=3)
    couple(page)
    with page.expect_download() as download:
        page.evaluate("navigator.canShare = undefined; exportBackup()")
    data = json.loads(open(download.value.path(), encoding='utf-8').read())
    assert [('behind' in t) for t in data['trains']] == [False, True, False]
    other = start()
    other.evaluate("(text) => importBackup(new File([text], 'b.txt'))", json.dumps(data))
    other.wait_for_function("trains.length === 2 && trains[0].second")
    assert other.evaluate("trains[0].second.reversed && trains[0].second.solo === false")


def test_new_direction_turns_both(start):
    page = start(trains=2)
    couple(page, False, False)
    page.locator('.name').first.click()
    page.show('#reversed')
    page.locator('label:has(#reversed)').click()
    page.click('#done')
    page.evaluate("fake.log.length = 0; go(trains[0], 40)")
    page.wait_for_function("trains[0].sent === 40")
    assert (powers(page, 1), powers(page, 2)) == ([-40], [-40])


def test_no_couple_with_duplo_or_an_offline_one(start):
    page = start(trains=2)
    page.evaluate("fake.duplo = { 3: 0 }; fake.pick = 3; void connectTrain(null)")
    page.wait_for_selector('#picker[open]')
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    page.evaluate("fake.devices[2].gatt.disconnect()")
    page.locator('.name').first.click()
    page.click('#tworow')
    assert page.locator('#others .setrow').count() == 1
    assert page.locator('#others .setrow').is_disabled()


def test_lights_change_ends_with_the_direction(start):
    page = start(trains=2)
    couple(page)
    page.locator('.lamp').first.click()
    page.wait_for_function("lamps(1) === 100 && lamps(2) === 0")
    page.evaluate("go(trains[0], -40)")
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 100")
    page.evaluate("halt(trains[0])")
    page.wait_for_timeout(200)
    assert page.evaluate("[lamps(1), lamps(2)]") == [0, 100]  # it stands and has not turned
    page.locator('.lamp').first.click()  # dimmed
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 30")
    page.evaluate("go(trains[0], 20)")
    page.wait_for_function("lamps(1) === 30 && lamps(2) === 0")
    page.locator('.name').first.click()
    page.show('#endsrow')
    page.locator('#endsrow').click()
    page.wait_for_function("lamps(1) === 30 && lamps(2) === 30")
    page.locator('#endsrow').click()
    page.wait_for_function("lamps(1) === 30 && lamps(2) === 0")
    page.click('#done')
    page.locator('.lamp').first.click()
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 0")
    page.evaluate("go(trains[0], -20)")
    page.wait_for_function("trains[0].sent === -20")
    page.wait_for_timeout(100)
    assert page.evaluate("[lamps(1), lamps(2)]") == [0, 0]


def test_lights_have_their_own_menu_and_all_of_it_is_seen(start):
    page = start(trains=2, size=(360, 640))
    page.locator('.name').first.click()
    assert page.locator('#foldlight').is_hidden()  # one hub, nothing to choose
    page.click('#done')
    couple(page)
    page.locator('.name').first.click()
    page.click('#foldlight summary')
    page.wait_for_timeout(200)
    assert page.evaluate("$('crossrow').getBoundingClientRect().bottom <= document.querySelector('#edit .bottom').getBoundingClientRect().top")


def test_lights_can_be_swapped(start):
    """The cable from the first hub may lead to the rear end, the direction of the train stays."""
    page = start(trains=2)
    couple(page)
    page.locator('.lamp').first.click()
    page.wait_for_function("lamps(1) === 100 && lamps(2) === 0")
    page.locator('.name').first.click()
    page.show('#crossrow')
    page.locator('#crossrow').click()
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 100")
    page.locator('#endsrow').click()  # both shine, there is nothing to swap
    page.wait_for_function("lamps(1) === 100 && lamps(2) === 100")
    assert page.locator('#crossrow').is_hidden()
    page.locator('#endsrow').click()
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 100")
    page.click('#done')
    page.evaluate("fake.log.length = 0; go(trains[0], -40)")
    page.wait_for_function("lamps(1) === 100 && lamps(2) === 0")
    assert [x for x in powers(page, 1) if x] == [-40]  # the slider still means the same
    page.evaluate("go(trains[0], 40)")
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 100")
    with page.expect_download() as download:
        page.evaluate("navigator.canShare = undefined; exportBackup()")
    data = json.loads(open(download.value.path(), encoding='utf-8').read())
    assert [t.get('cross') for t in data['trains']] == [True, None]
    page.reload()
    page.wait_for_selector('.card')
    assert page.evaluate("trains[0].cross") is True
    other = start()
    other.evaluate("(text) => importBackup(new File([text], 'b.txt'))", json.dumps(data))
    other.wait_for_function("trains.length === 1 && trains[0].second && trains[0].cross")


def test_hub_with_lights_only(start):
    page = start()
    page.evaluate("fake.bare = [2]; prefs.ramp = 0; TRY.time = 80; window.lamps = (n) => (fake.log.filter((x) => x.n === n && x.m[0] === 0x81 && x.m[1] === 1).at(-1) || { m: [] }).m[5]")
    for n in (1, 2):
        page.evaluate("(n) => { fake.pick = n; void connectTrain(null); }", n)
        page.wait_for_selector('#picker[open]')
        page.locator('#sets .setrow').last.click()
        page.click('#done')
    name = page.evaluate("trains[0].name")
    page.locator('.name').nth(1).click()  # from the card of the lights, the train with the motor stays anyway
    page.click('#tworow')
    page.locator('#others .setrow').first.click()
    page.click('#mnext')
    page.wait_for_selector('#mfwd:not(:disabled)')
    page.click('#mfwd')
    assert page.evaluate("$('mtitle').textContent === T('twoOkLight')")  # nothing to try on the other one
    page.click('#mnext')
    assert page.evaluate("[trains.length, trains[0].name, trains[0].second.bare]") == [1, name, True]
    page.locator('.lamp').click()
    page.locator('.back').click()
    page.wait_for_function("lamps(1) === 0 && lamps(2) === 100")
    assert not [x for x in powers(page, 2) if x]
    page.evaluate("fake.on[2] = false; fake.devices[2].gatt.disconnect()")
    page.wait_for_function("lamps(1) === 100")  # the only light that is left
    assert page.evaluate("trains[0].speed") == -10  # the train goes on
    assert page.locator('.state').inner_text() == page.evaluate("T('twoDark')")
    page.reload()
    page.evaluate("fake.bare = [2]; fake.pick = 1; window.lamps = (n) => (fake.log.filter((x) => x.n === n && x.m[0] === 0x81 && x.m[1] === 1).at(-1) || { m: [] }).m[5]")
    page.locator('.again').click()
    page.wait_for_function("rides(trains[0]) && !connecting")
    page.evaluate("fake.pick = 2")
    page.locator('.name').click()
    page.show('#relight')
    page.click('#relight')
    page.wait_for_function("trains[0].second.connected && !connecting")
    page.wait_for_function("lamps(1) === 100 && lamps(2) === 0")
    assert page.evaluate("trains.length") == 1


def test_two_coupled_sets_are_drawn_as_one_long_train(start):
    page = start(size=(1280, 800), trains=2)
    page.evaluate("setPicture(trains[0], 'expres'); setPicture(trains[1], 'osobni')")
    width = lambda: int(float(page.locator('.view svg').first.get_attribute('viewBox').split()[2]))
    assert width() == 372
    couple(page)
    assert width() > 600 and page.locator('.view svg g[transform*="scale(-1 1)"]').count() == 1
    box = page.evaluate("""() => { const s = document.querySelector('.view svg'), v = s.viewBox.baseVal, all = [...s.children].map((x) => x.getBBox()), g = s.querySelector(':scope > g').getCTM(), m = s.getCTM();
        const left = Math.min(...[...s.querySelectorAll('*')].map((x) => x.getBoundingClientRect().left)), right = Math.max(...[...s.querySelectorAll('*')].map((x) => x.getBoundingClientRect().right)), r = s.getBoundingClientRect(); return [left - r.left, r.right - right, r.width]; }""")
    assert all(0 <= x < box[2] * 0.06 for x in box[:2]), box  # both noses fit
    page.locator('.pic').first.click()
    assert page.locator('#choose .thumb g[transform*="scale(-1 1)"]').count() == 1
    page.click('#foldtwo summary')
    page.click('#splitrow')
    page.click('#askyes')
    page.wait_for_function('trains.length === 2')
    assert width() == 372


def test_lights_at_the_other_end_make_no_second_train(start):
    page = start(trains=1)
    page.evaluate("setPicture(trains[0], 'expres'); const u = newTrain({ mac: 'x', set: 'expres', bare: true }); trains[0].second = u; u.first = trains[0]; render(trains[0])")
    assert page.evaluate("!rearSet(trains[0]) && !picture(trains[0], false).includes('scale(-1 1)')")
    page.evaluate("trains[0].second = null")
