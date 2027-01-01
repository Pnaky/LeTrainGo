"""counter/worker.mjs runs in Node.js, its SQL in SQLite, which is what the D1 database is made of."""
import json
import pathlib
import re
import sqlite3
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import usage  # noqa: E402

PHONE = 'Mozilla/5.0 (Linux; Android 15) Chrome/140 Mobile'
PLAY = {'version': '1.3.0', 'lang': 'cs', 'icon': True, 'minutes': 22, 'trains': 2, 'moving': 1, 'top': 60, 'kid': True, 'guests': 3, 'points': 2, 'counts': {'go': 14, 'switch thrown': 9, 'end 20': 1, 'guest joined': 4, 'lost': 1, 'connect failed NetworkError': 2},
        'motors': [2, 2], 'pictures': ['expres', 'photo']}
RUN = """
import worker from './counter/worker.mjs';
const out = [];
let SQL = null;
for (const { method = 'POST', headers = {}, body, broken, tired, path = '', rows: long = 0 } of JSON.parse(process.argv[1])) {
  const rows = [];
  const env = { DB: { prepare: (sql) => { SQL = sql; return { sql, bind: (...row) => path ? { sql, row } : row }; }, batch: async (list) => { if (broken) throw new Error('database is off'); rows.push(...list); } } };
  if (tired) env.LIMIT = { limit: async () => ({ success: false }) };
  const request = new Request('https://counter.example/' + path, { method, body: long ? body + 'x;y\\n'.repeat(long) : body });
  Object.defineProperty(request, 'headers', { value: new Headers(headers) }); // Node.js does not allow setting some of them
  Object.defineProperty(request, 'cf', { value: { country: 'CZ' } });
  const answer = await worker.fetch(request, env);
  out.push({ status: answer.status, text: await answer.text(), readable: answer.headers.get('access-control-allow-origin'), rows });
}
console.log(JSON.stringify({ SQL, out }));
"""


def run(*requests):
    done = subprocess.run(['node', '--input-type=module', '-e', RUN, json.dumps(requests)], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    return data['SQL'], data['out']


def send(body, agent=PHONE, **more):
    return {'headers': {'origin': 'https://letraingo.app', 'user-agent': agent}, 'body': body if isinstance(body, str) else json.dumps(body), **more}


def whats(answer):
    return [row[1:] for row in answer['rows']]


def test_openings():
    _, out = run(send({'opened': 'first'}), send({'opened': 'start'}, agent='iPhone Safari'), send({'opened': 'start'}, agent='Googlebot/2.1'), send({'opened': 'x'}))
    assert whats(out[0]) == [['first', '', 1], ['first country', 'CZ', 1], ['first device', 'android', 1]]
    assert whats(out[1]) == [['start', '', 1], ['start country', 'CZ', 1], ['start device', 'ios', 1]]
    assert [x['status'] for x in out] == [204, 204, 204, 400] and out[2]['rows'] == out[3]['rows'] == []


def test_summaries_are_added_up_and_shown():
    sql, out = run(send(PLAY), send({**PLAY, 'minutes': 3}))
    assert [x['status'] for x in out] == [204, 204]
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / 'counter/schema.sql').read_text(encoding='utf-8'))
    for answer in out:
        db.executemany(sql, answer['rows'])
    rows = [dict(r) for r in db.execute(usage.query(30))]
    got = {(r['what'], r['detail']): r['n'] for r in rows}
    assert got[('play', '')] == 2 and got[('go', '')] == 28 and got[('minutes', '')] == 25 and got[('motor', '2')] == 4 and got[('play length', '0-4')] == 1
    assert got[('connect failed', 'NetworkError')] == 4 and got[('play with lost', '')] == 2
    assert got[('play in child mode', '')] == 2 and got[('end 20', '')] == 2
    assert got[('play guests', '3')] == 2 and got[('guest joined', '')] == 8
    assert got[('play switches', '2')] == 2 and got[('switch thrown', '')] == 18
    text = usage.report(rows)
    assert re.search(r'switches thrown +18\n', text)
    assert re.search(r'departures +28\n', text) and re.search(r'expres +2\n', text) and re.search(r'set to 20 minutes +2\n', text) and usage.report([]) == 'Nothing counted yet'


def test_problems():
    counts = {'connect failed NetworkError link 3': 2, 'connect failed NetworkError address 0': 1, 'connect failed Error': 1, 'error TypeError 1234': 5, 'send failed NetworkError': 1, 'save failed': 1, 'hung 3': 2}
    _, out = run(send({**PLAY, 'version': '1.10.2', 'trains': 0, 'counts': counts}), send({**PLAY, 'counts': counts}), send({**PLAY, 'trains': 0, 'counts': {**counts, 'connect': 1}}),
                 send({**PLAY, 'counts': {'error <b> 1': 1, 'error TypeError secret': 1, 'send failed a b': 1, 'connect failed Error link x': 1, 'hung x': 1, 'hung 12': 1}}))
    known = {'hung', 'play with hung', 'connect failed', 'connect failed at', 'app error', 'send failed', 'save failed', 'play with connect failed', 'play with app error', 'play never connected'}
    problems = [[r for r in whats(x) if r[0] in known] for x in out]
    assert sorted(problems[0]) == sorted([['connect failed', 'NetworkError', 2], ['connect failed at', 'NetworkError link 3', 2], ['connect failed', 'NetworkError', 1], ['connect failed at', 'NetworkError address 0', 1],
                                          ['connect failed', 'Error', 1], ['app error', '1.10.2 TypeError 1234', 5], ['send failed', 'NetworkError', 1], ['save failed', '', 1], ['hung', '3', 2], ['play with hung', '', 1],
                                          ['play with connect failed', '', 1], ['play with app error', '', 1], ['play never connected', '', 1]])
    assert all(['play never connected', '', 1] not in p for p in problems[1:3]) and problems[3] == []
    text = usage.report([{'what': w, 'detail': d, 'n': n} for w, d, n in problems[0]])
    assert '1.10.2 TypeError 1234' in text and 'NetworkError link 3' in text and 'settings not saved' in text and 'a hub stopped answering' in text


def test_foreign_and_wrong_summaries():
    bad = {**PLAY, 'minutes': 1e9, 'kid': 'yes', 'guests': '2', 'points': '3', 'pictures': ['<b>', 'x' * 99], 'motors': ['a'], 'counts': {'go': 10**9, 'unknown': 5, 'back': -1, 'connect failed <x>': 1, 'light': 'a'}}
    _, out = run(send(bad), send('nonsense'), send('null'), send({**PLAY, 'version': 'x'}), send('x' * 5000), send(PLAY, headers={'origin': 'https://example.com'}),
                 {'method': 'GET'}, send(PLAY, broken=True), send(PLAY, tired=True))
    assert [x['status'] for x in out] == [204, 400, 400, 400, 413, 403, 405, 503, 429]
    rows = whats(out[0])
    assert ['go', '', 1000] in rows and ['minutes', '', 600] in rows
    assert not [r for r in rows if r[0] in ('picture', 'motor', 'unknown', 'back', 'connect failed', 'light', 'play in child mode', 'play guests', 'play switches')]
    assert all(x['rows'] == [] for x in out[1:])
    assert {x['readable'] for x in out} == {'https://letraingo.app'}  # the app needs to see whether to send again


def test_app_counter_and_report_know_the_same_things():
    app = (ROOT / 'site/play/index.html').read_text(encoding='utf-8')
    worker = (ROOT / 'counter/worker.mjs').read_text(encoding='utf-8')
    known = set(re.findall(r"'([^']+)'", re.search(r'const COUNTS = new Set\(\[(.*?)\]\)', worker, re.S)[1]))
    counted = {x for call in re.findall(r'count\(([^;]*?)\);', app) for x in re.findall(r"'([^']+)'", call)} - {'NotFoundError', 'hung ', 'stop ', 'connect failed ', 'send failed ', 'end ', ' '}
    ends = {'end ' + x for x in re.search(r"\$\('ends'\)\.replaceChildren\(\.\.\.\[0, ([\d, ]+)\]", app)[1].split(', ')}
    reasons = {'stop ' + x for x in re.findall(r"(?:halt\(\w+, |stopAll\(|why = )'(\w+)'", app)}
    assert counted | reasons | ends == known
    assert known <= {x for _, group in usage.PARTS for x in group}


def test_connection_log_is_kept_under_a_code_and_deleted_after_90_days():
    text = 'Le Train Go 1.11.7, connection log\nphone: Pixel\n'
    _, out = run(send(text, path='log', rows=30000), send('hello', path='log'), send(text, path='log', rows=80000), send(text, path='log', broken=True), send(text, path='log', tired=True), send(text, rows=30000))
    assert [x['status'] for x in out] == [200, 400, 413, 503, 429, 413]
    assert re.fullmatch('[A-Z2-9]{5}', out[0]['text']) and out[0]['readable'] == 'https://letraingo.app'
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / 'counter' / 'schema.sql').read_text(encoding='utf-8'))
    for age in (0, 89, 91):
        db.execute("INSERT INTO logs VALUES (?, date('now', ?), '1.11.7', 'old')", (f'OLD{age:02}', f'-{age} days'))
    for step in out[0]['rows']:
        db.execute(step['sql'], step.get('row', []))
    left = [dict(r) for r in db.execute(usage.LOGS)]
    assert {r['code'] for r in left} == {out[0]['text'], 'OLD00', 'OLD89'}
    assert db.execute(usage.log(out[0]['text'])).fetchone()['text'] == text + 'x;y\n' * 30000
    db.executemany("INSERT INTO logs VALUES (?, date('now'), '1', 'x')", [(f'N{i}',) for i in range(400)])
    for step in out[0]['rows'][1:]:
        db.execute(step['sql'])
    assert db.execute('SELECT count(*) FROM logs').fetchone()[0] == 300
