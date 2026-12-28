"""The files in translations/."""
import copy
import html
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'tools'))
import languages as tool  # noqa: E402

FILES = tool.load()


def test_files_are_right_and_the_pages_are_up_to_date():
    assert tool.problems(FILES) == []
    for part, path in tool.PAGES.items():
        assert tool.build(part, FILES) == path.read_text(encoding='utf-8'), 'run python tools/languages.py'


def test_mistakes_are_found():
    bad = copy.deepcopy(FILES)
    bad['de']['app']['train'] = 'Zug'                       # lost {n}
    bad['de']['app']['colors'] = ['gelb']                   # too few words
    bad['de']['website']['g1'] = '<script>x</script>'       # foreign mark
    bad['de']['website']['unknown'] = 'x'
    found = ' '.join(tool.problems(bad))
    assert all(x in found for x in ('de: app.train', 'de: app.colors', 'de: website.g1', 'de: website.unknown'))


def test_missing_texts_stay_in_english():
    part = copy.deepcopy(FILES)
    part['de']['app'] = {'train': 'Zug {n}', 'add': ''}
    assert tool.problems(part) == []
    text = tool.block('app', part)
    assert 'de: {"train":"Zug {n}"}' in text


def test_pages_of_languages_are_whole_without_the_script():
    keys = re.findall(r'data-[th]="(\w+)"', tool.PAGES['website'].read_text(encoding='utf-8'))
    for code in FILES:
        shown = html.unescape(tool.build('website', FILES, code).split('<body', 1)[-1].split('<script', 1)[0])
        assert [k for k in keys if FILES[code]['website'].get(k) and '>' + FILES[code]['website'][k] + '<' not in shown] == [], code
