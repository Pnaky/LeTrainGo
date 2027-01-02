"""Pictures of the blog articles that are not on the home page: site/img/tiles/*.webp, 820 x 360.

python tools/pictures/tiles.py [name]

The landscape, the rails and the trains are the same as in the tiles of the home page, which come from the video about the features.
"""
import io
import pathlib
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import drawings  # noqa: E402

OUT = ROOT / 'site/img/tiles'
INK, YELLOW = '#14100e', '#ffd400'
STYLE = """
@font-face{font-family:Figtree;src:url(/fonts/figtree-latin-wght-normal.woff2);font-weight:300 900}
*{box-sizing:border-box}body{margin:0;width:1640px;height:720px;overflow:hidden;position:relative;background:#006cb7;color:#14100e;font-family:Figtree}
#trees{position:absolute;left:-340px;width:2400px;bottom:128px;height:128px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 700 150' fill='%23005c9e'%3E%3Cpath d='M0 150V112Q90 70 190 104T400 92T600 108T700 112V150z'/%3E%3Cpath d='M90 24l44 84H46zM300 40l36 70h-72zM520 14l48 90h-96z'/%3E%3C/svg%3E") 0 0/598px 128px repeat-x}
#floor{position:absolute;inset:auto 0 0;height:128px;background:#00497d}
#tie{position:absolute;inset:auto 0 29px;height:22px;background:repeating-linear-gradient(90deg,#9fb6cc 0 20px,transparent 20px 50px)}#rail{position:absolute;inset:auto 0 44px;height:7px;background:#fff}
.train{position:absolute;bottom:48px}.card{position:absolute;border-radius:40px;background:#1b2230;color:#fff;box-shadow:0 26px 51px #0006}
.word{position:absolute;color:#fff;font-weight:900;font-style:italic;line-height:1;-webkit-text-stroke:20px #14100e;paint-order:stroke fill;white-space:nowrap}
svg{display:block;overflow:visible}
"""
LAND = '<div id="trees"></div><div id="floor"></div><div id="tie"></div><div id="rail"></div>'


def paint(art, c):
    return art.replace('{c}', c).replace('{d}', drawings.shade(c, .72)).replace('{e}', drawings.shade(c, .75))


def train(number, left, width, color=None, view=None):
    art = next(s[2] for s in drawings.SETS if s[1] == number)
    return f'<svg class="train" style="left:{left}px;width:{width}px" viewBox="{view or "-54 -9 372 66"}">{paint("".join(art("{c}")), color or drawings.COLORS[number])}</svg>'


def hub():
    stud = ''.join(f'<path d="M{x} 92v-16h46v16z" fill="#c9d1db"/>' for x in (54, 114, 174, 234, 294, 354))
    return (f'<svg style="position:absolute;left:330px;top:120px;width:620px" viewBox="0 0 460 310"><g stroke="{INK}" stroke-width="9" stroke-linejoin="round">{stud}'
            '<rect x="30" y="92" width="400" height="92" rx="12" fill="#e6ebf3"/><rect x="30" y="184" width="400" height="118" rx="12" fill="#7d8797"/><rect x="62" y="214" width="92" height="58" rx="9" fill="#2a3142"/><rect x="306" y="214" width="92" height="58" rx="9" fill="#2a3142"/>'
            '<rect x="186" y="112" width="88" height="52" rx="16" fill="#4caf50"/></g><path d="M214 128a20 20 0 1 0 32 0M230 120v18" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>'
            f'<div class="word" style="left:1040px;top:96px;font-size:470px;color:{YELLOW};-webkit-text-stroke-width:34px">?</div>')


def versions():
    colors, out = ('#e3000f', YELLOW, '#5db5ec', '#ff7a00', '#4caf50'), ''
    for n in range(11):
        x = 142 + n * 124
        out += f'<g fill="{colors[n % 5]}" stroke="{INK}" stroke-width="7" stroke-linejoin="round">' + ''.join(f'<path d="M{x + 14 + k * 50} {672 - 50 * (n + 1)}v-15h32v15z"/>' for k in (0, 1)) + ''.join(f'<rect x="{x}" y="{672 - 50 * (row + 1)}" width="110" height="50"/>' for row in range(n + 1)) + '</g>'
    return f'<svg style="position:absolute;inset:0" viewBox="0 0 1640 720">{out}</svg><div class="word" style="left:128px;top:478px;font-size:120px">1.0</div><div class="word" style="left:1110px;top:36px;font-size:120px">1.10</div>'


def numbers():
    return train('60336', 130, 1380, '#ff9446') + ''.join(f'<div class="word" style="left:{x}px;top:170px;font-size:230px;color:{YELLOW}">{n}</div>' for n, x in ((1, 250), (2, 580), (3, 905)))


def sketch():
    art = next(s[2] for s in drawings.SETS if s[1] == '60337')
    lines = paint(''.join(art('{c}')), '#ffffff')
    lines = lines.replace('<path', '<path class="l"').replace('<rect', '<rect class="l"').replace('<circle', '<circle class="l"')
    return ('<style>.l{fill:none!important;stroke:#3d4b5e;stroke-width:1.3px}</style>'
            '<div style="position:absolute;left:180px;top:44px;width:1000px;height:330px;rotate:-3deg;background:repeating-linear-gradient(#fff 0 40px,#d5e4f3 40px 43px);border-radius:10px;box-shadow:0 26px 51px #0006">'
            f'<svg style="width:880px;margin:64px 0 0 50px" viewBox="-54 -9 372 66">{lines}</svg></div>'
            '<svg style="position:absolute;left:1210px;top:150px;width:250px" viewBox="0 0 250 260"><path d="M10 30C150 20 200 90 190 210M140 160l50 56 44-62" fill="none" stroke="#ffd400" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            + train('60337', 560, 900, '#97d163'))


def curve():
    grid = ''.join(f'<path d="M70 {y}H860" stroke="#33415a" stroke-width="4"/>' for y in (80, 160, 240))
    dots = ((230, 320), (290, 196), (385, 130), (480, 92), (575, 66), (670, 52), (765, 42), (850, 36))
    path = 'M' + 'L'.join(f'{x} {y}' for x, y in dots)
    return (f'<div class="card" style="left:130px;top:42px;width:930px;height:392px"><svg viewBox="0 0 930 392" style="width:930px">{grid}<path d="M70 30V322H870" fill="none" stroke="#9db0c8" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="{path}" fill="none" stroke="#ff6b6b" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="13" fill="#fff" stroke="#ff6b6b" stroke-width="7"/>' for x, y in dots) + '</svg></div>'
            + train('10874', 560, 1010))


def eight():
    sets = '60337 60198 10277 60336 60470 71044 60197 60509'.split()
    return '<div style="position:absolute;inset:34px 92px 92px;display:grid;grid-template-columns:repeat(4,1fr);gap:22px">' + ''.join(
        f'<div class="card" style="position:static;display:grid;place-items:center;border:7px solid {drawings.COLORS[n]}"><svg style="width:94%" viewBox="{drawings.loco_view(i, x)}">{paint(art("{c}")[1], drawings.COLORS[n])}</svg></div>'
        for i, n, art, x, _ in sorted((s for s in drawings.SETS if s[1] in sets), key=lambda s: sets.index(s[1]))) + '</div>'


def bytes_():
    return (f'<div class="card" style="left:150px;top:84px;width:1340px;padding:54px 70px 60px;font-weight:800;font-size:104px;line-height:1.25;font-variant-numeric:tabular-nums;color:#9db0c8;white-space:nowrap">08 00 81 00 11 51 00 <b style="color:{YELLOW}">28</b>'
            '<div style="display:flex;align-items:center;gap:34px;margin-top:26px;color:#fff;font-size:72px;line-height:1">▶ 40<span style="flex:1;height:26px;border-radius:13px;background:linear-gradient(90deg,#33415a 50%,#97d163 50% 70%,#33415a 70%);position:relative"><i style="position:absolute;left:70%;top:-26px;width:78px;height:78px;margin-left:-39px;border-radius:50%;background:#fff;border:16px solid #97d163"></i></span></div></div>'
            + train('60337', 620, 900, '#97d163'))


PICTURES = {'hub': hub, 'versions': versions, 'numbers': numbers, 'sketch': sketch, 'curve': curve, 'eight': eight, 'bytes': bytes_}


def main(names):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1640, 'height': 720})
        font = ROOT / 'site/fonts/figtree-latin-wght-normal.woff2'
        page.route('http://tiles/**', lambda r: r.fulfill(path=font) if r.request.url.endswith('woff2') else r.fulfill(body='<!DOCTYPE html>', content_type='text/html'))
        for name in names or PICTURES:
            page.goto('http://tiles/')
            page.set_content(f'<style>{STYLE}</style>{LAND}{PICTURES[name]()}')
            page.evaluate('document.fonts.ready')
            picture = Image.open(io.BytesIO(page.screenshot())).convert('RGB').resize((820, 360), Image.LANCZOS)
            picture.save(OUT / f'{name}.webp', quality=86, method=6)
        browser.close()


if __name__ == '__main__':
    main(sys.argv[1:])
