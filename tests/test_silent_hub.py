"""A hub that stops answering commands while the connection looks fine, and the diary of connections people can send."""
import re

import pytest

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


# --- dropping out again and again ---

def faint(page, times, n=1, after=300):
    """The hub drops out soon after it connects, as a real one did after it had stopped answering."""
    page.evaluate("""([n, times, after]) => { const { gatt } = fake.devices[n], connect = gatt.connect;
        window.faints = 0;
        gatt.connect = async () => { const server = await connect(); if (++faints <= times) setTimeout(() => gatt.disconnect(), after); return server; }; }""", [n, times, after])


def test_hub_that_keeps_dropping_out_is_connected_without_a_tap(start):
    for remember in (True, False):
        page = start(trains=1, remember=remember)
        drive(page)
        faint(page, 4)
        silence(page)
        page.locator('input[type=range]').fill('60')
        page.wait_for_function('trains[0].hung')
        page.wait_for_function('faints === 5 && trains[0].live && trains[0].sent === 0', timeout=12000)
        page.wait_for_timeout(600)
        assert page.evaluate('trains[0].live && !trains[0].returning') and page.evaluate(POWER, 1) == 0
        assert all(';automatic' in x for x in diary(page, 'connected;')[1:])
        drive(page, '30')


def test_warning_stays_until_the_stop_gets_through(start):
    page = start(trains=1, remember=True)
    page.evaluate('setHelp(true)')
    drive(page)
    page.evaluate("""() => { const { gatt } = fake.devices[1], connect = gatt.connect; let first = true;  // connects, but no command gets to the motor
        gatt.connect = async () => { const server = await connect(); if (first) { first = false; fake.motor = 99; setTimeout(() => { fake.motor = 2; fake.on[1] = false; gatt.disconnect(); }, 400); } return server; }; }""")
    silence(page)
    page.locator('input[type=range]').fill('60')
    page.wait_for_function('!fake.on[1]', timeout=6000)
    page.wait_for_timeout(300)
    assert 'ztratil spojení' in page.inner_text('#far')
    assert counts(page)['lost'] == 1  # still the same loss
    page.evaluate('fake.on[1] = true')
    page.wait_for_function('trains[0].live && trains[0].sent === 0', timeout=6000)
    page.wait_for_selector('#far', state='hidden')


def test_hub_that_never_holds_gets_a_rest(start):
    page = start(trains=1, remember=True)
    page.evaluate('Object.assign(trains[0], { trouble: performance.now() - PATIENCE }), 1')  # it has gone on for a minute
    page.evaluate("trains[0].talk.since = performance.now(); fake.devices[1].gatt.disconnect()")
    page.wait_for_timeout(1500)
    assert page.evaluate('!trains[0].connected && !trains[0].returning') and page.locator('.again').is_enabled()
    page.wait_for_function('trains[0].live', timeout=6000)  # heard after three seconds


def test_button_does_not_get_under_the_finger_while_the_app_connects(start):
    page = start(trains=1, remember=True)
    drive(page)
    silence(page)
    page.evaluate('fake.on[1] = false')
    page.locator('input[type=range]').fill('60')
    page.wait_for_function('trains[0].returning')
    assert page.locator('.again').is_visible() and page.locator('.again').is_disabled()
    assert page.locator('.state').text_content() == 'připojuji…'
    page.evaluate('fake.on[1] = true')
    page.wait_for_function('trains[0].live', timeout=6000)
    assert page.locator('.again').is_hidden()


# --- looking for trains that are off ---

ASLEEP = """() => {  // hub 2 is off, connecting to it takes until somebody cancels it
    const { gatt } = fake.devices[2], drop = gatt.disconnect, connect = gatt.connect;
    let cancel = null;
    window.tried = 0;
    fake.on[2] = false;
    gatt.connect = () => fake.on[2] ? connect() : new Promise((r, reject) => { tried++; cancel = () => reject(new Error('cancelled')); });
    gatt.disconnect = () => { if (cancel) cancel(); cancel = null; drop(); };
}"""


def test_trains_that_are_off_are_not_looked_for_during_a_ride(start):
    page = start(trains=2, remember=True)
    page.evaluate(ASLEEP)
    page.evaluate('fake.button(2)')
    page.wait_for_function('auto === trains[1]', timeout=15000)  # nothing runs yet
    page.locator('input[type=range]').nth(0).fill('40')
    page.wait_for_function('!auto', timeout=1500)  # the attempt ends when the other train sets off
    page.evaluate('tried = 0, trains[1].lastTry = 0, 1')
    page.wait_for_timeout(1500)
    assert page.evaluate('tried') == 0
    page.evaluate('fake.on[2] = true')  # turned on, so it is heard
    page.wait_for_function('trains[1].live', timeout=3000)
    assert page.evaluate('trains[0].sent') == 40


def test_looking_goes_on_when_the_trains_stand(start):
    page = start(trains=2, remember=True)
    page.evaluate(ASLEEP)
    page.evaluate('fake.button(2)')
    drive(page)
    page.wait_for_function('trains[1].watch', timeout=6000)
    page.click('#stop')
    page.wait_for_function('trains[0].sent === 0')
    page.evaluate('trains[1].lastTry = 0, 1')
    page.wait_for_function('tried > 0', timeout=2000)


def test_train_lost_during_a_ride_is_looked_for(start):
    page = start(trains=2, remember=True)
    drive(page)
    page.evaluate(ASLEEP)
    page.evaluate('fake.gone(trains[1])')  # no goodbye, it may be running somewhere
    page.wait_for_function('tried > 0', timeout=9000)
    assert page.evaluate('trains[0].sent') == 40


def test_closed_warning_does_not_return(start):
    page = start(trains=2, remember=True)
    page.evaluate(ASLEEP)
    page.evaluate('go(trains[1], 40)')
    page.wait_for_function('trains[1].sent === 40')
    page.evaluate("() => { const { gatt } = fake.devices[2], cancel = gatt.disconnect; gatt.disconnect = () => { cancel(); fake.devices[2].ongattserverdisconnected(); }; }")  # Chrome reports a cancelled attempt too
    page.evaluate('fake.gone(trains[1])')
    page.click('#far')
    page.wait_for_function('auto === trains[1]', timeout=9000)
    page.evaluate('trains[1].device.gatt.disconnect()')
    page.wait_for_function('!auto')
    page.wait_for_timeout(300)
    assert page.locator('#far').is_hidden() and not page.evaluate('trains[1].lost')


def test_lost_train_does_not_count_as_running(start):
    page = start(trains=1, remember=True)
    drive(page)
    page.evaluate('fake.on[1] = false; fake.gone(trains[0])')
    page.wait_for_function('!trains[0].connected')
    assert page.evaluate('running()') is False


def test_train_turned_on_again_soon_stays_connected(start):
    page = start(trains=1, remember=True)
    page.evaluate('void powerOff(trains[0])')
    page.wait_for_function('!trains[0].connected')
    page.evaluate('fake.on[1] = true')
    page.evaluate('void connectTrain(trains[0])')
    page.wait_for_function('trains[0].live')
    page.wait_for_timeout(3300)
    assert page.evaluate('trains[0].live') and len(diary(page, 'connected;')) == 2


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
    page.click('#diaryfile')
    page.wait_for_function('window.shared')
    shared = page.evaluate('shared')
    text = shared['text']
    assert shared['title'] == 'Záznam spojení' and shared['name'] == 'le-train-go-connection-log.txt'
    assert text.splitlines()[0] == page.evaluate("APP + ' ' + VERSION + ', connection log'")
    assert 'phone: ' in text and re.search(r'^train 1 \(60337\): ', text, re.M)
    whats = [x.split(';')[2] for x in text.split('time;train;what;detail\n')[1].splitlines()]
    order = ['opened', 'connected', 'NO ANSWER', 'disconnected', 'connected', 'back', 'hidden', 'opened']
    assert [x for x in whats if x in order][:8] == order  # it may connect again meanwhile
    assert re.search(r'NO ANSWER;command 81 00, speed 40, wanted 0, start and braking 60, messages from the hub 0 since then and \d+ before, last \d+\.\d s ago$', text, re.M)
    assert text.count('firmware;1.7.37.1510') == 1 or 'firmware 1.7.37.1510' in text
    assert re.search(r'disconnected;MOVING, connected \d+ s, commands \d+, answer \d+ ms, longest \d+ ms, signal -55 dBm, battery 77 %$', text, re.M)
    assert 'Tajn' not in text and '01:02:03' not in text and 'device-' not in text


def test_diary_says_who_was_turned_off_and_looked_for(start):
    page = start(trains=3, remember=True)
    page.evaluate('fake.button(2)')
    page.evaluate('void powerOff(trains[2])')
    page.wait_for_function('trains[1].watch && trains[2].watch', timeout=6000)
    drive(page)
    silence(page)
    page.locator('input[type=range]').nth(0).fill('60')
    page.wait_for_function('trains[0].hung')
    assert [x.split(';')[1:] for x in diary(page, 'turned off')] == [['train 2', 'turned off', 'by its button'], ['train 3', 'turned off', 'by the app']]
    assert re.search(r', looking for train 2 and train 3$', diary(page, 'NO ANSWER')[0])
    assert not [x for x in diary(page, 'disconnected') if 'train 2' in x or 'train 3' in x]


def test_diary_tells_a_stuck_command_from_a_lost_connection(start):
    page = start(trains=2, remember=True)
    drive(page)
    silence(page)
    page.locator('input[type=range]').nth(0).fill('60')
    page.wait_for_timeout(800)
    page.evaluate('fake.signal(1, -60); fake.signal(1, -61)')  # the hub still talks
    drive(page, '30', train=1)  # and the other one answers
    page.wait_for_function('trains[0].hung')
    [row] = diary(page, 'NO ANSWER')
    assert re.search(r', messages from the hub 2 since then and \d+ before, last 1\.\d s ago, train 2 spoke \d+\.\d s ago and answered [01]\.\d s ago$', row), row


def test_diary_has_the_warnings_of_the_hub(start):
    page = start(trains=1, remember=True)
    page.wait_for_function("fake.log.filter((x) => x.m[0] === 3).map((x) => x.m.join()).join(' ') === '3,1,1 3,2,1 3,4,1'")
    assert diary(page, 'hub says') == []  # it says that it is all right
    page.evaluate("for (let i = 0; i < 5; i++) fake.alert(1, 1); fake.alert(1, 2, 0); fake.emit[1]([5, 0, 5, 0x81, 7]); fake.emit[1]([4, 0, 2, 0x31])")
    assert [x.split(';')[3] for x in diary(page, 'hub says')] == ['low voltage', 'error 7 of command 81', 'will disconnect']
    page.evaluate('fake.gone(trains[0])')
    assert re.search(r'low voltage 0\.\d s ago', diary(page, 'disconnected')[0])
    page.wait_for_function('trains[0].live', timeout=6000)
    assert page.evaluate('Object.keys(trains[0].alerts).length') == 0


def test_own_commands_heard_back_change_nothing(start):
    """Android sometimes hands over what the app has just written instead of what the hub says."""
    page = start(trains=1, remember=True)
    page.evaluate('fake.emit[1]([6, 0, 1, 6, 6, 77])')
    drive(page)
    state = "(({ connected, port, battery, signal, speed, inHub, firmware }) => [connected, port, battery, signal, speed, inHub, firmware])(trains[0])"
    before = page.evaluate(state)
    assert before[2] == 77
    heard = page.evaluate("() => { const own = fake.log.filter((x) => x.n === 1).map((x) => [x.m.length + 2, 0, ...x.m]); own.forEach((m) => fake.emit[1](m)); return own.map((m) => m.slice(2, 5).join()); }")
    assert '1,6,2' in heard and '1,5,2' in heard and '3,1,1' in heard, heard
    assert page.evaluate(state) == before and diary(page, 'hub says') == []
    page.evaluate('fake.emit[1]([6, 0, 1, 6, 6, 70])')
    assert page.evaluate('trains[0].measured') == 70


def test_hub_that_does_not_know_the_extra_questions_is_not_asked_again(start):
    page = start()
    page.evaluate("""() => { const pick = navigator.bluetooth.requestDevice; navigator.bluetooth.requestDevice = async () => { const d = await pick(), { connect } = d.gatt;
        d.gatt.connect = async () => { const s = await connect(), c = await (await s.getPrimaryService()).getCharacteristic(); if (!c.odd) { c.odd = true; const write = c.writeValueWithResponse;
            c.writeValueWithResponse = (d) => { if (d[2] !== 3) return write(d); window.asked = (window.asked || 0) + 1; return new Promise(() => {}); }; } return s; }; return d; }; }""")
    page.evaluate('void connectTrain(null)')
    page.wait_for_function('window.asked === 1')
    page.wait_for_function('trains[0].hung', timeout=5000)
    page.wait_for_function('trains[0].live && !trains[0].hung', timeout=6000)
    page.wait_for_timeout(500)
    assert page.evaluate('asked') == 1 and page.evaluate('trains[0].connected')
    page.evaluate("document.querySelectorAll('dialog[open]').forEach((d) => d.close())")


def test_diary_says_which_hubs_are_one_train(start):
    page = start(trains=3, remember=True)
    page.evaluate("setPicture(trains[0], 'expres')")
    couple(page)
    assert page.evaluate('devices().map(who)') == ['train 1 (60337, one train with train 2)', 'train 2 (one train with train 1)', 'train 3']


def test_diary_says_that_a_train_did_not_come_back(start):
    page = start(trains=1, remember=True)
    drive(page)
    silence(page)
    page.evaluate('fake.on[1] = false')
    page.locator('input[type=range]').fill('60')
    page.wait_for_function("localStorage.getItem('vlaky-diary').includes(';not back;after 1')", timeout=20000)
    assert page.locator('.again').is_enabled()
    [row] = diary(page, 'not back')
    assert re.search(r'after 1\d\.\d s, tried \d\d?x: Error out of range, link, \d+(-\d+)? ms, not heard$', row), row
    assert page.locator('#msg').text_content() == page.evaluate("T('notBack', { name: trains[0].name })")
    page.evaluate("fake.devices[1].gatt.connect = async () => { await new Promise((r) => setTimeout(r, 10)); throw new DOMException('Connection; attempt\\nfailed.', 'NetworkError'); }; fake.on[1] = true; 1")
    page.wait_for_function("localStorage.getItem('vlaky-diary').includes(';heard;')", timeout=5000)
    assert re.search(r'heard;-61 dBm, \d+\.\d s after it was lost$', diary(page, 'heard')[0])
    page.wait_for_function("Object.keys(trains[0].attempts).some((x) => x.startsWith('NetworkError'))")
    text = page.evaluate('diaryText()')
    assert re.search(r'^train 1: not connected, .*tried \d+x: NetworkError Connection attempt failed\., link, \d+(-\d+)? ms, heard \d+x, last -61 dBm \d\.\d s ago$', text, re.M), text


def returned(page):
    page.wait_for_function("localStorage.getItem('vlaky-diary').includes(';back;')", timeout=14000)
    [row] = diary(page, 'back')
    return float(re.search(r'after (\d+\.\d) s', row).group(1))


def test_phone_gets_time_to_let_the_old_connection_go(start):
    """As in the logs from real trains: the hub was heard 4.1 seconds after the last attempt, so attempts in a row kept the train away for 18 to 53 seconds."""
    page = start(trains=1, remember=True)
    drive(page)
    page.evaluate('fake.cling[1] = 4100')
    silence(page)
    page.locator('input[type=range]').fill('60')
    assert 6.5 <= returned(page) < 8.5
    assert re.search(r'tried 1x: NetworkError GATT Server is disconnected\., service, 25\d\d ms, heard 1x', diary(page, 'connected')[-1])


def test_connecting_by_hand_waits_until_the_phone_lets_go(start):
    page = start(trains=1, remember=True)
    page.evaluate("trains[0].stale = performance.now(); fake.cling[1] = 1500; fake.devices[1].gatt.disconnect()")
    page.wait_for_function('!trains[0].connected')
    page.evaluate('void connectTrain(trains[0])')
    page.wait_for_function('trains[0].live', timeout=6500)
    assert page.evaluate('trains[0].used') and diary(page, 'connecting failed') == []


def test_log_says_how_trains_start(start):
    page = start(trains=1, remember=True)
    assert '\nstart and braking: 60\n' in page.evaluate('diaryText()')
    page.evaluate("() => { const s = document.querySelector('#settings select[data-pref=ramp]'); s.value = 2; s.dispatchEvent(new Event('change')); }")
    assert diary(page, 'start and braking')[0].endswith(';;start and braking;at once') and '\nstart and braking: at once\n' in page.evaluate('diaryText()')


def test_train_heard_again_does_not_wait_for_a_stuck_attempt(start):
    """The phone may take the old connection for a new one and then looks for the service until the attempt is cancelled."""
    page = start(trains=1, remember=True)
    drive(page)
    page.evaluate('fake.jam[1] = 1')
    silence(page)
    page.locator('input[type=range]').fill('60')
    assert 2.5 <= returned(page) < 3.9
    assert diary(page, 'heard') and 'tried 1x: NetworkError GATT Server is disconnected., service, 2' in diary(page, 'connected')[-1]
    assert page.evaluate('[trains[0].live, trains[0].speed, trains[0].watch, auto]') == [True, 0, None, None]


@pytest.mark.parametrize('remember', [True, False])
def test_stuck_attempt_is_cancelled_even_when_the_hub_is_not_heard(start, remember):
    page = start(trains=1, remember=remember)
    drive(page)
    page.evaluate('fake.jam[1] = 1; fake.deaf = [1]')
    silence(page)
    page.locator('input[type=range]').fill('60')
    assert 8.7 <= returned(page) < 10.8
    assert page.evaluate('[trains[0].live, trains[0].watch, auto]') == [True, None, None]


def test_returning_train_is_connected_as_soon_as_it_is_heard(start):
    """Chrome may refuse a hub at once until the phone hears it."""
    page = start(trains=1, remember=True)
    drive(page)
    page.evaluate("""() => { fake.deaf = [1]; const { gatt } = trains[0].device, { connect } = gatt;
        gatt.connect = async () => { if (fake.deaf.length) throw new DOMException('Bluetooth Device is no longer in range.', 'NetworkError'); return connect(); };
        setTimeout(() => { fake.deaf = []; }, 5000); }""")
    silence(page)
    page.locator('input[type=range]').fill('60')
    returned(page)
    lost, heard, live = [float(re.search(r':(\d\d\.\d{3});', diary(page, x)[-1]).group(1)) for x in ('disconnected', 'heard', 'connected')]
    assert 1 < (heard - lost) % 60 < 4 and (live - heard) % 60 < 1


def test_diary_has_the_last_commands_before_the_silence(start):
    page = start(trains=1, remember=True)
    for speed in ('40', '50', '60'):
        drive(page, speed)
    silence(page)
    page.click('#stop')
    back(page)
    [row] = diary(page, 'before it')
    commands = row.split(';')[3].split(', ')
    assert len(commands) == 8 and all(re.match(r'([0-9a-f]{2} )+\d+\.\d s ago in \d+ ms$', x) for x in commands), row
    assert any(x.startswith('81 00 11 51 00 3c ') for x in commands), row


def test_connected_hub_chosen_instead_of_the_lost_one(start):
    page = start(trains=2, remember=True)
    page.evaluate("trains[0].name = 'Modrý'; render(trains[0])")
    page.evaluate('fake.button(2)')
    page.wait_for_function('!trains[1].connected')
    page.evaluate('trains[1].used = false; fake.pick = 1')
    page.evaluate('connectTrain(trains[1])')
    assert page.evaluate('trains.map((t) => t.connected)') == [True, False]
    assert 'Modrý' in page.locator('#msg').text_content() and page.locator('#msg').text_content() == page.evaluate("T('taken', { name: 'Modrý' })")
    assert re.search(r'train 1;chosen in the list;already connected, wanted train 2', diary(page, 'chosen')[0])
    page.evaluate('fake.on[2] = true; fake.pick = 2')
    page.wait_for_function('trains[1].live', timeout=6000)
    assert len(diary(page, 'chosen')) == 1


def test_diary_says_when_trains_are_joined_and_split(start):
    page = start(trains=2, remember=True)
    couple(page)
    page.evaluate('split(trains[0])')
    page.wait_for_function('trains.length === 2')
    assert [x.split(';')[2] for x in diary(page) if ';joined' in x or ';split' in x] == ['joined', 'split']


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
    page.click('#diaryfile')
    page.wait_for_function("document.querySelector('#ask[open]')")
    assert 'connection log' in page.evaluate('navigator.clipboard.readText()')
    page.click('#askyes')


def test_diary_goes_to_the_author_after_a_question(start, site):
    page = start(trains=1, remember=True)
    page.click('#gear')
    page.show('#diary')
    page.click('#diary')
    assert '90 dnů' in page.inner_text('#asktext')
    page.click('#askno')
    page.wait_for_timeout(200)
    assert site.server.logs == []
    page.click('#diary')
    page.click('#askyes')
    page.wait_for_function("document.querySelector('#asktext').textContent.includes('K7F3A')")
    [text] = site.server.logs
    assert text.startswith('Le Train Go ') and text.startswith(page.evaluate("APP + ' ' + VERSION + ', connection log\\n'")) and ';connected;' in text
    page.click('#askyes')
    # It stays in the app under its code, word for word, also the next time
    page.reload()
    page.click('#gear')
    page.show('#diary')
    assert page.locator('#senttitle').is_visible()
    [row] = page.locator('#sentlogs button').all()
    assert row.inner_text().startswith('K7F3A') and 'smaže se' in row.inner_text()
    row.click()
    assert 'K7F3A' in page.inner_text('#logtitle') and page.evaluate("$('logtext').textContent") == text
    page.click('#logbox .closer')
    # After 90 days it is gone from the counter, so also from here
    page.evaluate("localStorage.setItem(SENT, JSON.stringify(readSent().map((x) => ({ ...x, at: x.at - 91 * 864e5 })))); drawSent()")
    assert page.locator('#sentlogs button').count() == 0 and page.locator('#senttitle').is_hidden()


def test_sent_logs_show_the_time_and_can_be_deleted(start):
    page = start()
    page.evaluate("""() => { const at = new Date(2027, 0, 1, 18, 22).getTime(); Date.now = () => at + 36e5 * 3;
        saveSent([{ code: 'N4RBV', at: at + 36e5, text: 'c' }, { code: 'NT4SG', at, text: 'b' }, { code: '37BGY', at: at - 36e5, text: 'a' }]); drawSent(); }""")
    page.click('#gear')
    page.show('#diary')
    rows = page.locator('#sentlogs button')
    assert [re.search(r'\d+:\d\d', x).group() for x in rows.all_inner_texts()] == ['19:22', '18:22', '17:22']
    rows.nth(1).click()
    assert '18:22' in page.inner_text('#lognote')
    page.click('#logdrop')
    assert 'NT4SG' in page.inner_text('#asktitle') and '1. 4. 2027' in page.inner_text('#asktext')
    page.click('#askno')
    page.wait_for_timeout(200)
    assert page.locator('#logbox').is_visible() and rows.count() == 3
    page.click('#logdrop')
    page.click('#askyes')
    page.wait_for_selector('#logbox', state='hidden')
    assert [x[:5] for x in rows.all_inner_texts()] == ['N4RBV', '37BGY'] and page.evaluate('readSent().map((x) => x.text)') == ['c', 'a']
    page.click('#logsdrop')
    page.click('#askyes')
    page.wait_for_selector('#senttitle', state='hidden')
    assert page.evaluate('readSent()') == [] and page.locator('#logsdrop').is_hidden() and page.locator('#sentlogs button').count() == 0


def test_sent_logs_make_room_for_the_new_one(start):
    page = start()
    kept = page.evaluate('''() => {
      saveSent(Array.from({ length: 30 }, (_, i) => ({ code: 'AAAA' + 'ABCDEFGHJKLMNPQRSTUVWXYZ234567'[i], at: Date.now() - i, text: 'x'.repeat(400000) })));
      return readSent().map((x) => x.code);
    }''')
    assert kept[0] == 'AAAAA' and 1 <= len(kept) < 20


def test_diary_that_was_not_sent_says_so(start, site):
    page = start()
    site.server.answer = 503
    page.click('#gear')
    page.show('#diary')
    page.click('#diary')
    page.click('#askyes')
    page.wait_for_function("document.querySelector('#asktext').textContent.includes('soubor')")
    page.click('#askyes')
    assert page.locator('#sentlogs button').count() == 0
