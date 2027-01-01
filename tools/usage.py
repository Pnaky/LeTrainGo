"""Shows how the app is used, from the database of the counter (docs/development.md, "Counting").

python tools/usage.py          the last 30 days
python tools/usage.py 7        the last 7 days
python tools/usage.py logs     the connection logs people sent
python tools/usage.py K7F3A    one of them
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

COUNTER = pathlib.Path(__file__).resolve().parent.parent / 'counter'
# Heading and the counters under it.
PARTS = [('Opened', ['first', 'start']), ('First opened in', ['first country']), ('First opened on', ['first device']), ('Started on', ['start device']),
         ('Plays (only people who agreed)', ['play', 'play with go', 'play with lost', 'play in child mode', 'minutes', 'install']),
         ('Length in minutes', ['play length']), ('Trains connected', ['play trains']), ('Trains moving at once', ['play moving at once']),
         ('Highest speed', ['play top speed']), ('Pictures', ['picture']), ('Motors', ['motor']),
         ('Driving', ['go', 'back', 'light', 'lost', 'stop button', 'stop all', 'stop slider', 'stop station', 'stop stuck', 'stop hidden', 'stop off', 'stop tile', 'two locomotives', 'game controller']),
         ('Switches connected', ['play switches']), ('Switches', ['switch thrown']),
         ('End of play', ['end 10', 'end 20', 'end 30', 'end reached', 'end more']),
         ('Playing together', ['together started', 'guest joined']), ('Other phones in a play', ['play guests']),
         ('Connecting', ['connect', 'connect auto', 'connect cancelled', 'connect failed']),
         ('Connecting failed: error, step, trains already connected', ['connect failed at']),
         ('Plays with problems', ['play with connect failed', 'play never connected', 'play with hung', 'play with app error']),
         ('A hub stopped answering: trains connected', ['hung']),
         ('Errors: version, kind, line', ['app error']), ('Other problems', ['send failed', 'save failed']),
         ('Started from', ['play from']), ('Language', ['play language']), ('Version', ['play version'])]
NAMES = {'first': 'first time on a device', 'start': 'again', 'play': 'plays', 'play with go': 'plays with a moving train', 'play with lost': 'plays with a connection lost while moving',
         'play in child mode': 'plays in child mode', 'end 10': 'set to 10 minutes', 'end 20': 'set to 20 minutes', 'end 30': 'set to 30 minutes',
         'end reached': 'trains went to sleep', 'end more': 'five more minutes',
         'together started': 'invitations opened', 'guest joined': 'phones joined',
         'install': 'installed', 'go': 'departures', 'back': 'rides in reverse', 'light': 'light switched', 'lost': 'connection lost while moving',
         'stop tile': 'stopped by a DUPLO tile', 'two locomotives': 'two locomotives joined', 'game controller': 'game controller used', 'switch thrown': 'switches thrown',
         'connect': 'by hand', 'connect auto': 'automatic', 'connect cancelled': 'nothing chosen', 'connect failed': 'failed',
         'play with connect failed': 'a connection failed', 'play never connected': 'and no train was connected in that play', 'play with app error': 'an error of the app', 'play with hung': 'a hub stopped answering',
         'send failed': 'command not sent', 'save failed': 'settings not saved'}


def query(days):
    return f"SELECT what, detail, SUM(n) AS n FROM counts WHERE day > date('now', '-{days} days') GROUP BY what, detail ORDER BY n DESC"


def report(rows):
    lines = []
    for heading, counters in PARTS:
        found = [r for what in counters for r in rows if r['what'] == what]
        if found:
            lines += ['', heading]
            for r in found:
                name = NAMES.get(r['what'], r['what']) if r['what'] in NAMES or not r['detail'] else ''
                lines.append(f'  {" ".join(x for x in (name, r["detail"]) if x):<44}{r["n"]:>8}')
    return '\n'.join(lines).strip() or 'Nothing counted yet'


def ask(sql):
    npx = shutil.which('npx') or sys.exit('Install Node.js first')
    done = subprocess.run([npx, 'wrangler', 'd1', 'execute', 'letraingo', '--remote', '--json', '--command', sql],
                          cwd=COUNTER, capture_output=True, text=True, encoding='utf-8')
    if done.returncode:
        sys.exit(done.stderr or done.stdout)
    return json.loads(done.stdout)[0]['results']


LOGS = 'SELECT code, day, version, length(text) AS size FROM logs ORDER BY day DESC, rowid DESC'


def log(code):
    return f"SELECT text FROM logs WHERE code = '{code}'"


def main(args):
    what = args[0] if args else '30'
    if what == 'logs':
        print('\n'.join(f"{r['code']}  {r['day']}  {r['version']}  {r['size']} characters" for r in ask(LOGS)) or 'No logs')
    elif re.fullmatch('[A-Z2-9]{5}', what):
        found = ask(log(what))
        print(re.sub(r'[^\n\x20-\x7e\xa0-\uffff]', '', found[0]['text']) if found else 'There is no such log, they are deleted after 90 days')
    else:
        print(f'Last {int(what)} days\n\n' + report(ask(query(int(what)))))


if __name__ == '__main__':
    main(sys.argv[1:])
