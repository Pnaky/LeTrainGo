"""Settings and editing in groups of rows, and the list of what is new."""
import re

import pytest

from conftest import ROOT


def test_no_dialog_of_the_browser_is_left():
    code = re.sub(r"//.*", "", (ROOT.parent / 'site/play/index.html').read_text(encoding='utf-8'))
    assert not re.search(r"(?<![\w.])(alert|confirm|prompt)\(", code)


def test_menus_fit_a_phone_and_open_one_group_at_a_time(start):
    page = start(size=(384, 740), trains=2)
    for opening, box in (("$('gear').click()", 'settings'), ("openEdit(trains[0])", 'edit'), ("openPad()", 'padbox')):
        page.evaluate(opening)
        if box != 'edit':  # that one has the picture and the colours on top
            assert page.evaluate("(id) => $(id).scrollHeight - $(id).clientHeight", box) <= 0, box
        assert page.evaluate("(id) => $(id).querySelector('.closer').getBoundingClientRect().bottom <= innerHeight", box), box
        folds = page.locator(f'#{box} .fold:visible')
        assert folds.count() >= 2
        for n in range(folds.count()):
            if folds.nth(n).get_attribute('open') is None:
                folds.nth(n).locator('summary').click()
            assert page.locator(f'#{box} .fold[open]').count() == 1, (box, n)
        page.evaluate("(id) => $(id).close()", box)
        page.evaluate(opening)
        assert page.locator(f'#{box} .fold[open]').count() == (box == 'padbox'), box  # closed again next time
        page.evaluate("(id) => $(id).close()", box)


def test_news_lead_to_the_new_features(start):
    page = start(trains=2)
    assert page.locator('#gear.fresh').count() == 1
    page.click('#gear')
    page.click('#foldnews > summary')
    page.wait_for_function("!document.querySelector('.fresh')")
    page.locator('.news', has_text='Xbox').click()
    assert page.locator('#settings').is_hidden() and page.locator('#foldxbox[open]').is_visible()
    page.click('#padbox .closer')
    page.click('#gear')
    page.click('#foldnews > summary')
    page.locator('.news', has_text='Dva huby').click()
    assert page.locator('#others .setrow').count() == 1
    page.reload()
    page.wait_for_selector('#gear')
    assert page.locator('.fresh').count() == 0  # seen once is enough


def test_two_messages_in_a_row_both_show(start):
    page = start()
    page.evaluate("void tell('one'); void tell('two')")
    for text in ('one', 'two'):
        page.wait_for_function("(text) => $('ask').open && $('asktext').textContent === text", arg=text)
        page.click('#askyes')
    assert page.locator('#ask').is_hidden()


# Every visible text has to stand out from what is behind it. Returns the ones that do not.
FAINT = """() => {
  const parse = (c) => { const n = c.match(/[\\d.]+/g).map(Number); return c.startsWith('color(') ? [...n.slice(0, 3).map((x) => x * 255), n[3] ?? 1] : [n[0], n[1], n[2], n[3] ?? 1]; };
  const light = (c) => { const [r, g, b] = c.map((x) => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const top = [...document.querySelectorAll('dialog[open]')].at(-1) || document.body, bad = [];
  const walk = document.createTreeWalker(top, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const el = walk.currentNode.parentElement, text = walk.currentNode.textContent.trim();
    if (!text || el.closest('script,style,option,svg,:disabled,[hidden]') || !el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) || !el.getBoundingClientRect().width) continue;
    let box = el, back = null;
    while (box && !back) { const c = parse(getComputedStyle(box).backgroundColor); if (getComputedStyle(box).backgroundImage.includes('gradient')) break; if (c[3] === 1) back = c; box = box.parentElement; }
    if (!back && box) continue; // the night sky
    const ink = parse(getComputedStyle(el).color), a = light(ink.slice(0, 3)), b = light((back || [255, 255, 255]).slice(0, 3));
    const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    if (ratio < (parseFloat(getComputedStyle(el).fontSize) >= 18.6 ? 3 : 4)) bad.push(text.slice(0, 30) + ' ' + ratio.toFixed(1) + ' ' + getComputedStyle(el).color + ' ' + (el.id || el.className || el.parentElement.id));
  }
  return bad;
}"""


@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_texts_stand_out_in_both_modes(start, theme):
    page = start(size=(384, 740), trains=2)
    page.evaluate("(theme) => { prefs.theme = theme; applyPrefs(); trains[0].light = 100; go(trains[0], 40); }", theme)
    bad = {'main': page.evaluate(FAINT)}
    for opening, box in (("$('gear').click()", 'settings'), ("openEdit(trains[0])", 'edit'), ("$('choose').click()", 'picker'), ("openPad()", 'padbox'), ("$('play').click()", 'playbox'),
                         ("void askUser('?', { danger: true })", 'ask'), ("$('sleep').showModal()", 'sleep'), ("$('gear').click(); $('openguide').click()", 'guide'), ("openTwo(trains[0])", 'two')):
        page.evaluate(opening)
        for fold in range(max(1, page.locator(f'#{box} .fold').count())):
            page.evaluate("([box, n]) => { const all = $(box).querySelectorAll('.fold'); if (all[n]) all[n].open = true; }", [box, fold])
            bad[f'{box} {fold}'] = page.evaluate(FAINT)
        page.evaluate("document.querySelectorAll('dialog[open]').forEach((x) => x.close())")
    page.evaluate("say('x'); prefs.kid = true; applyPrefs()")
    bad['child'] = page.evaluate(FAINT)
    assert not {k: v for k, v in bad.items() if v}


def test_mode_of_the_colours(start):
    page = start()
    back = "getComputedStyle(document.body).backgroundColor"
    dark = page.evaluate(back)
    assert dark == 'rgb(15, 20, 29)' and page.evaluate("prefs.theme") == 'dark'  # nothing changes by itself
    page.click('#gear')
    page.show('[data-pref=theme]')
    page.locator('[data-pref=theme]').select_option(label='světlý')
    light = page.evaluate(back)
    assert light == 'rgb(230, 235, 243)' and page.get_attribute('meta[name=theme-color]', 'content') == '#e6ebf3'
    assert page.evaluate("getComputedStyle($('gear')).backgroundColor") == 'rgb(255, 255, 255)'
    page.reload(wait_until='commit')
    page.wait_for_function("document.body")
    assert page.evaluate(back) == light  # from the first moment
    page.wait_for_selector('#gear')
    page.click('#gear')
    page.show('[data-pref=theme]')
    page.locator('[data-pref=theme]').select_option(label='podle telefonu')
    for scheme, colour in (('dark', dark), ('light', light), ('dark', dark)):
        page.emulate_media(color_scheme=scheme)
        page.wait_for_function(f"{back} === '{colour}'")


def test_turning_off_one_train_asks_first(start):
    page = start(trains=2)
    off = "fake.log.filter((x) => x.m[0] === 2 && x.m[1] === 1).map((x) => x.n)"
    page.locator('.name').nth(1).click()
    page.click('#offone')
    assert page.evaluate("trains[1].name") in page.inner_text('#asktext')
    page.keyboard.press('Escape')
    assert page.locator('#edit').is_visible() and page.evaluate(off) == []
    page.click('#offone')
    page.click('#askyes')
    page.wait_for_function(f"{off}.length")
    assert page.evaluate(off) == [2] and page.locator('dialog[open]').count() == 0


@pytest.mark.parametrize('lang', ['en', 'cs', 'de', 'es', 'fr', 'hu', 'pl', 'pt'])
def test_menus_fit_in_every_language(start, lang):
    page = start(size=(360, 740), trains=2)
    page.evaluate("(lang) => { prefs.lang = lang; applyPrefs(); }", lang)
    wide = """(id) => [...$(id).querySelectorAll('button, summary, .field, .switch, b')].filter((x) => x.checkVisibility() && (x.scrollWidth > x.clientWidth + 1 && getComputedStyle(x).display !== 'inline'
      || x.getBoundingClientRect().right > $(id).getBoundingClientRect().right)).map((x) => x.id + ' ' + x.textContent.trim().slice(0, 40))"""
    for opening, box in (("$('gear').click()", 'settings'), ("openEdit(trains[0])", 'edit'), ("openPad()", 'padbox'), ("$('play').click(); $('offall').click()", 'ask'), ("openTwo(trains[0])", 'two')):
        page.evaluate(opening)
        for n in range(max(1, page.locator(f'#{box} .fold').count())):
            page.evaluate("([box, n]) => { const all = $(box).querySelectorAll('.fold'); if (all[n]) all[n].open = true; }", [box, n])
            assert page.evaluate("(id) => $(id).scrollWidth - $(id).clientWidth", box) <= 0 and page.evaluate(wide, box) == [], (box, n)
        page.evaluate("document.querySelectorAll('dialog[open]').forEach((x) => x.close())")


def test_no_button_is_framed_when_a_dialog_opens(start):
    """After typing on a keyboard the browser frames what has the focus, and that used to be the first button."""
    page = start()
    page.evaluate("() => { prefs.ramp = 0; void connectTrain(null); }")
    page.wait_for_selector('#picker[open]')
    page.locator('#sets .setrow').last.click()
    page.fill('#ename', 'Express')
    page.keyboard.press('End')
    page.click('#done')
    page.keyboard.press('Shift')
    for opening, box in (("openEdit(trains[0])", 'edit'), ("$('gear').click()", 'settings'), ("openDepot()", 'depot')):
        page.evaluate(f"void {opening}")
        page.wait_for_selector(f'#{box}[open]')
        assert page.evaluate("document.activeElement.tagName") == 'H2', box
        assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") == 'none', box
        page.keyboard.press('Tab')  # the keyboard still leads to the first button, and there the frame belongs
        assert page.evaluate("document.activeElement.matches('button,summary,a,select') && document.activeElement.matches(':focus-visible')"), box
        # The event comes later than the closing, and the one of the train card would close the depot, which is empty here
        page.evaluate("(box) => new Promise((done) => { $(box).addEventListener('close', () => done(), { once: true }); $(box).close(); })", box)


def test_iphone_is_led_to_the_steps(start):
    page = start(size=(340, 640))
    page.evaluate("Object.defineProperty(navigator, 'userAgent', { value: 'iPhone Safari', configurable: true }), Object.defineProperty(navigator, 'bluetooth', { value: undefined, configurable: true }), 1")
    for lang in page.evaluate('Object.keys(LANGUAGES)'):
        page.evaluate("(lang) => { prefs.lang = lang; applyPrefs(); openGuide(1); }", lang)
        link = page.locator('#gbody a.action')
        assert link.get_attribute('href').endswith(('/' if lang == 'en' else f'/{lang}/') + '#ios')
        assert 'iPhone*' in page.inner_text('#gbody') and 'beacio' in page.inner_text('#gbody') and link.inner_text().startswith('* ')
        assert page.evaluate("[$('guide'), ...document.querySelectorAll('#gbody .action')].every((x) => x.scrollWidth <= x.clientWidth + 1)"), lang
        page.evaluate("$('guide').close()")
    page.click('#add')
    assert 'beacio' in page.locator('#msg').text_content()


def test_other_browsers_without_bluetooth_say_nothing_about_iphone_steps(start):
    page = start()
    page.evaluate("Object.defineProperty(navigator, 'bluetooth', { value: undefined, configurable: true }), openGuide(1), 1")
    assert page.locator('#gbody a.action').count() == 0


def test_iphone_star_is_explained_in_every_language(start):
    page = start(size=(340, 640))
    for lang in page.evaluate('Object.keys(LANGUAGES)'):
        page.evaluate("(lang) => { prefs.lang = lang; applyPrefs(); openGuide(1); }", lang)
        assert '*' in page.inner_text('#gbody ul') and page.inner_text('#gbody .small').startswith('* ') and 'beacio' in page.inner_text('#gbody .small'), lang
        page.evaluate("$('guide').close()")


def test_every_row_of_the_play_menu_has_an_icon(start):
    page = start(size=(340, 640), trains=1)
    page.click('#play')
    assert page.locator('#playbox .fico path[d^="M"]').count() == 4  # the end of the play, together, the child mode, turning off
    left = page.evaluate("[...document.querySelectorAll('#playbox .fico')].map((x) => Math.round(x.getBoundingClientRect().left))")
    assert max(left) - min(left) <= 1, left
    text = page.evaluate("[...document.querySelectorAll('#playbox .fico + span')].map((x) => Math.round(x.getBoundingClientRect().left))")
    assert len(text) == 4 and max(text) - min(text) <= 1, text  # the texts stand under each other too
    for lang in page.evaluate('Object.keys(LANGUAGES)'):
        page.evaluate("(lang) => { prefs.lang = lang; applyPrefs(); }", lang)
        assert page.evaluate("[$('playbox'), ...document.querySelectorAll('#playbox .setrow, #playbox .field')].every((x) => x.scrollWidth <= x.clientWidth + 1)"), lang
