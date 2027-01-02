"""The link preview site/img/share.jpg, 1200 x 630: the first picture of the home page with the phone.

python tools/languages.py && python tools/pictures/share.py
"""
import functools
import http.server
import io
import pathlib
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parents[2] / 'site'
LOOK = """
header,.ask,.bar,#ride,.over p,.corner>div,.facts{display:none!important}
.hero{--u:.735px!important;height:630px!important;min-height:0}.corner{inset:34px auto auto 44px;padding:0}#big{visibility:visible!important;width:350px!important}.over{right:60px}
"""


def main():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 1200, 'height': 630}, locale='en-US', reduced_motion='reduce', device_scale_factor=2)
        page.goto(f'http://127.0.0.1:{server.server_port}/?h=13')
        page.add_style_tag(content=LOOK)
        page.evaluate("dispatchEvent(new Event('resize'))")
        for card, speed in ((0, 6), (1, 4)):  # the trains are on their way
            for _ in range(speed):
                page.frame_locator('#app iframe').locator('.fwd').nth(card).click()
            page.frame_locator('#app iframe').locator('.lamp').nth(card).click()
        page.wait_for_timeout(300)
        page.evaluate("document.activeElement.blur()")
        page.wait_for_timeout(900)
        picture = Image.open(io.BytesIO(page.screenshot())).convert('RGB').resize((1200, 630), Image.LANCZOS)
        picture.save(SITE / 'img/share.jpg', quality=88, optimize=True, progressive=True)
        browser.close()


if __name__ == '__main__':
    main()
