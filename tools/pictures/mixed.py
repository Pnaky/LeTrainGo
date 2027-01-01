"""Screens of a phone with DUPLO, City and other trains and the remote control, for the home page: the real app with simulated hubs."""
import functools,http.server,io,pathlib,threading
ROOT=pathlib.Path(__file__).resolve().parents[2]
from PIL import Image
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(ROOT/'site/play'))); threading.Thread(target=srv.serve_forever,daemon=True).start()
HUBS=(ROOT/'tests/fake_hub.js').read_text(encoding='utf-8').replace('__REMEMBER__','false')+"\nlocalStorage.setItem('vlaky-guide','1');"
TRAINS=[('10874',40,82,4),('60337',60,77,2),('10875',30,91,1),('71044',0,64,3)] # set, speed, battery, color
with sync_playwright() as p:
    b=p.chromium.launch()
    for loc,tag in (('cs-CZ','cs'),('en-US','en')):
        c=b.new_context(viewport={'width':384,'height':704},device_scale_factor=2,locale=loc); c.add_init_script(HUBS); g=c.new_page(); g.route(lambda u:'127.0.0.1' not in u,lambda x:x.abort()); g.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
        g.evaluate('fake.duplo={1:0,3:0};newsSeen=true;drawNews()')
        for i,(kind,*_) in enumerate(TRAINS):
            g.evaluate('connectTrain(null)'); g.wait_for_function(f"document.querySelectorAll('.card:not(.offline)').length==={i+1}"); g.locator('#sets .setrow',has_text=kind).click(); g.click('#done')
        g.evaluate('fake.pick=9;connectTrain(null)'); g.wait_for_function('pad&&pad.connected&&pad.led!==null')
        for i,(_,speed,battery,color) in enumerate(TRAINS): g.evaluate('([i,s,l,c])=>{trains[i].battery=l;trains[i].color=c;setSpeed(trains[i],s)}',[i,speed,battery,color])
        g.evaluate("trains[1].light=100;trains.forEach(render);drawPad();say('');document.activeElement.blur()"); g.wait_for_timeout(1600)
        i=Image.open(io.BytesIO(g.screenshot())).convert('RGB'); i.resize((560,round(i.height*560/i.width)),Image.LANCZOS).save(ROOT/f'site/img/mixed-{tag}.webp',quality=86,method=6)
    b.close()
