"""Puts the texts from translations/*.json into the website and the app.

python tools/languages.py           writes the texts into site/index.html and site/play/index.html
                                    and makes site/<language>/index.html, the blog, site/sitemap.xml
                                    and the phone with the trains of the home page, see tools/demo.py
python tools/languages.py --check   only checks the files, for tests
python tools/languages.py --new it Italiano   prepares a file for a new language
"""
import html
import json
import pathlib
import re
import sys

import blog
import demo

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ROOT / 'translations'
PAGES = {'website': ROOT / 'site/index.html', 'app': ROOT / 'site/play/index.html'}
START, END = '/* texts: made by tools/languages.py from translations/ */', '/* end of texts */'
HEAD = '<!-- texts: made by tools/languages.py from translations/ -->', '<!-- end of texts -->'
ADDRESS = 'https://letraingo.app/'
LOCALES = {'en': 'en_US', 'cs': 'cs_CZ', 'pt': 'pt_BR'}  # the others are like de_DE


def load():
    names = sorted(FILES.glob('*.json'), key=lambda f: (f.stem != 'en', f.stem != 'cs', f.stem))
    return {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in names}


def marks(text):
    """The parts of a text that have to stay the same in every language."""
    return sorted(re.findall(r'\{\w+\}|</?\w+>', text))


def problems(languages):
    found = []
    english = languages['en']
    for code, data in languages.items():
        if not re.fullmatch(r'[a-z]{2}', code):
            found.append(f'{code}.json: name the file with the two-letter code of the language')
        if not data.get('language'):
            found.append(f'{code}: "language" is empty')
        for part in PAGES:
            for key, value in data.get(part, {}).items():
                where = f'{code}: {part}.{key}'
                source = english[part].get(key)
                if source is None:
                    found.append(f'{where} is not in en.json')
                elif isinstance(source, list):
                    if value and (not isinstance(value, list) or len(value) != len(source) or not all(value)):
                        found.append(f'{where} needs {len(source)} words')
                elif not isinstance(value, str):
                    found.append(f'{where} has to be a text')
                elif value and marks(value) != marks(source):
                    found.append(f'{where} has to keep {" ".join(marks(source)) or "no marks"}')
                elif re.search(r'<(?!/?b>)', value):
                    found.append(f'{where}: only <b> is allowed')
    return found


def block(part, languages):
    names = json.dumps({c: d['language'] for c, d in languages.items()}, ensure_ascii=False)
    rows = []
    for code, data in languages.items():
        texts = {k: data[part][k] for k in languages['en'][part] if data.get(part, {}).get(k)}  # empty texts stay in English
        rows.append(f'{code}: ' + json.dumps(texts, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    return f'{START}\nconst LANGUAGES = {names};\nconst TEXT = {{\n' + ',\n'.join(rows) + f'\n}};\n{END}'


def address(code):
    return ADDRESS if code == 'en' else f'{ADDRESS}{code}/'


def head(code, languages):
    """Title, description and link preview: search engines and social networks do not run the script of the page."""
    text = {**languages['en']['website'], **{k: v for k, v in languages[code]['website'].items() if v}}
    locale = lambda c: LOCALES.get(c, f'{c}_{c.upper()}')
    say = lambda t: html.escape(t, quote=True)
    data = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebSite', 'name': 'Le Train Go', 'url': ADDRESS},
        {'@type': 'WebApplication', 'name': 'Le Train Go', 'url': ADDRESS + 'play/', 'description': text['desc'], 'image': ADDRESS + 'img/share.jpg',
         'applicationCategory': 'EntertainmentApplication', 'operatingSystem': 'Android, iOS, Windows, macOS, ChromeOS', 'browserRequirements': 'Chrome or Edge with Web Bluetooth, on iPhone Safari with the beacio extension',
         'inLanguage': list(languages), 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'},
         'license': 'https://opensource.org/license/mit', 'author': {'@type': 'Person', 'name': 'Jan Pňakovič', 'url': 'https://www.janpnakovic.cz/en/'}}]}
    rows = [f'<title>{html.escape(text["title"], quote=False)}</title>',
            f'<meta name="description" content="{say(text["desc"])}">',
            f'<link rel="canonical" href="{address(code)}">',
            *(f'<link rel="alternate" hreflang="{c}" href="{address(c)}">' for c in languages),
            f'<link rel="alternate" hreflang="x-default" href="{ADDRESS}">',
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="Le Train Go">',
            f'<meta property="og:title" content="{say(text["title"])}">',
            f'<meta property="og:description" content="{say(text["desc"])}">',
            f'<meta property="og:url" content="{address(code)}">',
            f'<meta property="og:locale" content="{locale(code)}">',
            *(f'<meta property="og:locale:alternate" content="{locale(c)}">' for c in languages if c != code),
            f'<meta property="og:image" content="{ADDRESS}img/share.jpg">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            f'<meta property="og:image:alt" content="{say(text["heroAlt"])}">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>']
    return HEAD[0] + '\n' + '\n'.join(rows) + '\n' + HEAD[1]


def put(page, text, marks):
    a, b = page.index(marks[0]), page.index(marks[1]) + len(marks[1])
    return page[:a] + text + page[b:]


def translate(page, code, languages):
    """The page with the texts in one language, so that it can be read without the script."""
    text = {**languages['en']['website'], **{k: v for k, v in languages[code]['website'].items() if v}}
    plain = lambda key: html.escape(text[key], quote=False)
    page = page.replace('<html lang="en">', f'<html lang="{code}">', 1)
    page = re.sub(r'(<a\b[^>]*? href=")[^"]*(?=" data-en="([^"]*)" data-cs="([^"]*)")', lambda m: m[1] + m[3 if code == 'cs' else 2], page)  # the articles and the video
    page = re.sub(r'(<img\b[^>]*? src=")[^"]*(?=" data-src="([^"]*)")', lambda m: m[1] + m[2].replace('{l}', 'cs' if code == 'cs' else 'en'), page)
    page = re.sub(r'(<dd id="speaks">)[^<]*', lambda m: m[1] + ', '.join(d['language'] for d in languages.values()), page)
    links = blog.languages_panel({c: address(c).removeprefix(ADDRESS[:-1]) for c in languages}, code, languages)
    page = re.sub(r'(<div id="langs">).*?(?=</div>)', lambda m: m[1] + links, page)
    page = re.sub(r'(<span id="code">)[^<]*', lambda m: m[1] + code.upper(), page)
    page = re.sub(r'(<span id="years">)[^<]*', lambda m: m[1] + blog.years(), page)
    page = re.sub(r'(<a id="author" href=")[^"]*', lambda m: m[1] + blog.WORDS['cs' if code == 'cs' else 'en']['author'], page)
    page = re.sub(r'(<(\w+)\b[^>]*\sdata-t="(\w+)"[^>]*>)[^<]*(?=</\2>)', lambda m: m[1] + plain(m[3]), page)
    page = re.sub(r'(<(\w+)\b[^>]*\sdata-h="(\w+)"[^>]*>).*?(?=</\2>)', lambda m: m[1] + text[m[3]], page)
    page = re.sub(r'alt="[^"]*"( data-alt="(\w+)")', lambda m: f'alt="{html.escape(text[m[2]])}"{m[1]}', page)
    return re.sub(r'(data-label="(\w+)" aria-label=")[^"]*', lambda m: m[1] + html.escape(text[m[2]]), page)


def build(part, languages, code='en'):
    page = PAGES[part].read_text(encoding='utf-8')
    if part == 'website':
        page = put(page, head(code, languages), HEAD)
        page = translate(page, code, languages)
    return put(page, block(part, languages), (START, END))


def sitemap(languages):
    rows = [f'<url><loc>{a}</loc></url>' for a in [*map(address, languages), ADDRESS + 'play/', *(ADDRESS + path for path in blog.pages(languages))]]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n'


def make_pages(languages):
    """A page for every language, the blog, the sitemap and the phone with its trains. They are not in the repository."""
    site = PAGES['website'].parent
    files = {site / code / 'index.html': build('website', languages, code) for code in languages if code != 'en'}
    files.update((site / path / 'index.html', text) for path, text in {**blog.pages(languages), **blog.moved()}.items())
    for path, text in {**files, **demo.files(), site / 'sitemap.xml': sitemap(languages)}.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text(encoding='utf-8') != text:
            path.write_text(text, encoding='utf-8')


def main(args):
    if args[:1] == ['--new']:
        code, name = args[1], ' '.join(args[2:])
        target = FILES / f'{code}.json'
        if target.exists():
            sys.exit(f'{target.name} already exists')
        data = json.loads((FILES / 'en.json').read_text(encoding='utf-8'))
        target.write_text(json.dumps({**data, 'language': name}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'{target.relative_to(ROOT)} is ready, replace the English texts')
        return
    languages = load()
    found = problems(languages)
    if found:
        sys.exit('\n'.join(found))
    total = sum(len(languages['en'][p]) for p in PAGES)
    for code, data in languages.items():
        done = sum(bool(data.get(p, {}).get(k)) for p in PAGES for k in languages['en'][p])
        print(f'{code}  {data["language"]}: {done} of {total}')
    for part, path in PAGES.items():
        page = build(part, languages)
        if '--check' in args:
            if page != path.read_text(encoding='utf-8'):
                sys.exit(f'{path.relative_to(ROOT)} is not up to date, run python tools/languages.py')
        else:
            path.write_text(page, encoding='utf-8')
    if '--check' not in args:
        make_pages(languages)


if __name__ == '__main__':
    main(sys.argv[1:])
