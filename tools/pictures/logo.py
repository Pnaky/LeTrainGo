"""Draws the Le Train Go logo as outlines: an orange discharge, a fast white GO, a lightning bolt through the wheel."""
import sys, math, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F=TTFont(sys.argv[1]) # Figtree Black, for example figtree-latin-900-normal.woff2 from the npm package @fontsource/figtree
gs=F.getGlyphSet(); cm=F.getBestCmap(); K=.24 # slant
def text(t,x,y,w,track=0,h=1.0):
    adv=[gs[cm[ord(c)]].width for c in t]; tot=sum(adv)+track*(len(t)-1); s=w/tot; X=x; out=''
    for c,a in zip(t,adv):
        p=SVGPathPen(gs,lambda v:('%.1f'%v).rstrip('0').rstrip('.')); gs[cm[ord(c)]].draw(TransformPen(p,(s,0,s*h*K,-s*h,X,y))); out+=p.getCommands(); X+=(a+track)*s
    return out
def skp(d,y0): # slants absolute paths given as lists around the line y0
    return ''.join(c+' '.join('%.1f %.1f'%(x-(y-y0)*K,y) for x,y in p) for c,*p in d)
def ring(cx,cy,rx,ry,k=.5523):
    return [('M',(cx+rx,cy)),('C',(cx+rx,cy+ry*k),(cx+rx*k,cy+ry),(cx,cy+ry)),('C',(cx-rx*k,cy+ry),(cx-rx,cy+ry*k),(cx-rx,cy)),('C',(cx-rx,cy-ry*k),(cx-rx*k,cy-ry),(cx,cy-ry)),('C',(cx+rx*k,cy-ry),(cx+rx,cy-ry*k),(cx+rx,cy)),('Z',)]
P=lambda pts:'M'+'L'.join('%.1f %.1f'%p for p in pts)+'Z'
INK='#14100e'
# the whole plate is one wide lightning bolt, the wheel has a small one inside
PLATE=[(82,16),(312,16),(287,98),(316,98),(262,226),(16,226),(44,136),(14,136)]
BOLT=[(231,92),(180,152),(206,152),(176,219),(246,137),(217,137),(256,92)]
def mark():
    y=206; g=text('G',42,y,118,0,1.0); cx,cy,rx,ry=209,160,52,49
    o=skp(ring(cx,cy,rx,ry),y); lt=text("LE TRAIN",72,79,216,10); c='stroke-linejoin="round"'
    s=f'<path d="{P(PLATE)}" fill="{INK}" stroke="{INK}" stroke-width="22" {c}/><path d="{P(PLATE)}" fill="url(#e)" stroke="url(#e)" stroke-width="5" {c}/>'
    s+=f'<path d="{g}{o}" fill="{INK}" stroke="{INK}" stroke-width="15" {c}/><path d="{lt}" fill="#fff"/>'
    s+=f'<path d="{g}{o}" fill="#fff"/><path d="{skp(ring(cx,cy,25,23),y)}" fill="{INK}"/><path d="{P(BOLT)}" fill="{INK}" stroke="{INK}" stroke-width="13" {c}/><path d="{P(BOLT)}" fill="#ffd400" stroke="#ffd400" stroke-width="1.5" {c}/>'
    return s
DEF='<defs><radialGradient id="e" gradientUnits="userSpaceOnUse" cx="190" cy="120" r="190"><stop offset="0" stop-color="#ffb400"/><stop offset=".45" stop-color="#ff7a00"/><stop offset=".8" stop-color="#f94800"/><stop offset="1" stop-color="#e3000f"/></radialGradient><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7b0"/><stop offset=".5" stop-color="#ffd800"/><stop offset="1" stop-color="#ff9a00"/></linearGradient></defs>'
svg=lambda inner,vb:f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><title>Le Train Go</title>{DEF}{inner}</svg>\n'
open('logo.svg','w').write(svg(mark(),'0 2 330 238'))
open('tab.svg','w').write(svg(mark(),'0 -44 330 330')) # transparent square, site/img/icon.png and site/favicon.ico
open('icon.svg','w').write(svg('<rect width="512" height="512" fill="#006cb7"/><g transform="translate(26 84) scale(1.4)">'+mark()+'</g>','0 0 512 512'))
open('icon-round.svg','w').write(svg('<rect width="512" height="512" fill="#006cb7"/><g transform="translate(87.9 132.6) scale(1.019)">'+mark()+'</g>','0 0 512 512')) # fits into the round mask of Android
