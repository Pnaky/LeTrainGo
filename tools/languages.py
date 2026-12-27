"""Puts the texts from translations/*.json into the website and the app.

python tools/languages.py           writes the texts into site/index.html and site/play/index.html
python tools/languages.py --check   only checks the files, for tests
python tools/languages.py --new it Italiano   prepares a file for a new language
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ROOT / 'translations'
PAGES = {'website': ROOT / 'site/index.html', 'app': ROOT / 'site/play/index.html'}
START, END = '/* texts: made by tools/languages.py from translations/ */', '/* end of texts */'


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


def build(part, languages):
    page = PAGES[part].read_text(encoding='utf-8')
    a, b = page.index(START), page.index(END) + len(END)
    return page[:a] + block(part, languages) + page[b:]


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


if __name__ == '__main__':
    main(sys.argv[1:])
