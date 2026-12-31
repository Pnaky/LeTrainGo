"""A hub that stops answering commands while the connection looks fine, and the diary of connections people can send."""
import re

from test_two import couple

POWER = 'n => fake.log.filter(x => x.n === n && x.power !== null).at(-1).power'


def drive(page, speed='40', train=0):
    page.locator('input[type=range]').nth(train).fill(speed)
    page.wait_for_function("n => trains[n].sent === trains[n].speed && !trains[n].busy", arg=train)


def silence(page, n=1):
    """The hub stops answering and the app finds out with the next command."""
    page.evaluate('n => { fake.hush.push(n); window.before = fake.log.length; window.since = performance.now(); }', n)


def back(page, train=0, timeout=6000):
    page.wait_for_function('n => trains[n].hung', arg=train, timeout=timeout)
    page.wait_for_function('n => trains[n].connected && !trains[n].hung && trains[n].sent === 0 && !trains[n].busy', arg=train, timeout=timeout)
    return page.evaluate('performance.now() - since')


def counts(page):
    return {k: v for k, v in page.evaluate('play.counts').items() if k.split()[0] in ('hung', 'lost', 'connect', 'send')}


def diary(page, what=''):
    return [x for x in page.evaluate("JSON.parse(localStorage.getItem('vlaky-diary'))") if f';{what}' in x]


def test_stop_pressed_while_the_hub_is_silent_works_in_seconds(start):
    for remember in (True, False):  # also in a browser that does not connect by itself
        page = start(trains=1, remember=remember)
        page.evaluate('setHelp(true)')
        drive(page)
        silence(page)
        page.locator('input[type=range]').fill('60')
        page.wait_for_timeout(500)
        page.click('#stop')
        assert page.evaluate(POWER, 1) == 40  # it still runs
        assert back(page) < 5000
        assert page.evaluate(POWER, 1) == 0
        assert page.locator('#msg').text_content() == 'Vlak 1 přestal odpovídat, proto jsem se znovu připojil a zastavil ho.'
        assert page.locator('#far').is_hidden()
        assert counts(page) == {'hung 1': 1, 'lost': 1, 'connect auto': 1}  # the stop did not reach the train, so it was lost while moving
        drive(page, '30')
        assert page.evaluate(POWER, 1) == 30


def test_train_does_not_go_on_by_itself(start):
    page = start(trains=1, remember=True)
    page.evaluate("() => { window.warned = ''; new MutationObserver(() => { warned += $('far').textContent; }).observe($('far'), { childList: true, attributes: true }); }")
    drive(page)
    silence(page)
    page.locator('input[type=range]').fill('60')
    back(page)
    assert 'ztratil spojení' in page.evaluate('warned')  # how to stop it by hand meanwhile
    page.wait_for_timeout(500)
    assert page.evaluate(POWER, 1) == 0 and page.evaluate('trains[0].speed') == 0 and page.locator('#far').is_hidden()


def test_standing_train_comes_back_without_a_word(start):
    page = start(trains=1, remember=True)
    page.evaluate('setHelp(true)')
    drive(page)
    page.click('.halt')
    page.wait_for_function('trains[0].sent === 0 && !trains[0].busy')
    silence(page)
    page.evaluate('void setLed(trains[0]).catch(() => {})')
    back(page)
    assert counts(page) == {'hung 1': 1, 'connect auto': 1}
    assert 'přestal odpovídat' not in page.locator('#msg').text_content() and page.locator('#far').is_hidden()


def test_slow_hub_is_not_disconnected(start):
    page = start(trains=1, remember=True)
    page.evaluate('setHelp(true)')
    page.evaluate('fake.delay = 1600')
    page.evaluate('go(trains[0], 10)')
    page.wait_for_function('trains[0].sent === 10', timeout=8000)
    assert counts(page) == {} and page.evaluate('trains[0].connected')
    slow = diary(page, 'slow')  # the app may be asking the hub about something else at the same time
    assert any(re.search(r'train 1;slow answer;1[67]\d\d ms, command 81 00$', x) for x in slow), slow


def test_trains_that_are_off_do_not_hold_it_up(start):
    page = start(trains=2, remember=True)
    page.evaluate("""() => {  // connecting to a hub that is off takes until the app cancels it
        const { gatt } = fake.devices[2], drop = gatt.disconnect;
        let cancel = null;
        fake.on[2] = false;
        drop();
        gatt.connect = () => new Promise((r, reject) => { cancel = () => reject(new Error('cancelled')); });
        gatt.disconnect = () => { if (cancel) cancel(); drop(); };
    }""")
    page.wait_for_function('auto === trains[1]', timeout=15000)
    drive(page)
    page.wait_for_function('auto === trains[1]', timeout=15000)
    silence(page)
    page.locator('input[type=range]').nth(0).fill('60')
    assert back(page) < 5500


def test_two_silent_hubs_both_come_back(start):
    page = start(trains=2, remember=True)
    drive(page)
    drive(page, train=1)
    silence(page)
    silence(page, 2)
    page.click('#stop')
    page.wait_for_function('trains.every(t => t.hung || t.connected) && trains.some(t => t.hung)')
    page.wait_for_function('trains.every(t => t.connected && !t.hung && t.sent === 0)', timeout=8000)
    assert [page.evaluate(POWER, n) for n in (1, 2)] == [0, 0]


def test_two_locomotives_stop_when_one_is_silent(start):
    page = start(trains=2, remember=True)
    couple(page)
    page.evaluate('go(trains[0], 40)')
    page.wait_for_function('trains[0].sent === 40')
    silence(page, 2)
    page.click('#stop')
    page.wait_for_function('trains[0].second.hung', timeout=4000)
    page.wait_for_function('trains[0].second.connected && trains[0].sent === 0', timeout=6000)
    assert [page.evaluate(POWER, n) for n in (1, 2)] == [0, 0]


def test_hub_that_does_not_come_back_keeps_the_warning(start):
    page = start(trains=1, remember=True)
    drive(page)
    silence(page)
    page.evaluate('fake.on[1] = false')
    page.click('#stop')
    page.wait_for_selector('#far:not([hidden])', timeout=4000)
    page.wait_for_timeout(3000)
    assert 'ztratil spojení' in page.inner_text('#far')
    page.evaluate('fake.on[1] = true')
    back(page)
    assert page.locator('#far').is_hidden()


def test_hub_that_is_turning_off_may_stay_silent(start):
    page = start(trains=1, remember=True)
    page.evaluate('setHelp(true)')
    page.evaluate("""() => { const c = trains[0].characteristic, write = c.writeValueWithResponse;
        c.writeValueWithResponse = (d) => d[2] === 2 ? new Promise(() => {}) : write(d); }""")
    page.evaluate('void powerOff(trains[0])')
    page.wait_for_timeout(3000)
    assert 'hung 1' not in counts(page)
    assert diary(page, 'NO ANSWER') == []


# --- diary ---

def test_diary_says_what_happened_without_names(start):
    page = start(trains=1, remember=True)
    page.evaluate("trains[0].name = 'Tajné jméno'; setPicture(trains[0], 'expres'); trains[0].hubName = true; nameHub(trains[0]); save()")
    drive(page)
    silence(page)
    page.click('#stop')
    back(page)
    page.reload()
    page.evaluate("navigator.canShare = () => true, navigator.share = async (x) => { window.shared = { title: x.title, name: x.files[0].name, text: await x.files[0].text() }; }, 1")
    page.click('#gear')
    page.show('#diary')
    page.click('#diary')
    page.wait_for_function('window.shared')
    shared = page.evaluate('shared')
    text = shared['text']
    assert shared['title'] == 'Záznam spojení' and shared['name'] == 'le-train-go-connection-log.txt'
    assert text.splitlines()[0] == page.evaluate("APP + ' ' + VERSION + ', connection log'")
    assert 'phone: ' in text and re.search(r'^train 1 \(60337\): ', text, re.M)
    whats = [x.split(';')[2] for x in text.split('time;train;what;detail\n')[1].splitlines()]
    order = ['opened', 'connected', 'NO ANSWER', 'disconnected', 'connected', 'back', 'hidden', 'opened']
    assert [x for x in whats if x in order][:8] == order  # it may connect again meanwhile
    assert re.search(r'NO ANSWER;command 81 00, speed 40, wanted 0$', text, re.M)
    assert re.search(r'disconnected;MOVING, connected \d+ s, commands \d+, answer \d+ ms, longest \d+ ms, signal -55 dBm, battery 77 %$', text, re.M)
    assert 'Tajn' not in text and '01:02:03' not in text and 'device-' not in text


def test_diary_does_not_grow_forever(start):
    page = start()
    page.evaluate("() => { for (let i = 0; i < 500; i++) note('try ' + i); }")
    rows = diary(page)
    assert len(rows) == 400 and rows[-1].split(';')[2] == 'try 499'


def test_diary_without_sharing_is_copied(start):
    page = start()
    page.click('#gear')
    page.show('#diary')
    page.evaluate('navigator.canShare = undefined, 1')
    page.click('#diary')
    page.wait_for_function("document.querySelector('#ask[open]')")
    assert 'connection log' in page.evaluate('navigator.clipboard.readText()')
    page.click('#askyes')
