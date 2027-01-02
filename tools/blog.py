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
           'guides': 'Guides', 'making': 'How it is made', 'next': 'Read on', 'time': '{n}\u00a0min\u00a0read', 'locale': 'en_US', 'author': 'https://www.janpnakovic.cz/en/', 
           'try': 'Turn on the train, open the app in Chrome and drive. There is nothing to install.'},
    'cs': {'lead': 'Návody pro domácí strojvedoucí a zápisky o tom, jak Le Train Go vzniká.', 'desc': 'Návody, jak řídit vlaky LEGO® Powered Up a DUPLO z mobilu, a zápisky o tom, jak vzniká bezplatná webová aplikace Le Train Go.',
           'guides': 'Návody', 'making': 'Jak to vzniká', 'next': 'Čtěte dál', 'time': '{n}\u00a0min\u00a0čtení', 'locale': 'cs_CZ', 'author': 'https://www.janpnakovic.cz/', 
           'try': 'Zapněte vlak, otevřete aplikaci v Chromu a jeďte. Nic se neinstaluje.'}}
MONTHS = 'ledna února března dubna května června července srpna září října listopadu prosince'.split()
TILES = {  # pictures of the articles in site/img/tiles, those that are not on the home page are made by tools/pictures/tiles.py
    'duplo': 'duplo', 'many': 'six', 'connecting': 'hub', 'growth': 'versions', 'switches': 'switch', 'counting': 'numbers', 'story': 'sketch', 'phones': 'all',
    'handset': 'remote', 'inside': 'curve', 'kids': 'kids', 'eight': 'eight', 'bluetooth': 'bytes', 'stuck': 'stuck'}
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


def years():
    """The app is out since December 2026."""
    return '2026' + (f'–{datetime.date.today().year}' if datetime.date.today().year > 2026 else '')


def languages_panel(addresses, current, languages):
    """Links of the panel under the globe in the header, {language: address}."""
    here = ' aria-current="true"'
    return ''.join(f'<a href="{a}" lang="{c}" hreflang="{c}"{here if c == current else ""}>{languages[c]["language"]}</a>' for c, a in addresses.items())


def cover(item, lazy=True):
    return f'<img src="/img/tiles/{TILES[item["file"]]}.webp" width="820" height="360" alt=""' + (' loading="lazy">' if lazy else '>')


def card(key, code):
    item = LIST[key]
    own = item[code]
    return (f'<li id="{key}"><a href="/{own["path"]}">{cover(item)}<b>{tidy(own.get("short", own["title"]), code)}</b><small>{tidy(own["card"], code)}</small></a>'
            f'<p class="when">{when(item, code)}</p></li>')


def page(code, paths, title, description, data, inside, languages, kind='article'):
    words, text = WORDS[code], {**languages['en']['website'], **languages[code]['website']}
    home = '/cs/' if code == 'cs' else '/'
    say = lambda t: html.escape(t, quote=True)
    menu = ''.join(f'<a href="{home}#{part}">{text[key]}</a>' for part, key in (('features', 'nF'), ('together', 'tgH'), ('sets', 'nS'), ('start', 'nB')))
    names = languages_panel({c: '/' + paths[c] for c in PATHS}, code, languages)
    about = json.dumps({'@context': 'https://schema.org', **data}, ensure_ascii=False).replace('</', '<\\/')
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
<meta property="og:image:alt" content="{say(text['heroAlt'])}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{about}</script>
<meta name="theme-color" content="#14100e">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/img/icon.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/play/icon.png">
<link rel="preload" href="/fonts/figtree-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/look.css">
<link rel="stylesheet" href="/blog/style.css">
</head>
<body>
<header><div class="in"><button id="more" type="button" aria-expanded="false" aria-controls="menu"><i></i><span>{text['menu']}</span></button>
<a id="home" href="{home}"><img src="/img/logo.svg" width="330" height="238" alt="Le Train Go"></a>
<nav id="menu">{menu}<a href="/{PATHS[code]}" aria-current="true">Blog</a></nav>
<div class="side"><a class="go up" href="/play/">{text['open']}</a>
<a class="gh" href="{GITHUB}" aria-label="GitHub"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{MARK}"/></svg></a>
<button id="lang" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="langs" aria-label="{text['language']}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20ZM2.5 9h19M2.5 15h19M12 2c-5.5 5-5.5 15 0 20 5.5-5 5.5-15 0-20Z"/></svg><span>{code.upper()}</span></button></div>
<div id="langs" class="two">{names}</div></div></header>
{inside}
<footer><div class="in"><div class="end"><img src="/img/logo.svg" width="330" height="238" alt="" loading="lazy"><a class="go" href="/play/">{text['open']}</a></div>
<p class="legal">{text['z1']} {text['z2']}</p>
<details class="priv" id="privacy"><summary>{text['prH']}</summary><p>{text['pr1']}</p><ul>{''.join('<li>' + text[k] + '</li>' for k in ('prA', 'prB1', 'prC', 'prD', 'prE'))}</ul><p>{text['pr2']}</p><button type="button" id="cookies">{text['prB']}</button></details>
<p class="by"><span>© {years()} <a href="{words['author']}">Jan Pňakovič</a></span><a href="/{PATHS[code]}">Blog</a><a href="/{LIST['story'][code]['path']}">{text['story']}</a><a href="{GITHUB}">GitHub</a></p></div></footer>
<section class="ask" id="ask" aria-labelledby="askt" hidden><p id="askt">{text['ck']}</p><div><button type="button" value="denied">{text['ckN']}</button><button type="button" value="granted">{text['ckY']}</button></div></section>
<script src="/header.js"></script>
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
    inside = f'''<main><div class="mast"><div class="in"><h1>Blog</h1><p>{tidy(words['lead'], code)}</p></div><div class="view" aria-hidden="true"><svg id="back"></svg><svg id="scene"></svg></div></div>
<section><div class="in"><h2>{words['guides']}</h2><ul class="tiles">{group('guides')}</ul></div></section>
<section class="sun"><div class="in"><h2>{words['making']}</h2><ul class="tiles">{group('making')}</ul></div></section></main>
<script src="/trains.js"></script><script src="/viaduct.js"></script><script src="/blog/ride.js"></script>'''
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
    inside = f'''<main class="text"><div class="lead blue"><div class="col"><p class="path"><a href="/{PATHS[code]}">Blog</a> › {words[item['group']]}</p>
<h1>{tidy(html.escape(own['title'], quote=False), code)}</h1>
<p class="when">Jan Pňakovič · {when(item, code)}</p></div></div>
<figure class="col cover">{cover(item, False)}{caption}</figure>
<article class="col">
{tidy(body(item, code), code)}
</article></main>
<section class="red try"><div class="in"><p>{tidy(words['try'], code)}</p><a class="go" href="/play/">{languages[code]['website']['open']}</a></div></section>
<section><div class="in"><h2>{words['next']}</h2><ul class="tiles">{''.join(card(k, code) for k in rest)}</ul></div></section>'''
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
