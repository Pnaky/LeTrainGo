import pathlib; HERE=str(pathlib.Path(__file__).parent)+'/'; ROOT=str(pathlib.Path(__file__).resolve().parents[2])+'/'
import http.server,threading,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
R=ROOT; O=HERE+'app/'
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R+'site/play')); threading.Thread(target=srv.serve_forever,daemon=True).start()
F=open(R+'tests/fake_hub.js').read().replace('__REMEMBER__','false')
NAMES={'cs-CZ':['Expres','Nákladní','Polární','Honička','Parní','Přístavní'],'en-US':['Express','Freight','Arctic','Police','Steam','Harbor']}
with sync_playwright() as p:
    b=p.chromium.launch()
    for loc,tag in (('cs-CZ','cs'),('en-US','en')):
        c=b.new_context(viewport={'width':384,'height':836},device_scale_factor=2,locale=loc); c.add_init_script(F); g=c.new_page(); g.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); g.wait_for_timeout(400)
        T="document.querySelector('h1').textContent='Le Train Go'"
        g.evaluate(T); g.evaluate('document.activeElement.blur()'); g.screenshot(path=O+f'guide-{tag}.png'); g.click('#gprev')
        kinds=[0,2,7,8,5,4]; sp=[60,0,-30,0,40,0]; bat=[82,77,64,18,91,55]
        def add(i):
            g.evaluate('connectTrain(null)'); g.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length==={i+1}")
            g.evaluate("([i,n,k,s,l])=>{const t=trains[i];t.name=n;t.set=SETS[k].id;t.battery=l;setSpeed(t,s)}",[i,NAMES[loc][i],kinds[i],sp[i],bat[i]])
        for i in range(4): add(i)
        g.evaluate("trains[0].light=100;render(trains[0]);say('')"); g.wait_for_timeout(1300); g.screenshot(path=O+f'phone-{tag}.png')
        g.click('#gear'); g.wait_for_timeout(100); g.screenshot(path=O+f'settings-{tag}.png'); g.locator('#settings .closer').click()
        for i in (4,5): add(i)
        g.set_viewport_size({'width':1280,'height':760}); g.wait_for_timeout(900); g.screenshot(path=O+f'tablet-{tag}.png')
    b.close()
