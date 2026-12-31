"""Playing together: the app with a stand-in for together/worker.mjs, and the worker itself in Node.js."""
import json
import pathlib
import subprocess

import pytest

from test_menus import FAINT

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRIVER, FIREFIGHTER = 0, 1


class Relay:
    """Passes messages like together/worker.mjs, so that the phones in a test need no server."""

    def __init__(self):
        self.games = {}  # code → {key, host, guests: {id: socket}, removed}
        self.silent = set()  # guests without signal
        self.busy = False  # too many connections from one address

    def join(self, page):
        page.route_web_socket('**/*?*', self.connect)
        return page

    def connect(self, ws):
        code, query = ws.url.rsplit('/', 1)[1].split('?')
        kind, key = query.split('=')
        if self.busy:
            return ws.close(code=4006)
        game = self.games.get(code)
        send = lambda socket, data: socket.send(json.dumps(data))
        if kind == 'host':
            if game and game['key'] != key:
                return ws.close(code=4003)
            game = self.games.setdefault(code, {'key': key, 'guests': {}, 'removed': set()})
            game['host'] = ws
            send(ws, {'on': list(game['guests'])})
        else:
            me = 'id-' + key[:8]
            if not game or me in game['removed']:
                return ws.close(code=4004 if game else 4001)
            game['guests'][me] = ws
            send(ws, {'host': True})
            send(game['host'], {'in': me})

        def heard(text):
            if text == 'ping':
                return ws.send('pong')
            if kind == 'me':
                return send(game['host'], {'from': me, 'text': text})
            order = json.loads(text)
            if 'to' in order:
                send(game['guests'][order['to']], order['say'])
            elif 'all' in order:
                for guest in game['guests'].values():
                    send(guest, order['all'])
            elif 'who' in order:
                send(ws, {'on': [x for x in game['guests'] if x not in self.silent]})
            elif 'remove' in order:
                game['removed'].add(order['remove'])
                game['guests'].pop(order['remove']).close(code=4004)
            elif 'over' in order:
                self.games.pop(code)
                for guest in game['guests'].values():
                    guest.close(code=4005)
        ws.on_message(heard)


@pytest.fixture
def play(start, site):
    """play(trains, guests) → the phone with the trains and the phones that joined, each with its own avatar."""
    relay = Relay()

    def run(trains=2, guests=1, size=(384, 692), lang='cs-CZ'):
        host = relay.join(start(trains=trains, size=size, lang=lang))
        open_family(host)
        phones = []
        for avatar in range(guests):
            phone = relay.join(start(size=size, lang=lang))
            phone.goto(site.url + '#' + host.inner_text('#fcode').replace(' ', ''))
            phone.locator('.avatars button').nth(avatar).click()
            phone.wait_for_selector('.gtrains')
            phones.append(phone)
        host.wait_for_function(f"document.querySelectorAll('.man').length === {guests + 1}")
        host.click('#family .closer')
        return [host, *phones]
    run.relay = relay
    return run


def open_family(host):
    host.click('#play')
    host.click('#together')
    host.wait_for_function("document.getElementById('fcode').textContent.length === 7")


def choose(phone, *numbers):
    """The child taps the trains and starts."""
    for n in numbers:
        train = phone.locator('.gtrains button').nth(n)
        before = train.get_attribute('aria-pressed')
        train.click()
        phone.wait_for_function("([n, before]) => document.querySelectorAll('.gtrains button')[n].getAttribute('aria-pressed') !== before", arg=[n, before])
    phone.click('#gready')


def take(phone, n):
    choose(phone, n)
    phone.wait_for_selector('#gfwd')


def row(host, n):
    """Opens the row of the n-th person in the window, 0 is the phone with the trains."""
    host.evaluate("document.getElementById('family').open || openFamily()")
    host.locator('.mhead').nth(n).click()
    return host.locator('.man').nth(n)


def grown_up(host, phone, n=1):
    row(host, n).locator('.segs button').nth(1).click()
    host.click('#family .closer')
    phone.wait_for_function("self() && self().adult")


def speeds(host):
    return host.evaluate('trains.map((t) => t.speed)')


def test_children_drive_their_trains_from_other_phones(play):
    host, ann, ben = play(guests=2)
    take(ann, 0)
    ben.wait_for_function("document.querySelector('.gtrains button').disabled")  # taken
    take(ben, 1)
    ann.click('#gfwd')
    ann.click('#gfwd')
    ben.click('#gback')
    host.wait_for_function("trains[0].speed === 45 && trains[1].speed === -30")
    host.wait_for_function("fake.log.some((x) => x.n === 1 && x.power === 45)")
    assert host.locator('.card').nth(0).locator('.who').get_attribute('aria-label') == 'Řídí Strojvedoucí, změnit'
    host.locator('input[type=range]').nth(0).fill('60')  # an adult may help
    ann.wait_for_function("document.querySelector('#guest .pips').dataset.n === '3' && document.getElementById('gfwd').disabled")
    ann.click('#ghalt')
    host.wait_for_function("trains[0].speed === 0 && trains[1].speed === -30")
    ben.click('#gswap')
    ben.locator('.gtrains button').nth(1).click()
    host.wait_for_function("trains[1].speed === 0 && !trains[1].by")
    ben.wait_for_function("document.getElementById('gready').disabled")


def test_playing_together_is_counted_on_the_phone_with_the_trains(play, site):
    host, ann, ben = play(guests=2)
    site.server.received.clear()
    for phone in (host, ann, ben):
        phone.evaluate("setHelp(true)")
    host.evaluate("endGame()")
    host.evaluate("play = newPlay()")
    open_family(host)
    code = host.inner_text('#fcode').replace(' ', '')
    for n, phone in enumerate((ann, ben)):
        phone.goto(site.url + '?again#' + code)
        phone.locator('.avatars button').nth(n).click()
        phone.wait_for_selector('.gtrains')
    host.wait_for_function("play.guests === 2")
    ben.reload()  # the same phone again, not another one
    ben.wait_for_selector('.gtrains')
    host.click('#family .closer')
    host.evaluate("openFamily()")  # the game goes on, not a new one
    host.click('#family .closer')
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function("trains[0].speed > 0 && !!trains[0].ride")
    hide = "Object.defineProperty(document, 'hidden', { value: true, configurable: true }), document.dispatchEvent(new Event('visibilitychange')), delete document.hidden"
    for phone in (ann, ben, host):
        phone.evaluate(hide)
    host.wait_for_timeout(500)
    [sent] = [json.loads(x) for x in site.server.received]  # the other phones send nothing
    assert sent['guests'] == 2 and sent['kid'] is False
    assert sent['counts'] == {'together started': 1, 'guest joined': 2, 'go': 1, 'stop hidden': 1}


def test_a_child_drives_more_trains(play):
    host, ann = play(trains=4)
    choose(ann, 0, 2)
    ann.wait_for_function("document.querySelectorAll('.card').length === 2")
    assert ann.locator('.card input[type=range]:visible').count() == 0 and ann.locator('#play:visible, #gear:visible, #add:visible, #lock:visible').count() == 0
    ann.locator('.card').nth(0).locator('.fwd').click()
    ann.locator('.card').nth(1).locator('.back').click()
    host.wait_for_function("trains[0].speed === 30 && trains[2].speed === -30")
    host.locator('.fwd').nth(1).click()
    host.wait_for_function("trains[1].speed > 0")
    ann.click('#stop')  # its own ones only
    host.wait_for_function("trains[0].speed === 0 && trains[2].speed === 0")
    assert speeds(host)[1] > 0 and not host.evaluate('paused')
    ann.click('#mine')
    choose(ann, 0)
    ann.wait_for_function("document.getElementById('gtname')?.textContent === 'Vlak 3'")  # the only one left is large
    assert host.evaluate('trains.map((t) => !!t.by)') == [False, False, True, False]
    assert ann.evaluate("localStorage.getItem('vlaky')") in (None, '[]')


def test_an_adult_on_another_phone_has_the_usual_controls(play):
    host, ann, ben = play(guests=2, trains=3)
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    grown_up(host, ben, 2)
    ben.wait_for_function("document.querySelector('.gtrains button').disabled")  # an adult cannot take the train of a child either
    choose(ben, 1)
    ben.wait_for_selector('.card input[type=range]')
    assert ben.locator('.card').count() == 1 and ben.locator('#play:visible, #gear:visible, #add:visible, #lock:visible').count() == 0
    ben.locator('input[type=range]').fill('70')
    host.wait_for_function('trains[1].speed === 70')
    ben.locator('.wait').click()
    host.wait_for_function('trains[1].station !== null')
    ben.wait_for_function('trains[0].station !== null')
    ben.click('#stop')  # all, not only its own
    host.wait_for_function('trains.every((t) => t.speed === 0) && paused')
    ann.wait_for_selector('#gover:not([hidden])')
    ben.wait_for_function("document.getElementById('stop').textContent === T('resume')")
    assert ben.locator('#gover').is_hidden()
    assert host.inner_text('#stop') == 'ZASE JEZDIT'
    ben.click('#stop')
    ann.wait_for_selector('#gover', state='hidden')
    assert host.inner_text('#stop') == 'ZASTAVIT VŠE'
    ben.locator('.badge').click()
    assert ben.locator('dialog[open]').count() == 0  # nothing to edit there
    row(host, 2).locator('.segs button').nth(0).click()
    ben.wait_for_selector('#gfwd')  # a child again, with the same train
    assert host.evaluate('trains.map((t) => !!t.by)') == [True, True, False]


def test_a_light_switched_by_an_adult_on_another_phone(play):
    host, ann = play()
    host.evaluate('trains[0].lightPort = 1; render(trains[0]); tellGuests()')
    grown_up(host, ann)
    choose(ann, 0)
    ann.locator('.lamp').click()
    host.wait_for_function('trains[0].light > 0')
    ann.wait_for_function('trains[0].light > 0')


def test_only_the_phone_with_the_trains_takes_a_train_from_somebody(play):
    host, ann, ben = play(guests=2, trains=4)
    take(ann, 0)
    row(host, 0).locator('.mtrains button').nth(1).click()  # kept for this phone
    host.click('#family .closer')
    host.locator('.fwd').nth(2).click()  # running from this phone
    ben.wait_for_function("[...document.querySelectorAll('.gtrains button')].map((b) => +b.disabled).join() === '1,1,1,0'")
    grown_up(host, ben, 2)
    for n in range(3):
        ben.evaluate("(no) => guest.link.send({ do: 'take', no })", host.evaluate(f'trains[{n}].no'))
        ben.evaluate("(no) => guest.link.send({ do: 'give', no })", host.evaluate(f'trains[{n}].no'))
        ben.evaluate("(no) => guest.link.send({ do: 'go', no, speed: 50 })", host.evaluate(f'trains[{n}].no'))
    host.wait_for_timeout(200)
    assert host.evaluate('trains.map((t) => t.by && (t.by === ME ? ME : game.people.get(t.by).avatar))') == [DRIVER, 'me', None, None]
    assert speeds(host)[:2] == [0, 0] and speeds(host)[2] not in (0, 50)
    host.locator('.halt').nth(2).click()
    ben.wait_for_function("!document.querySelectorAll('.gtrains button')[2].disabled")  # free again
    row(host, 2).locator('.mtrains button').nth(0).click()
    ben.wait_for_selector('.card')  # given by the phone with the trains
    ann.wait_for_selector('.gtrains')


def test_a_child_cannot_do_what_an_adult_can(play):
    host, ann = play()
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    for wish in ({'do': 'stop all'}, {'do': 'resume'}, {'do': 'go', 'no': 'other', 'speed': 50}, {'do': 'station'}, {'do': 'light', 'light': 100}, {'do': 'join', 'avatar': 3, 'adult': True}, {'do': 'adult', 'adult': True}):
        ann.evaluate("([x, own, other]) => guest.link.send({ ...x, no: x.no ? other : own })", [wish, host.evaluate('trains[0].no'), host.evaluate('trains[1].no')])
    host.wait_for_timeout(200)
    assert speeds(host) == [30, 0] and host.evaluate('[paused, trains[0].station, trains[0].light, [...game.people.values()].map((p) => p.adult)]') == [False, None, 0, [False]]


def test_an_adult_gives_trains_and_removes_a_phone(play):
    host, ann, ben = play(guests=2)
    host.click('#play')
    host.click('#together')
    host.locator('.mhead').nth(1).click()
    host.locator('.mtrains button').nth(1).click()
    ann.wait_for_function("document.getElementById('gtname')?.textContent === 'Vlak 2'")
    ann.click('#gfwd')
    host.wait_for_function('trains[1].speed === 30')
    host.locator('.mhead').nth(2).click()
    assert host.locator('.mtrains button').nth(1).get_attribute('aria-label') == 'Vlak 2 (má Strojvedoucí)'
    host.locator('.mtrains button').nth(1).click()
    ben.wait_for_selector('#gfwd')
    ann.wait_for_selector('.gtrains')
    assert speeds(host) == [0, 30]  # it goes on, only somebody else drives it
    host.locator('.mout').click()
    host.click('#askno')
    assert host.locator('.man').count() == 3 and host.locator('#family').is_visible()
    host.locator('.mout').click()
    assert 'Hasič' in host.inner_text('#asktext') and not host.inner_text('#asktext').endswith(host.evaluate("T('outOwn')"))
    host.click('#askyes')
    ben.wait_for_selector('#gform')
    assert ben.inner_text('#gnote') == 'Telefon s vlaky vás ze hry odebral.'
    assert speeds(host) == [0, 30] and host.locator('.man').count() == 2


def test_after_stopping_all_the_children_wait_for_an_adult(play):
    host, ann = play()
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    host.click('#stop')
    ann.wait_for_selector('#gover:not([hidden])')
    assert speeds(host) == [0, 0] and host.inner_text('#stop') == 'ZASE JEZDIT'
    ann.evaluate("guest.link.send({ do: 'go', speed: 30, no: 1, n: 50 })")
    host.wait_for_timeout(200)
    assert speeds(host) == [0, 0]
    host.locator('.fwd').nth(1).click()  # the button has to stop again what an adult set off
    assert host.inner_text('#stop') == 'ZASTAVIT VŠE'
    host.click('#stop')
    assert speeds(host) == [0, 0] and host.inner_text('#stop') == 'ZASE JEZDIT'
    host.click('#stop')
    ann.wait_for_selector('#gover', state='hidden')
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    host.locator('.who').first.click()
    host.locator('#allow').click()
    host.click('#family .closer')
    host.click('#stop')
    assert host.inner_text('#stop') == 'ZASTAVIT VŠE'  # switched off: everybody may drive again at once
    ann.wait_for_function("document.querySelector('#guest .pips').dataset.n === '0'")
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')


def test_a_phone_without_signal_leaves_its_train_running(play):
    host, ann = play()
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    play.relay.silent.update(next(iter(play.relay.games.values()))['guests'])
    host.wait_for_function("document.getElementById('msg').textContent === 'Strojvedoucí: telefon neodpovídá, vlak jede dál'", timeout=8000)
    assert speeds(host) == [30, 0] and host.locator('.who.silent').count() == 1
    play.relay.silent.clear()
    ann.reload()  # the same child with the same train
    ann.wait_for_selector('#gfwd')
    host.wait_for_function("!document.querySelector('.who.silent')")
    ann.click('#ghalt')
    host.wait_for_function('trains[0].speed === 0')


def test_the_game_goes_on_after_the_app_is_loaded_again_and_ends_for_all(play):
    host, ann = play()
    take(ann, 0)
    code = host.evaluate('game.code')
    host.reload()
    host.wait_for_function('game && game.on')
    assert host.evaluate('game.code') == code and host.evaluate('trains.map((t) => !!t.by)') == [True, False]
    ann.wait_for_function("document.getElementById('gtname').textContent === 'Vlak 1 · není připojený'")
    host.evaluate('openFamily()')
    host.click('#gameover')
    host.click('#askno')
    assert host.evaluate('game.people.size') == 1 and host.locator('#family').is_visible()
    host.click('#gameover')
    host.click('#askyes')
    ann.wait_for_selector('#gform')
    assert ann.inner_text('#gnote') == 'Společná hra skončila.'
    host.reload()
    host.wait_for_timeout(200)
    assert host.evaluate('game') is None


def test_a_game_nobody_joined_ends_with_its_window(play):
    host, = play(guests=0)
    host.wait_for_function('game === null')
    host.wait_for_timeout(50)
    assert play.relay.games == {}


def test_the_game_waits_when_the_server_is_busy(play):
    host, ann = play()
    take(ann, 0)
    host.clock.install()
    play.relay.busy = True
    host.evaluate("game.link.stop(); connectGame()")
    host.wait_for_function('game && !game.on')
    host.clock.run_for(3000)
    assert host.evaluate('game.people.size') == 1 and host.evaluate('!!trains[0].by')
    play.relay.busy = False
    host.clock.run_for(12000)
    host.wait_for_function('game.on')


def test_wrong_messages_are_ignored(play):
    host, ann = play()
    take(ann, 0)
    for wish in ({'do': 'go', 'speed': 99}, {'do': 'go', 'speed': 'x'}, {'do': 'go'}, {'do': 'take', 'no': 77}, {'do': 'join', 'avatar': 'length'}, {'do': 'join', 'avatar': 50}, [], 5, None):
        ann.evaluate('([x, no]) => guest.link.send(x && x.do ? { no, ...x } : x)', [wish, host.evaluate('trains[0].no')])
    host.wait_for_function('trains[0].speed === 60')  # the most a child can set
    host.evaluate("game.link && fromServer({ from: 'stranger', text: '{\"do\":\"go\",\"no\":1,\"speed\":45}' }); fromServer({ from: 'stranger', text: 'x' })")
    assert host.evaluate('game.people.size') == 1


def test_a_phone_without_bluetooth_can_join_with_a_code(play, start, site):
    host, _ = play()
    phone = play.relay.join(start(guide=True))
    phone.add_init_script('delete Navigator.prototype.bluetooth; delete navigator.bluetooth;')
    phone.reload()
    phone.click('#gnext')
    phone.click('[data-act=join]')
    phone.fill('#gcode', '000 000')
    phone.click('#gform button')
    phone.wait_for_selector('#gnote.bad')
    code = host.evaluate('game.code')
    phone.fill('#gcode', code[:3] + ' ' + code[3:])
    phone.click('#gform button')
    phone.wait_for_selector('.avatars')
    assert phone.locator('.avatars button').nth(DRIVER).is_disabled() and phone.locator('.avatars button').nth(FIREFIGHTER).is_enabled()


@pytest.mark.parametrize('lang', ['cs', 'de', 'en', 'es', 'fr', 'hu', 'pl', 'pt'])
def test_playing_together_fits_a_small_phone(play, lang):
    host, ann, _ = play(guests=2, size=(360, 600), lang=lang)
    fits = """(box) => { const d = document.querySelector(box); return d.scrollHeight <= d.clientHeight + 1 && document.documentElement.scrollWidth <= innerWidth &&
      [...d.querySelectorAll('button:not([hidden]),h2')].every((b) => { const r = b.getBoundingClientRect(); return !b.offsetWidth || (b.scrollWidth <= b.clientWidth + 1 && r.bottom <= innerHeight + 1); }); }"""
    assert ann.evaluate(fits, '#guest')
    host.click('#play')
    assert host.evaluate(fits, '#playbox')
    host.click('#together')
    for n in (0, 1, 2):
        host.locator('.mhead').nth(n).click()
        assert host.evaluate(fits, '#family'), host.evaluate("[document.getElementById('family').scrollHeight, document.getElementById('family').clientHeight]")
    host.click('#family .closer')
    take(ann, 0)
    assert ann.evaluate(fits, '#guest')
    host.click('#stop')
    ann.wait_for_selector('#gover:not([hidden])')
    assert ann.evaluate(fits, '#gover') and host.evaluate("document.getElementById('stop').scrollWidth <= innerWidth")
    ann.evaluate("location.hash = 'join'")
    ann.wait_for_selector('#gform')
    assert ann.evaluate(fits, '#guest')


@pytest.mark.parametrize('size', [(384, 692), (375, 560), (692, 384), (768, 1024), (1280, 800)])
def test_the_screen_of_a_child_fits(play, size):
    host, ann = play(trains=6, size=size)
    fits = "() => { const e = document.scrollingElement; return e.scrollHeight <= innerHeight + 1 && e.scrollWidth <= innerWidth && [...document.querySelectorAll('#gmain button')].every((b) => b.getBoundingClientRect().bottom <= innerHeight && b.scrollHeight <= b.clientHeight + 1); }"
    assert ann.evaluate(fits)
    choose(ann, 0, 1)
    ann.wait_for_function("document.querySelectorAll('.card').length === 2")
    assert ann.evaluate(fits)
    ann.click('#mine')
    choose(ann, 0, 1, 5)
    ann.wait_for_selector('#gfwd')
    assert ann.evaluate(fits)
    assert ann.evaluate("Math.min(...[...document.querySelectorAll('.ggo button')].map((b) => Math.min(b.offsetWidth, b.offsetHeight)))") >= 80
    host.wait_for_selector('.who:not([hidden])')
    assert host.evaluate("""() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.who:not([hidden])')), w = c.querySelector('.who').getBoundingClientRect(), text = document.createRange(); text.selectNodeContents(c.querySelector('.name')); const n = text.getBoundingClientRect();
      return w.right <= n.left + 1 || w.left >= n.right - 1 || w.bottom <= n.top + 1 || w.top >= n.bottom - 1; }"""), 'the face covers the name'


def test_qr_codes(start):
    """Compared with codes made by segno. Full ones, because segno fills the rest of a shorter one in its own way."""
    known = json.loads((ROOT / 'tests' / 'qr.json').read_text())
    page = start()
    for text, rows in known.items():
        assert page.evaluate("""(text) => { const rows = Array.from({ length: 29 }, () => Array(29).fill('0')); for (const [, x, y] of qr(text).matchAll(/M(\\d+) (\\d+)/g)) rows[y][x] = '1'; return rows.map((r) => r.join('')); }""", text) == rows
    assert page.evaluate("qr('x'.repeat(43))") == ''


# The worker with stand-ins for what Cloudflare gives it
WORKER = """
import worker, { Game } from './together/worker.mjs';
const log = {};
class Socket {
  constructor(name) { this.name = name; this.readyState = 1; }
  accept() {}
  send(text) { if (this.readyState === 1) log[this.name].push(JSON.parse(text)); }
  close(code) { if (this.readyState !== 1) return; this.readyState = 3; log[this.name].push(code ?? 'closed'); if (this.game && !code) this.game.webSocketClose(this); }
  serializeAttachment(x) { this.kept = x; }
  deserializeAttachment() { return this.kept; }
}
let name = '';
globalThis.WebSocketPair = class { constructor() { this[0] = {}; this[1] = sockets[name] = new Socket(name); } };
globalThis.WebSocketRequestResponsePair = class {};
globalThis.Response = class { constructor(body, options) { Object.assign(this, options); } };
const sockets = {}, games = {};
let alarm = null, asked = new Map();
function room(code) {
  const kept = new Map(), open = [];
  return new Game({
    storage: { get: async (k) => kept.get(k), put: async (k, v) => void kept.set(k, v), deleteAll: async () => kept.clear(), setAlarm: async (t) => { alarm = t - Date.now(); }, deleteAlarm: async () => { alarm = null; } },
    setWebSocketAutoResponse() {}, getWebSocketAutoResponseTimestamp: (s) => asked.get(s.name) || null,
    acceptWebSocket(s, tags) { s.tags = tags; s.game = games[code]; open.push(s); }, getTags: (s) => s.tags, getWebSockets: (tag) => open.filter((s) => !tag || s.tags.includes(tag))
  });
}
const env = { GAMES: { idFromName: (x) => x, get: (code) => (games[code] ||= room(code)) } };
async function connect(as, path, origin = 'https://letraingo.app', more = {}) {
  name = as; log[as] = [];
  const answer = await worker.fetch(new Request('https://together.example/' + path, { headers: { upgrade: 'websocket', 'x-origin': origin } }), { ...env, ...more });
  if (answer.status !== 101) log[as].push('status ' + answer.status);
  return sockets[as];
}
const get = Headers.prototype.get; // Node.js does not let a script set these two
Headers.prototype.get = function (k) { return k === 'origin' ? get.call(this, 'x-origin') : k === 'upgrade' ? 'websocket' : get.call(this, k); };
const say = (as, x) => games['482164'].webSocketMessage(sockets[as], typeof x === 'string' ? x : JSON.stringify(x));
const KEY = 'k'.repeat(30), A = 'a'.repeat(30), B = 'b'.repeat(30);
%s
console.log(JSON.stringify(log));
"""


def worker(script):
    done = subprocess.run(['node', '--input-type=module', '-e', WORKER % script], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_worker_lets_in_only_who_belongs_there():
    log = worker("""
    await connect('early', '482164?me=' + A); await connect('elsewhere', '482164?host=' + KEY, 'https://evil.example'); await connect('short', '48?me=' + A); await connect('nokey', '482164?me=x');
    await connect('guessing', '482164?me=' + A, undefined, { LIMIT: { limit: async () => ({ success: false }) } });
    await connect('host', '482164?host=' + KEY); await connect('thief', '482164?host=' + B);
    for (let i = 0; i < 9; i++) await connect('g' + i, '482164?me=' + String(i).repeat(30));
    await connect('again', '482164?me=' + '0'.repeat(30));
    """)
    assert log['early'] == [4001] and log['elsewhere'] == ['status 403'] and log['short'] == ['status 404'] and log['nokey'] == ['status 400'] and log['guessing'] == [4006]
    assert log['thief'] == [4003] and log['g7'] == [{'host': True}] and log['g8'] == [4002]
    assert log['g0'] == [{'host': True}, 4007] and log['again'] == [{'host': True}]  # the same phone came back
    ids = [x['in'] for x in log['host'] if 'in' in x]
    assert len(set(ids)) == 8 and not any('0' * 30 in x for x in ids)


def test_worker_passes_messages():
    log = worker("""
    await connect('host', '482164?host=' + KEY); await connect('a', '482164?me=' + A); await connect('b', '482164?me=' + B);
    const [a, b] = log.host.slice(1).map((x) => x.in);
    await say('a', '{"do":"x"}'); await say('host', { all: 1 }); await say('host', { to: b, say: 2 }); await say('host', 'nonsense');
    sockets.a.kept = Date.now() - 60000; await say('host', { who: true });
    for (let i = 0; i < 100; i++) await say('b', 'm');
    await say('a', 'x'.repeat(301));
    await say('host', { remove: b }); await connect('b2', '482164?me=' + B);
    log.order = [a, b];
    """)
    a, b = log['order']
    assert log['host'][3:5] == [{'from': a, 'text': '{"do":"x"}'}, {'on': [b]}]
    assert 40 <= sum(x == {'from': b, 'text': 'm'} for x in log['host']) <= 80  # at most 40 a second
    assert log['a'] == [{'host': True}, 1, 1009] and log['b'] == [{'host': True}, 1, 2, 4004] and log['b2'] == [4004]


def test_worker_keeps_a_game_while_its_phone_is_away_and_then_forgets_it():
    log = worker("""
    await connect('host', '482164?host=' + KEY); await connect('a', '482164?me=' + A);
    sockets.host.close(); await new Promise((r) => setTimeout(r, 20)); log.alarm = Math.round(alarm / 3600000);
    await connect('host2', '482164?host=' + KEY); sockets.host2.close(); await new Promise((r) => setTimeout(r, 20));
    await games['482164'].alarm(); await connect('late', '482164?me=' + A);
    await connect('host3', '482164?host=' + B); await say('host3', { over: true }); await connect('later', '482164?me=' + A);
    """)
    assert log['alarm'] == 2 and log['a'] == [{'host': True}, {'host': False}, {'host': True}, {'host': False}, 4005]
    assert log['late'] == [4001] and log['host3'][-1] == 4005 and log['later'] == [4001]


def test_light_mode_on_the_phones_that_joined(play):
    host, ann = play()
    bad = {}
    look = lambda name, page: bad.update({name: page.evaluate(FAINT)})
    for page in (host, ann):
        page.evaluate("prefs.theme = 'light'; showTheme('light')")
    look('trains', ann)
    host.evaluate("openFamily()")
    host.locator('.mhead').nth(1).click()
    look('window', host)
    host.click('#family .closer')
    take(ann, 0)
    ann.click('#gfwd')
    host.wait_for_function('trains[0].speed === 30')
    look('driving', ann)
    look('host', host)
    grown_up(host, ann)
    look('adult', ann)
    assert not {k: v for k, v in bad.items() if v}
