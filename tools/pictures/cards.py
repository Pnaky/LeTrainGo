"""Share picture and README banner: the main picture with the blue corner."""
import base64,sys
from playwright.sync_api import sync_playwright
import pathlib; R=str(pathlib.Path(__file__).resolve().parents[2])+'/'; u=lambda f,t:'data:'+t+';base64,'+base64.b64encode(open(R+f,'rb').read()).decode()
def html(w,h,pos): return f'''<body style="margin:0;width:{w}px;height:{h}px;position:relative;overflow:hidden"><img src="{u('site/img/hero.webp','image/webp')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:0 {pos}%"><div style="position:absolute;left:0;top:0;background:#006cb7;padding:20px 74px 20px 40px;clip-path:polygon(0 0,100% 0,calc(100% - 26px) 52%,calc(100% - 4px) 52%,calc(100% - 30px) 100%,0 100%)"><img src="{u('site/img/logo.svg','image/svg+xml')}" style="display:block;height:{int(h*.27)}px"></div>'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for f,w,h,pos in (('site/img/share.jpg',1200,630,58),('docs/images/banner.jpg',1600,640,60)):
        g=b.new_page(viewport={'width':w,'height':h}); g.set_content(html(w,h,pos)); g.wait_for_timeout(500); g.screenshot(path=R+f,type='jpeg',quality=86)
    b.close()
