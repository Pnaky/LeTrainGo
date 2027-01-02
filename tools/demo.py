"""The phone and the two trains in the first picture of the home page. tools/languages.py runs it.

The phone holds the app itself with pretended hubs, so it always looks and works like the app. Both files
are made from site/play/index.html and are not in the repository.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / 'site/play/index.html'
PARTS = ROOT / 'tools/demo'
FACES = 8  # people behind the windows of the first train


def phone():
    """The app with two trains that connect by themselves. It runs in a closed frame, see phone() in site/viaduct.js."""
    page = APP.read_text(encoding='utf-8')
    version = re.search(r"const VERSION = '([^']+)'", page)[1]
    news = ','.join(re.findall(r"\bid: '([^']+)'", page[page.index('const NEWS = ['):page.index('const NEWS_SEEN')]))
    head = (PARTS / 'head.js').read_text(encoding='utf-8').replace('__VERSION__', version).replace('__NEWS__', news)
    hubs = (ROOT / 'tests/fake_hub.js').read_text(encoding='utf-8').replace('__REMEMBER__', 'true').replace('6, 6, 77]', '6, 6, n === 1 ? 82 : 77]')  # two different batteries
    page = re.sub(r'<(meta (name="description"|property="og:)|link rel="(canonical|manifest)")[^>]*>\n?', '', page)
    page = page.replace('"icon.png"', '"/play/icon.png"')
    page = page.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<meta name="robots" content="noindex">\n<script>{head}{hubs}</script>', 1)
    at = page.rindex('</body>') if '</body>' in page else len(page)
    return page[:at] + '<script>' + (PARTS / 'tail.js').read_text(encoding='utf-8') + '</script>' + page[at:]


def trains():
    """The drawings of sets 60337 and 60336 and the faces of the players for site/viaduct.js."""
    page = APP.read_text(encoding='utf-8')
    sets = {s['num']: s for s in json.loads('[' + re.search(r'const SETS = \[\n(.*?)\n\];', page, re.S)[1] + ']')}
    shade = lambda c, k: '#' + ''.join(f'{round(int(c[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))
    paint = lambda art, c: art.replace('{c}', c).replace('{d}', shade(c, .72)).replace('{e}', shade(c, .75))
    faces = re.search(r'const AVATARS = \[[^\n]*\n(.*?)\n\];', page, re.S)[1]
    faces = [m[2] for m in re.finditer(r"""^\s*(['"`])(.*)\1,?\s*(?://.*)?$""", faces, re.M)][:FACES]
    assert len(faces) == FACES, 'AVATARS in the app look different'
    data = {'view': sets['60337']['view'], 'fast': paint(sets['60337']['wagons'] + sets['60337']['art'], '#97d163'),
            'wagons': paint(sets['60336']['wagons'], '#ff9446'), 'freight': paint(sets['60336']['art'], '#ff9446'), 'faces': faces}
    return 'const TRAINS = ' + json.dumps(data, ensure_ascii=False) + ';\n'


def files():
    return {ROOT / 'site/demo/index.html': phone(), ROOT / 'site/trains.js': trains()}
