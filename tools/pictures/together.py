"""Screens of three devices that play together, for the website: the real app with simulated hubs, messages passed as in the tests."""
import functools,http.server,io,pathlib,sys,threading
ROOT=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'tests'))
from PIL import Image
from playwright.sync_api import sync_playwright
from test_together import Relay
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(ROOT/'site/play'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); URL=f'http://127.0.0.1:{srv.server_port}/index.html'
HUBS=(ROOT/'tests/fake_hub.js').read_text(encoding='utf-8').replace('__REMEMBER__','false')+"\nlocalStorage.setItem('vlaky-guide','1');"
KINDS=['60337','71044','10277','60470']
with sync_playwright() as p:
    b=p.chromium.launch()
    for loc,tag in (('cs-CZ','cs'),('en-US','en')):
        relay=Relay()
        def device(w,h):
            c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,locale=loc); c.add_init_script(HUBS); g=c.new_page(); g.route(lambda u:'127.0.0.1' not in u,lambda x:x.abort()); return relay.join(g)
        host=device(384,780); host.goto(URL); host.evaluate('newsSeen=true;drawNews()')
        for i,kind in enumerate(KINDS):
            host.evaluate('connectTrain(null)'); host.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length==={i+1}"); host.locator('#sets .setrow',has_text=kind).click(); host.click('#done')
        host.evaluate('openFamily()'); host.wait_for_function("document.getElementById('fcode').textContent.length===7"); code=host.inner_text('#fcode').replace(' ','')
        def join(w,h,face,trains,adult=False):
            g=device(w,h); g.goto(URL+'#'+code); g.locator('.avatars button').nth(face).click(); g.wait_for_selector('.gtrains')
            if adult: host.locator('.man.open .segs button').nth(1).click(); g.wait_for_function('self().adult')
            for n in trains: g.locator('.gtrains button').nth(n).click(); g.wait_for_function(f"document.querySelectorAll('.gtrains button')[{n}].getAttribute('aria-pressed')==='true'")
            g.click('#gready'); return g
        child=join(384,780,2,[0]); adult=join(820,1180,1,[1,2],True)
        host.click('#family .closer'); child.click('#gfwd'); child.click('#gfwd'); adult.locator('input[type=range]').nth(0).fill('60'); host.locator('input[type=range]').nth(3).fill('30'); adult.locator('.lamp').first.click()
        host.evaluate("say('')"); host.wait_for_timeout(1800)
        for g,name,width in ((child,'child',560),(host,'main',560),(adult,'adult',900)):
            g.evaluate('document.activeElement.blur()'); i=Image.open(io.BytesIO(g.screenshot())).convert('RGB'); i.resize((width,round(i.height*width/i.width)),Image.LANCZOS).save(ROOT/f'site/img/together-{name}-{tag}.webp',quality=86,method=6)
    b.close()
