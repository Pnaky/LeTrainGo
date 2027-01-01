"""The blog in English and Czech. tools/languages.py runs it.

The texts are in articles/<file>.<language>.html, their titles, dates and addresses in articles/articles.json.
Everything around a text is made here, so all the pages have the same header, picture and end.
"""
import datetime
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXTS = ROOT / 'articles'
ADDRESS = 'https://letraingo.app/'
LIST = json.loads((TEXTS / 'articles.json').read_text(encoding='utf-8'))  # the keys are the ids of the links in site/index.html
PATHS = {'en': 'blog/', 'cs': 'cs/blog/'}
MOVED = {item[c]['path']: (key, c) for key, item in LIST.items() if item.get('moved') for c in PATHS}  # until 2026-12-30 these articles were outside the blog
for item in LIST.values():
    for c in PATHS:
        item[c]['path'] = PATHS[c] + item[c]['path']
WORDS = {
    'en': {'lead': 'Guides for engine drivers at home, and notes on how Le Train Go is made.', 'desc': 'Guides to driving LEGO® Powered Up and DUPLO trains from a phone, and notes on how the free web app Le Train Go is made.',
           'guides': 'Guides', 'making': 'How it is made', 'next': 'Read on', 'time': '{n}\u00a0min\u00a0read', 'language': 'Language', 'locale': 'en_US', 'author': 'https://www.janpnakovic.cz/en/', 
           'try': 'Turn on the train, open the app in Chrome and drive. There is nothing to install.', 'go': 'Go forward at 40%',
           'share': 'A red brick-built electric locomotive with freight cars'},
    'cs': {'lead': 'Návody pro domácí strojvedoucí a zápisky o tom, jak Le Train Go vzniká.', 'desc': 'Návody, jak řídit vlaky LEGO® Powered Up a DUPLO z mobilu, a zápisky o tom, jak vzniká bezplatná webová aplikace Le Train Go.',
           'guides': 'Návody', 'making': 'Jak to vzniká', 'next': 'Čtěte dál', 'time': '{n}\u00a0min\u00a0čtení', 'language': 'Jazyk', 'locale': 'cs_CZ', 'author': 'https://www.janpnakovic.cz/', 
           'try': 'Zapněte vlak, otevřete aplikaci v Chromu a jeďte. Nic se neinstaluje.', 'go': 'Jeď dopředu na 40 %',
           'share': 'Červená elektrická lokomotiva z kostek s nákladními vozy'}}
MONTHS = 'ledna února března dubna května června července srpna září října listopadu prosince'.split()
BRICKS = '#e3000f', '#ffd400', '#006cb7', '#ff7a00', '#4caf50'
COVERS = {
    'counting': '<svg viewBox="0 0 400 225"><g fill="#ffd400"><text x="55" y="110">1</text><text x="139" y="110">2</text><text x="223" y="110">3</text></g></svg><img src="/story/count-28.webp" width="1600" height="192" alt="">',
    'growth': '<svg viewBox="0 0 400 225">' + ''.join(f'<g fill="{BRICKS[n % 5]}" stroke="#14100e" stroke-width="2">' + ''.join(f'<rect x="{21 + 33 * n}" y="{195 - 15 * row}" width="29" height="15"/>' for row in range(n + 1))
              + f'<path d="M{25 + 33 * n} {195 - 15 * n}v-5h8v5M{38 + 33 * n} {195 - 15 * n}v-5h8v5"/></g>' for n in range(11)) + '<path d="M0 211H400" stroke="#14100e" stroke-width="3"/><text x="18" y="174">1.0</text><text x="304" y="34">1.10</text></svg>',
    'switches': '<svg viewBox="0 0 400 225" preserveAspectRatio="xMidYMid slice"><defs><pattern id="studs" width="25" height="25" patternUnits="userSpaceOnUse"><circle cx="12.5" cy="13.7" r="7.5" fill="#35893a"/><circle cx="12.5" cy="12" r="7.5" fill="#5cbf60"/></pattern></defs>'
                '<path d="M-9-9H409V234H-9Z" fill="url(#studs)"/><g fill="none"><path d="M-8 156H409M150 150C240 138 262 50 409 50" stroke="#5b636d" stroke-width="66" stroke-dasharray="13 15"/>'
                + ''.join(f'<path d="{way}" stroke="{color}" stroke-width="5" transform="translate(0 {y})"/>' for color, lift in (('#14100e', 1.5), ('#dfe4e9', -1.5)) for way in ('M-9 156H409', 'M-9 156H80C240 156 232 50 409 50') for y in (lift - 19, lift + 19))
                + ''.join(f'<path d="M-9 156H80C240 156 232 50 409 50" stroke="{color}" stroke-width="{width}"/>' for color, width in (('#14100e', 21), ('#ffd400', 12)))
                + '</g><g stroke="#14100e" stroke-width="5" stroke-linejoin="round"><path d="M88 190H172V217H88Z" fill="#e8ecef"/><path d="M121 190V178H139V190" fill="#9aa5b1"/><circle cx="106" cy="203" r="5" fill="#4caf50" stroke-width="3"/></g></svg>',
    'phones': '<div><img src="/img/together-main-{l}.webp" width="560" height="1138" alt=""><img src="/img/together-child-{l}.webp" width="560" height="1138" alt=""><img src="/img/together-adult-{l}.webp" width="900" height="1295" alt=""></div>',
    'handset': '<img src="/img/remote.webp" width="1000" height="680" alt="">',
    'inside': '<svg viewBox="0 0 400 225"><path d="M24 180H376" stroke="#14100e" stroke-width="3"/><path d="M110 180L132 108L157 88L190 65L230 45L306 35L376 27" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/></svg><img src="/img/duplo-loco.webp" width="930" height="870" alt="">',
    'kids': '<img src="/story/child-{l}.webp" width="1180" height="760" alt="">',
    'eight': '<div>' + ''.join(f'<span><img src="/img/sets/{n}.svg" alt=""></span>' for n in (60337, 60198, 10277, 60336, 60470, 71044, 60197, 60509)) + '</div>',
    'duplo': '<span class="track"></span><img src="/img/duplo-train.webp" width="1800" height="460" alt="">',
    'many': '<img src="/story/tablet-{l}.webp" width="1600" height="950" alt="">',
    'connecting': '<img src="/img/p-hub.webp" width="720" height="540" alt=""><b>?</b>',
    'story': '<img src="/story/first-night.webp" width="1399" height="926" alt="">',
    'bluetooth': '<div><span>08</span><span>00</span><span>81</span><span>00</span><span>11</span><span>51</span><span>00</span><i>28</i><small>{go}</small></div>',
    'stuck': '<svg viewBox="0 0 400 200"><path d="M0 50H400M0 95H400M0 140H400" stroke="#d9dee2" stroke-width="2"/>'
             '<path d="M0 150H70V122H165l6-3 5 3 6-2H236" fill="none" stroke="#14100e" stroke-width="7" stroke-linejoin="round"/>'
             '<path d="M233 121H262L272 44H400" fill="none" stroke="#e3000f" stroke-width="7" stroke-linejoin="round"/>'
             '<path d="M0 84H400" stroke="#006cb7" stroke-width="4" stroke-dasharray="12 9"/>'
             '<text x="92" y="110" fill="#14100e">87 mA</text><text x="300" y="34" fill="#e3000f">193 mA</text><text x="22" y="76" fill="#006cb7">143 mA</text></svg>'}
GITHUB = 'https://github.com/Pnaky/LeTrainGo'
MARK = 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12'  # the logo of GitHub


def tidy(text, code):
    """A Czech line must not end with a one-letter word. Marks and code stay as they are."""
    if code != 'cs':
        return text
    parts = re.split(r'(<pre>.*?</pre>|<[^>]+>)', text, flags=re.S)
    return ''.join(p if p.startswith('<') else re.sub(r'(?<!\w)([aikosuvzAIKOSUVZ]) (?=\S)', '\\1\u00a0', p) for p in parts)


def body(item, code):
    return (TEXTS / f'{item["file"]}.{code}.html').read_text(encoding='utf-8').strip()


def when(item, code):
    d = datetime.date.fromisoformat(item['date'])
    day = f'{d.day}. {MONTHS[d.month - 1]} {d.year}' if code == 'cs' else f'{d:%B} {d.day}, {d.year}'
    minutes = max(1, round(len(re.sub('<[^>]+>', ' ', body(item, code)).split()) / 200))
    return f'<time datetime="{item["date"]}">{day}</time> · ' + WORDS[code]['time'].format(n=minutes)


def cover(item, code):
    return f'<div class="cover {item["file"]}" aria-hidden="true">' + COVERS[item['file']].replace('{l}', code).replace('{go}', WORDS[code]['go']) + '</div>'


def card(key, code):
    item = LIST[key]
    own = item[code]
    return (f'<div class="card" id="{key}">{cover(item, code)}<h3><a href="/{own["path"]}">{tidy(own.get("short", own["title"]), code)}</a></h3>'
            f'<p>{tidy(own["card"], code)}</p><p class="when">{when(item, code)}</p></div>')


def page(code, paths, title, description, data, inside, languages, kind='article'):
    words, text = WORDS[code], {**languages['en']['website'], **languages[code]['website']}
    home = '/cs/' if code == 'cs' else '/'
    say = lambda t: html.escape(t, quote=True)
    menu = ''.join(f'<a href="{home}#{part}">{text[key] if key else "DUPLO"}</a>' for part, key in (('duplo', ''), ('together', 'tgH'), ('features', 'nF'), ('sets', 'nS'), ('start', 'nB')))
    names = ''.join(f'<option value="/{paths[c]}" lang="{c}"{" selected" if c == code else ""}>{languages[c]["language"]}</option>' for c in PATHS)
    return f'''<!DOCTYPE html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{say(title)}</title>
<meta name="description" content="{say(description)}">
<link rel="canonical" href="{ADDRESS}{paths[code]}">
<link rel="alternate" hreflang="cs" href="{ADDRESS}{paths['cs']}">
<link rel="alternate" hreflang="en" href="{ADDRESS}{paths['en']}">
<link rel="alternate" hreflang="x-default" href="{ADDRESS}{paths['en']}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Le Train Go">
<meta property="og:title" content="{say(title)}">
<meta property="og:description" content="{say(description)}">
<meta property="og:url" content="{ADDRESS}{paths[code]}">
<meta property="og:locale" content="{words['locale']}">
<meta property="og:image" content="{ADDRESS}img/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{words['share']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', **data}, ensure_ascii=False).replace('</', '<\\/')}</script>
<meta name="theme-color" content="#006cb7">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/img/icon.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/play/icon.png">
<link rel="stylesheet" href="/blog/style.css">
</head>
<body>
<header><div class="in"><a class="home" href="{home}"><img src="/img/logo.svg" width="330" height="238" alt="Le Train Go"></a>
<nav>{menu}<a class="here" href="/{PATHS[code]}">Blog</a></nav>
<a class="gh" href="{GITHUB}" aria-label="GitHub"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{MARK}"/></svg></a>
<label class="lang"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20ZM2.5 9h19M2.5 15h19M12 2c-5.5 5-5.5 15 0 20 5.5-5 5.5-15 0-20Z"/></svg><select id="lang" aria-label="{words['language']}" autocomplete="off">{names}</select></label></div></header>
<script>
{{
  const choice = document.getElementById('lang'), here = choice.value;
  choice.addEventListener('change', () => {{
    try {{ localStorage.setItem('web-lang', choice.selectedOptions[0].lang); }} catch {{}} // the home page keeps the language too
    location.href = choice.value;
  }});
  addEventListener('pageshow', () => {{ choice.value = here; }}); // after going back
}}
</script>
{inside}
<footer><div class="in"><div class="end"><img src="/img/logo.svg" width="330" height="238" alt="" loading="lazy"><a class="go" href="/play/">{text['open']}</a></div>
<p class="legal">{text['z1']} {text['z2']}</p>
<details class="priv" id="privacy"><summary>{text['prH']}</summary><p>{text['pr1']}</p><ul>{''.join('<li>' + text[k] + '</li>' for k in ('prA', 'prB1', 'prC', 'prD', 'prE'))}</ul><p>{text['pr2']}</p><button type="button" id="cookies">{text['prB']}</button></details>
<p class="by"><span>© 2026 <a href="{words['author']}">Jan Pňakovič</a></span><a href="/{PATHS[code]}">Blog</a><a href="{GITHUB}">GitHub</a></p></div></footer>
<section class="ask" id="ask" aria-labelledby="askt" hidden><p id="askt">{text['ck']}</p><div><button type="button" value="denied">{text['ckN']}</button><button type="button" value="granted">{text['ckY']}</button></div></section>
<script src="/measure.js"></script>
</body>
</html>
'''


def index(code, languages):
    words = WORDS[code]
    title = 'Blog | Le Train Go'
    group = lambda name: ''.join(card(k, code) for k, item in LIST.items() if item['group'] == name)
    data = {'@type': 'Blog', 'name': 'Le Train Go Blog', 'description': words['desc'], 'inLanguage': code, 'url': ADDRESS + PATHS[code],
            'blogPost': [{'@type': 'BlogPosting', 'headline': i[code]['title'], 'url': ADDRESS + i[code]['path'], 'datePublished': i['date']} for i in LIST.values()]}
    inside = f'''<main><section class="mast"><div class="in"><h1>Blog</h1><p>{tidy(words['lead'], code)}</p></div><img src="/img/play-train.webp" width="2000" height="330" alt=""></section>
<section class="in pad"><h2>{words['guides']}</h2><div class="cards">{group('guides')}</div></section>
<section class="making"><div class="in pad"><h2>{words['making']}</h2><div class="cards first">{group('making')}</div></div></section></main>'''
    return page(code, PATHS, title, words['desc'], data, inside, languages, 'website')


def article(key, code, languages):
    item, words = LIST[key], WORDS[code]
    own = item[code]
    paths = {c: item[c]['path'] for c in PATHS}
    data = {'@type': 'BlogPosting', 'headline': own['title'], 'description': own['description'], 'inLanguage': code, 'url': ADDRESS + own['path'], 'image': ADDRESS + 'img/share.jpg',
            'datePublished': item['date'], 'dateModified': item.get('changed', item['date']), 'author': {'@type': 'Person', 'name': 'Jan Pňakovič', 'url': words['author']}}
    keys = list(LIST)
    after = keys[keys.index(key) + 1:] + keys[:keys.index(key)]
    rest = sorted(after, key=lambda k: LIST[k]['group'] != item['group'])[:3]  # those that follow in the same group, so every article gets links
    caption = f'<figcaption>{tidy(own["caption"], code)}</figcaption>' if own.get('caption') else ''
    inside = f'''<main class="text"><p class="path"><a href="/{PATHS[code]}">Blog</a> › {words[item['group']]}</p>
<h1>{tidy(html.escape(own['title'], quote=False), code)}</h1>
<p class="when">Jan Pňakovič · {when(item, code)}</p>
<figure>{cover(item, code)}{caption}</figure>
<article>
{tidy(body(item, code), code)}
</article></main>
<section class="try"><div class="in"><p>{tidy(words['try'], code)}</p><a class="go" href="/play/">{languages[code]['website']['open']}</a></div></section>
<section class="next"><div class="in pad"><h2>{words['next']}</h2><div class="cards">{''.join(card(k, code) for k in rest)}</div></div></section>'''
    return page(code, paths, own['title'], own['description'], data, inside, languages)


def pages(languages):
    """{address: page} of the whole blog."""
    return {**{PATHS[c]: index(c, languages) for c in PATHS}, **{LIST[k][c]['path']: article(k, c, languages) for k in LIST for c in PATHS}}

def moved():
    """{old address: page that leads to the new one}. GitHub Pages cannot redirect in another way, search engines take this as a permanent move."""
    pages = {}
    for old, (key, code) in MOVED.items():
        own = LIST[key][code]
        new, title = '/' + own['path'], html.escape(own['title'])
        pages[old] = f'''<!DOCTYPE html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="canonical" href="{ADDRESS}{own['path']}">
<script>location.replace('{new}' + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={new}">
</head>
<body><a href="{new}">{title}</a></body>
</html>
'''
    return pages
