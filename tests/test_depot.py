"""The depot: trains that are remembered, but wait outside the main screen."""
import json

import pytest

from test_app import fits
from test_remote import bring
from test_together import play  # noqa: F401

SETS = ['expres', 'osobni', 'nakladni', 'diesel', 'pristavni', 'parni', 'historicky', 'polarni']


def saved(n, color=0, **more):
    return {'mac': f'01:02:03:04:05:{n:02x}', 'name': f'T{n}', 'color': color, 'icon': 0, 'set': SETS[n % 8], 'light': 0, 'reversed': False, 'seen': n, **more}


def fill(page, tracks=6, depot=4):
    """Opens the app with remembered trains. The numbers of the depot begin at 11, hub 9 is the remote control."""
    page.evaluate("""([tracks, depot]) => { localStorage.setItem('vlaky', JSON.stringify(tracks)); localStorage.setItem('vlaky-depo', JSON.stringify(depot)); }""",
                  [[saved(n + 1, n) for n in range(tracks)], [saved(n + 11, n) for n in range(depot)]])
    page.reload()
    page.wait_for_function(f"trains.length === {tracks} && depot.length === {depot}")
    page.evaluate("for (let n = 10; n < 20; n++) fake.on[n] = true")


def state(page):
    """Names on the main screen, a star = connected, and in the depot."""
    return page.evaluate("[trains.map((t) => t.name + (t.connected ? '*' : '')), depot.map((t) => t.name)]")


def connect(page, hub, card=None):
    page.evaluate("([hub, card]) => { fake.pick = hub; return connectTrain(card === null ? null : trains[card]); }", [hub, card])


def test_train_from_the_depot_takes_the_place_of_the_chosen_one(start):
    page = start()
    fill(page)
    page.locator('.shed').nth(2).click()
    assert 'T3' in page.inner_text('#depotnote') and page.locator('.stall').count() == 4
    page.locator('.stall .out').nth(1).click()
    assert state(page) == [['T1', 'T2', 'T12', 'T4', 'T5', 'T6'], ['T3', 'T11', 'T13', 'T14']]
    assert page.locator('dialog[open]').count() == 0 and 'T12' in page.inner_text('#msg') and 'T3' in page.inner_text('#msg')
    page.reload()
    assert state(page) == [['T1', 'T2', 'T12', 'T4', 'T5', 'T6'], ['T3', 'T11', 'T13', 'T14']]


def test_connecting_a_train_brings_it_from_the_depot(start):
    page = start()
    fill(page)
    connect(page, 13, card=4)
    assert state(page) == [['T1', 'T2', 'T3', 'T4', 'T13*', 'T6'], ['T5', 'T11', 'T12', 'T14']]
    assert page.locator('dialog[open]').count() == 0  # known, so nobody asks which one it is
    assert page.evaluate("[trains[4].set, trains[4].color, trains[4].home]") == [SETS[13 % 8], 4, 2]  # its color is taken for now
    connect(page, 11)  # without a card the one that has not run for the longest time leaves
    assert state(page) == [['T11*', 'T2', 'T3', 'T4', 'T13*', 'T6'], ['T1', 'T5', 'T12', 'T14']]


def test_new_train_makes_room_and_keeps_all_the_others(start):
    page = start()
    fill(page)
    connect(page, 7)
    page.locator('#sets .setrow').last.click()
    page.click('#done')
    tracks, depot = state(page)
    assert tracks[0].endswith('11*') and len(tracks) == 6 and depot[0] == 'T1' and len(depot) == 5


def test_connected_trains_never_leave_by_themselves(start):
    page = start()
    fill(page)
    for n in range(6):
        connect(page, n + 1, card=n)
    before = state(page)
    connect(page, 11)
    assert state(page) == before and '6' in page.inner_text('#msg')
    assert not page.evaluate("fake.devices[11].gatt.connected || depot[0].connected")
    page.click('#gear')
    page.show('#addmore')
    assert not page.locator('#addmore').is_visible()
    page.show('#setdepot')
    page.click('#setdepot')
    assert page.locator('.stall .out:not(:disabled)').count() == 0 and '6' in page.inner_text('#depotnote')
    page.locator('.stall .bay').first.click()
    assert not page.locator('#shunt').is_visible()


def test_original_color_comes_back_in_the_depot(start):
    page = start()
    fill(page)
    page.evaluate("toTracks(depot[0], trains[5]); toDepot(trains[5]); save()")
    assert page.evaluate("JSON.parse(localStorage.getItem('vlaky-depo'))[0].color") == 0
    page.evaluate("toTracks(depot[0])")
    page.reload()
    colors = page.evaluate("trains.map((t) => t.color)")
    assert len(set(colors)) == len(colors) == 6


def test_train_goes_to_the_depot_by_hand_and_is_edited_there(start):
    page = start()
    fill(page, tracks=2, depot=0)
    assert page.locator('.shed:visible').count() == 0 and not page.locator('#opendepot').is_visible()
    page.locator('.badge').first.click()
    page.click('#shunt')
    assert state(page) == [['T2'], ['T1']] and page.locator('.shed:visible').count() == 1
    page.click('#opendepot')
    page.locator('.bay').click()
    page.fill('#ename', 'Babička')
    page.click('#done')
    page.wait_for_function("document.querySelector('.stall b').textContent === 'Babička'")
    page.locator('.bay').click()
    page.click('#shunt')
    assert state(page) == [['T2', 'Babička'], []] and page.locator('dialog[open]').count() == 0


def test_removing_from_the_depot(start):
    page = start()
    fill(page, tracks=1, depot=1)
    page.evaluate("localStorage.setItem(photoKey(depot[0]), 'x')")
    page.click('#opendepot')
    page.locator('.bay').click()
    page.click('#remove')
    page.click('#askyes')
    page.wait_for_function("!depot.length")
    assert page.locator('dialog[open]').count() == 0 and page.locator('.shed:visible').count() == 0
    assert page.evaluate("[localStorage.getItem('vlaky-depo'), localStorage.getItem(photoKey({ mac: '01:02:03:04:05:0b' }))]") == ['[]', None]


def test_full_depot_lets_nobody_in(start):
    page = start()
    fill(page, depot=40)
    connect(page, 7)
    assert len(state(page)[1]) == 40 and state(page)[0] == ['T1', 'T2', 'T3', 'T4', 'T5', 'T6']


def test_backup_holds_the_depot(start, tmp_path):
    page = start()
    fill(page)
    page.click('#gear')
    with page.expect_download() as download:
        page.show('#export')
        page.click('#export')
    file = tmp_path / 'backup.txt'
    download.value.save_as(file)
    other = start()
    other.click('#gear')
    other.set_input_files('#backup', file)
    other.wait_for_function("trains.length === 6 && depot.length === 4")
    assert state(other) == state(page)
    assert other.evaluate("depot.map((t) => t.color)") == [0, 1, 2, 3] and other.inner_text('#asktext').endswith('10.')
    other.click('#askyes')
    other.set_input_files('#backup', file)  # once more changes nothing
    other.wait_for_timeout(300)
    assert state(other) == state(page)


def test_damaged_depot_does_not_stop_the_app(start):
    page = start()
    fill(page, tracks=2, depot=1)
    page.evaluate("localStorage.setItem('vlaky-depo', '{')")
    page.reload()
    assert state(page) == [['T1', 'T2'], []]


def test_train_from_the_depot_connects_by_itself_when_chrome_remembers_it(start):
    page = start(remember=True, trains=2)
    page.evaluate("fake.on[1] = false; trains[0].device.gatt.disconnect()")
    page.evaluate("toDepot(trains[0]); save(); summary(); fake.on[1] = true")
    page.wait_for_timeout(3500)
    assert not page.evaluate("depot[0].connected")  # it waits there
    page.click('#opendepot')
    page.locator('.stall .out').click()
    page.wait_for_function("trains.length === 2 && trains[1].connected", timeout=6000)


@pytest.mark.parametrize('lang', ['cs-CZ', 'de-DE', 'es-ES', 'fr-FR', 'hu-HU', 'pl-PL', 'pt-BR', 'en-US'])
def test_depot_fits_in_every_language(start, lang):
    page = start(size=(360, 640), lang=lang)
    inside = """(s) => [...document.querySelectorAll(s)].filter((e) => e.offsetWidth && e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent)"""
    fill(page, tracks=2)
    assert fits(page) == [] and page.evaluate(inside, '.under button') == []
    page.locator('.badge').first.click()
    assert page.evaluate(inside, '#edit, #efoot') == []
    page.click('#done')
    fill(page)
    assert fits(page) == []
    page.locator('.shed').first.click()
    assert page.evaluate(inside, '#depot, .stall .out') == []
    boxes = page.evaluate("[...document.querySelectorAll('.stall')].map((e) => e.offsetWidth)")
    assert len(set(boxes)) == 1


@pytest.mark.parametrize('size', [(384, 692), (740, 360), (820, 1180), (1024, 768), (1280, 800)])
@pytest.mark.parametrize('tracks', [2, 6, 8])
def test_cards_with_the_depot_fit(start, size, tracks):
    page = start(size=size)
    fill(page, tracks=tracks)
    assert fits(page) == [] and page.locator('.shed:visible').count() == tracks


def test_child_mode_hides_the_depot(start):
    page = start()
    fill(page, tracks=2)
    page.evaluate("prefs.kid = true; applyPrefs(); trains.forEach(render)")
    assert page.locator('.shed:visible, .under:visible').count() == 0


def test_guest_phone_knows_the_trains_from_its_depot(play):
    host, ann = play(trains=1)
    ann.evaluate("(x) => localStorage.setItem('vlaky-depo', x)", json.dumps([saved(5, 3)]))
    ann.evaluate("fake.pick = 5")
    ann.click('#bring')
    host.wait_for_function("trains.length === 2 && trains[1].name === 'T5'")
    assert ann.locator('dialog[open]').count() == 0
    assert ann.evaluate("[saved().length, saved(DEPOT).map((t) => t.name)]") == [0, ['T5']]
    assert host.evaluate("[saved().length, saved(DEPOT).length]") == [1, 0]


def test_guest_phone_puts_a_new_train_into_the_depot_when_its_list_is_full(play):
    host, ann = play(trains=1)
    ann.evaluate("(x) => localStorage.setItem('vlaky', x)", json.dumps([saved(n + 11, n) for n in range(6)]))
    bring(ann)
    host.wait_for_function("trains.length === 2 && trains[1].connected")
    assert ann.evaluate("[saved().length, saved(DEPOT).map((t) => t.set)]") == [6, ['expres']]


def test_train_of_a_child_is_free_after_the_depot(play):
    host, ann = play(trains=2)
    host.evaluate("giveTrain([...game.people.keys()][0], trains[0])")
    host.evaluate("fake.on[1] = false; trains[0].device.gatt.disconnect()")
    host.evaluate("toDepot(trains[0]); save(); summary()")
    ann.wait_for_function("guest.world.trains.length === 1")
    host.evaluate("toTracks(depot[0])")
    assert host.evaluate("[trains.length, trains[1].by]") == [2, None]
