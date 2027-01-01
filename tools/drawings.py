"""Generates the train drawings in site/play/index.html, and the locomotive on the control and the icons of the kinds of trains in site/index.html.

The drawings are original and simplified by train type, not copies of real sets. Every train faces right (forward ▶).
Coordinates: rails at y = 54, the locomotive ends around x = 310, wagons continue to the left. All trains share one scale.
The train color stays in the output as {c} (with darker shades {d} and {e}) and the app fills it in.

    python tools/drawings.py          write the drawings into the app and the website
    python tools/drawings.py --check  only verify that they are up to date
"""
import json
import pathlib
import re
import sys

import duplo

APP = pathlib.Path(__file__).parent.parent / 'site' / 'play' / 'index.html'
SITE = APP.parent.parent / 'index.html'
# light body, windows, chassis, metal, headlights
L,W,K,G,Y='#e6ebf3','#1d2a3d','#46566f','#93a2b8','#ffe9a8'
def shade(h,f):
    if h=='{c}': return {.72:'{d}',.75:'{e}'}[f]
    return '#'+''.join('%02x'%int(int(h[i:i+2],16)*f) for i in (1,3,5))
R=lambda x,y,w,h,f,r=0:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"></rect>'
P=lambda d,f:f'<path d="{d}" fill="{f}"></path>'
S=lambda d,c,w=2:f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"></path>'
def wheel(x,r=5): return f'<circle cx="{x}" cy="{54-r}" r="{r}" fill="{G}"></circle><circle cx="{x}" cy="{54-r}" r="{r*.42:.1f}" fill="{W}"></circle>'
def bogies(x,w,o=12): return ''.join(wheel(a) for a in (x+o-5,x+o+7,x+w-o-7,x+w-o+5))
def link(x): return R(x-4,42,8,3,K)
def coach(x,w,c):
    n=int((w-26)//13); win=''.join(R(x+13+i*13,22,9.5,9,W,2) for i in range(n))
    return R(x,15,w,30,L,4)+R(x,35,w,6,c)+R(x+3,20,6,24,shade(c,.75),1.5)+R(x+w-9,20,6,24,shade(c,.75),1.5)+win+R(x+4,45,w-8,3,K)+bogies(x,w)
def flat(x,w): return R(x,42,w,5,K,1)+bogies(x,w)
def container(x,y,w,h,f):
    d=shade(f,.8); return R(x,y,w,h,f,1.5)+''.join(R(x+4+i*6,y+4,2,h-8,d) for i in range(int((w-6)//6)))
def car(x,y,f): return P(f'M{x} {y} v-4 q0 -2 3 -2 l3 -4 h8 l4 4 q4 0 4 3 v3 z',f)+P(f'M{x+5} {y-6} l2 -3 h5 l2 3 z',W)+f'<circle cx="{x+5}" cy="{y}" r="2.2" fill="{W}"></circle><circle cx="{x+17}" cy="{y}" r="2.2" fill="{W}"></circle>'
def frame(x,y,w,h): return R(x,y,w,h,G,1.5)+R(x+3,y+3,w-6,h-6,W)
def tractor(x,y): return P(f'M{x+7} {y-3} v-10 h8 l2 5 h6 v5 Z','#ff6b6b')+P(f'M{x+9} {y-8} v-3 h4 l1 3 Z',W)+f'<circle cx="{x+8}" cy="{y-4}" r="4" fill="{K}"></circle><circle cx="{x+8}" cy="{y-4}" r="1.6" fill="{Y}"></circle><circle cx="{x+20}" cy="{y-2.5}" r="2.5" fill="{K}"></circle>'
def engine(x,y): return R(x,y-9,11,9,'#f5c542',1.5)+R(x+2,y-12,7,4,L,1)+R(x+2,y-6,7,3,G,1)
def pantograph(x,y=15): return R(x,y-2,15,2,G)+S(f'M{x+7} {y-2} l6 -4 l-6 -4 M{x+2} {y-10.5} h10',G,1.8)
def low_floor(x,w,c): # low-floor coach: lowered middle with double doors
    d=shade(c,.75); m=x+w/2
    return P(f'M{x} 44 V19 q0 -4 4 -4 H{x+w-4} q4 0 4 4 V44 H{x+w-23} l-3 5 H{x+26} l-3 -5 Z',L)+R(x,35,w,5,c)+R(m-9,20,8.5,28,d,1.5)+R(m+.5,20,8.5,28,d,1.5)+R(m-7,23,4.5,11,W,1)+R(m+2.5,23,4.5,11,W,1)+''.join(R(a,22,11,9,W,2) for a in (x+6,x+20,x+w-31,x+w-17))+bogies(x,w,9)
# Every function returns (wagons, locomotive). One scale for all trains: 1 cm of the real model = 4 units,
# the front of the train ends around x = 312.
def express(c): # 86 cm: 32 + 26 + 26
    d=shade(c,.72)
    loco=pantograph(200)+P('M184 45 V19 q0 -4 4 -4 H256 C281 15 300 28 313 40 q3 5 -3 5 Z',c)+P('M184 36 H306 q7 4 6 6 q0 3 -4 3 H184 Z',d)+P('M260 19 C273 20 284 26 291 32 H266 q-6 0 -6 -5 Z',W)+''.join(R(192+i*13,22,9.5,9,W,2) for i in range(5))+R(302,38,7,3,Y,1.5)+R(188,45,116,3,K)+bogies(184,116,13)
    return low_floor(-38,104,c)+link(69)+low_floor(72,104,c)+link(179),loco
def passenger(c): # 68 cm: 26 + 20 + 20
    d=shade(c,.72)
    loco=pantograph(214)+P('M196 45 V19 q0 -4 4 -4 H278 q5 0 8 4 L298 34 q2 3 2 7 q0 4 -4 4 Z',c)+R(196,35,74,6,L)+P('M276 19 h2 q3 0 5 3 l8 11 h-15 q-3 0 -3 -3 v-8 q0 -3 3 -3 Z',W)+R(258,20,7,24,d,1.5)+''.join(R(202+i*13,22,9.5,9,W,2) for i in range(4))+R(291,38,7,3,Y,1.5)+R(200,45,96,3,K)+bogies(196,102,13)
    return coach(16,82,c)+link(102)+coach(106,82,c)+link(192),loco
def freight(c): # 91 cm: 26 + 16 + 26 + 16
    d=shade(c,.72)
    gondola=R(-42,15,14,9,'#b98556',1)+R(-24,15,14,9,'#97d163',1)+flat(-52,63)+P('M-51 22 H10 L8 43 H-49 Z','#45c4d6')+''.join(R(-41+i*12,24,2,17,shade('#45c4d6',.75)) for i in range(4))
    carrier=flat(18,102)+R(46,43,46,6,K,1)+S('M38 42 L48 26 M100 42 L90 26',G,2.5)+R(20,24,98,3,G,1)+car(26,23,'#ff6b6b')+car(84,23,'#6ea8ff')+car(57,43,'#f5c542')
    box=flat(128,65)+R(131,17,59,25,'#ff9446',1.5)+R(136,21,22,18,W,1)+R(163,21,22,18,W,1)+R(139,32,12,7,'#b98556',1)+R(170,30,8,9,'#97d163',1)
    loco=pantograph(222)+pantograph(271)+P('M201 45 V31 C201 20 208 15 218 15 H290 C300 15 307 20 307 31 V41 q0 4 -4 4 Z',c)+R(201,37,106,5,L)+P('M205 31 C205 23 211 19 218 19 V31 Z M303 31 C303 23 297 19 290 19 V31 Z',W)+R(222,19,8,16,d,1.5)+R(278,19,8,16,d,1.5)+''.join(R(236+i*7.5,21,4,12,d,1) for i in range(5))+R(299,38,6,3,Y,1.5)+R(206,45,96,3,K)+bogies(202,104,14)
    return gondola+link(14)+carrier+link(124)+box+link(197),loco
def logs(c): # 82 cm: 27 + 22 + 18 + 15
    d=shade(c,.72)
    pile=''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#b98556"></circle><circle cx="{x}" cy="{y}" r="2" fill="#7d5533"></circle>' for x,y in [(-31+i*10.5,37) for i in range(5)]+[(-26+i*10.5,28) for i in range(4)]+[(-21+i*10.5,19) for i in range(3)])
    crane=flat(106,88)+R(142,36,28,6,G,1)+R(150,20,22,16,'#6ea8ff',2)+R(161,23,7,7,W,1)+S('M153 24 L116 9',L,3.5)+S('M116 9 V25 q0 4 3 3',G,1.5)
    loco=pantograph(220)+pantograph(270)+P('M201 45 V32 q0 -2 2 -2 h6 L215 17 q1 -2 3 -2 H290 q2 0 3 2 L299 30 h6 q2 0 2 2 V42 q0 3 -3 3 Z',c)+R(201,38,106,4,L)+P('M213 30 L218 19 h6 V30 Z M295 30 L290 19 h-6 V30 Z',W)+R(228,19,7,16,d,1.5)+R(273,19,7,16,d,1.5)+R(239,19,30,15,d,1)+''.join(R(241,21.5+i*3.6,26,1.6,c) for i in range(4))+R(300,33,5,3,Y,1.5)+R(206,45,96,3,K)+bogies(202,104,14)
    return flat(-40,60)+S('M-37 42 V16 M17 42 V16',G,2)+pile+link(24)+flat(28,72)+container(30,18,33,24,'#ff6b6b')+container(65,18,33,24,'#aab6c8')+link(103)+crane+link(197),loco
def harbor(c): # 53 cm: 15 + 18 + 18
    d=shade(c,.72)
    loco=R(244,26,52,18,c,3)+P('M258 44 V13 q0 -3 3 -3 H279 q3 0 3 3 V44 Z',d)+R(254,8,32,4,c,2)+R(262,15,16,11,W,1.5)+R(248,30,2.5,9,d)+R(252,30,2.5,9,d)+R(285,30,2.5,9,d)+R(289,30,2.5,9,d)+R(293,27,4,3,Y,1.5)+R(240,42,60,6,K,1)+P('M242 42 h5 l-4 6 h-3 v-3 Z M293 42 h5 l-4 6 h-5 Z',Y)+wheel(254,5.5)+wheel(286,5.5)
    return flat(78,72)+container(80,18,33,24,'#aab6c8')+frame(115,18,33,24)+f'<g transform="translate(-4 0)">{tractor(123,39)}</g>'+link(154)+flat(160,72)+frame(162,18,33,24)+engine(172,39)+container(197,18,33,24,L)+link(236),loco
def steam(c):
    d=shade(c,.72)
    loco=R(208,20,28,25,c,2)+R(204,15,36,5,d,2)+R(213,24,15,10,W,1.5)+R(234,23,58,17,d,4)+R(286,21,11,21,'#6b7d98',3)+''.join(R(248+i*14,23,2.5,17,G) for i in range(3))+P('M276 23 L274 11 h12 L284 23 Z','#6b7d98')+R(272,9,16,3.5,G,1)+P('M252 23 q0 -7 6 -7 q6 0 6 7 Z',G)+f'<circle cx="297.5" cy="27" r="3" fill="{Y}"></circle>'+R(208,42,92,4,K)+P('M298 44 h6 l8 9 h-14 Z',c)+wheel(222,8)+wheel(242,8)+wheel(262,8)+wheel(281,5)+wheel(293,5)+S('M222 46 H262',L,2)
    smoke=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{L}" opacity="{o}"></circle>' for x,y,r,o in ((272,4,3.5,.75),(262,1,4.5,.5),(249,-1,5.5,.3)))
    parlor=R(-12,16,64,29,c,2)+R(-22,12,84,4.5,d,2)+R(-8,9,56,4,d,1.5)+''.join(R(-7+i*11.5,20,8.5,10,W,1.5) for i in range(5))+R(-12,34,64,2.5,L)+S('M-19 16 V44 M59 16 V44 M-19 34 H-12 M52 34 H59',G,1.8)+R(-21,44,82,3.5,K)+bogies(-20,80)
    open_car=S('M71 16 V44 M97 16 V44 M119 16 V44 M145 16 V44',G,2)+R(70,32,28,12,c,1.5)+R(118,32,28,12,c,1.5)+R(74,27,20,5,'#b98556',1)+R(122,27,20,5,'#b98556',1)+P('M66 17 q1 -8 9 -8 H141 q8 0 9 8 Z',L)+R(66,15,84,3,c,1)+R(68,44,80,3.5,K)+bogies(68,80)
    return parlor+link(64)+open_car+link(152)+P('M156 45 V24 h40 V45 Z',c)+P('M159 24 q5 -8 11 -5 q7 -5 12 0 q7 -2 11 5 Z','#6b7d98')+R(156,38,40,3,L)+R(158,45,36,3,K)+bogies(156,40,10)+link(200),smoke+loco

def police(c):
    d=shade(c,.72); y='#f5c542'
    empty=flat(-22,58)+R(-20,38,10,4,y,1)+R(24,38,10,4,y,1)+S('M-6 42 V34 H18 V42',G,2)
    cell=flat(44,62)+R(48,18,54,24,'#aab6c8',2)+R(48,16,54,5,d,1.5)+R(48,34,54,3,c)+''.join(R(54+i*16,23,11,9,W,1)+''.join(R(55.5+i*16+k*3.4,23,1.2,9,G) for k in range(3)) for i in range(3))
    safe=flat(114,66)+S('M120 42 L128 18 H166 L174 42',G,3)+R(134,24,26,18,'#4f8f63',2)+f'<circle cx="147" cy="33" r="5" fill="{L}"></circle><circle cx="147" cy="33" r="1.8" fill="{K}"></circle>'+R(116,40,62,2.5,y)
    loco=R(200,19,66,24,c,2)+''.join(R(204+i*7,24,4,13,d) for i in range(5))+R(196,40,112,3,y)+R(202,14,40,5,K,1.5)+''.join(f'<circle cx="{x}" cy="14" r="4" fill="{G}"></circle><circle cx="{x}" cy="14" r="1.6" fill="{K}"></circle>' for x in (209,220,231))+P('M250 43 V15 q0 -3 3 -3 H276 q3 0 4 3 L284 24 H296 q5 0 6 5 L304 40 V43 Z',L)+P('M240 43 L254 19 V43 Z',d)+P('M272 15 h3 q2 0 3 2 l2.500 7 H270 V17 q0 -2 2 -2 Z',W)+R(257,16,9,8,W,1.5)+R(253,9,14,3,K,1)+R(296,31,5,3,Y,1.5)+R(200,43,104,4,K,1)+P('M302 43 h5 l3 8 h-8 Z',K)+S('M206 39 V33 H246',G,1.3)+bogies(200,102,14)
    return empty+link(40)+cell+link(110)+safe+link(187),loco
def crocodile(c):
    d=shade(c,.72)
    def hood(x,m): # sloped hood, m = 1 towards the right end
        q=lambda a: x+a if m>0 else x+66-a
        return P(f'M{q(0)} 40 V22 L{q(46)} 26 L{q(62)} 31 V40 Z',c)+''.join(P(f'M{q(8+i*9)} 27 h{4*m} v9 h{-4*m} Z',d) for i in range(5))+R(min(q(0),q(66)),40,66,4,'#6b7d98',1)+R(min(q(58),q(62)),33,4,3,Y,1)+''.join(wheel(q(a),7.5) for a in (13,31,49))+S(f'M{q(13)} 46.5 H{q(49)}',L,2)+wheel(q(62),4)
    cab=P('M131 43 V18 q0 -3 3 -3 H186 q3 0 3 3 V43 Z',c)+R(127,12,66,4,'#aab6c8',1.5)+R(136,20,9,9,W,1.5)+R(175,20,9,9,W,1.5)+R(149,19,7,24,d,1)+R(164,19,7,24,d,1)+R(157.5,24,5,8,d,1)+R(128,42,64,4,K,1)
    pan=''.join(S(f'M{x-7} 12 L{x} 5 L{x+7} 12 M{x-6} -1 L{x} 5 L{x+6} -1 M{x-9} -2 H{x+9}',G,1.7) for x in (140,180))
    return '',f'<g transform="translate(52 0)">{hood(62,-1)+hood(192,1)+pan+cab}</g>' # its front is where the other trains have theirs

def vintage(c): # 44 cm: 17 + 10 + 15, a short locomotive with a tender and a wooden coach
    d=shade(c,.72); w='#b98556'
    wood=P('M131 19 q2 -8 9 -8 H182 q7 0 9 8 Z','#6b7d98')+R(137,19,48,25,w,1.5)+''.join(R(140.500+k*11.2,23,8.5,11,W,1) for k in range(4))+R(137,36,48,3,c)+R(133,43,56,3.5,K)+S('M135 19 V43 M187 19 V43',G,1.6)+bogies(133,56,8)
    tender=P('M200 44 V26 h36 V44 Z',c)+P('M202 26 q5 -7 10 -4 q6 -5 11 0 q7 -2 11 4 Z','#6b7d98')+R(200,38,36,3,'#ff6b6b')+R(200,44,38,3,K)+wheel(208)+wheel(219)+wheel(230)
    loco=R(244,22,17,23,c,1.5)+R(241,17,23,4.5,d,2)+R(247,25,11,9,W,1.5)+R(260,24,38,15,d,4)+R(292,22,11,19,'#6b7d98',3)+R(270,24,2.5,15,Y)+R(282,24,2.5,15,Y)+P('M286 23 L284 10 h11 L293 23 Z','#6b7d98')+R(282,8,15,3.5,G,1)+f'<circle cx="303" cy="27" r="3" fill="{Y}"></circle>'+R(244,41,62,4,'#ff6b6b')+wheel(255,7)+wheel(270,7)+wheel(285,7)+wheel(299,4)+S('M255 47 H285',L,2)
    return wood+link(195)+tender+link(240),loco
def polar(c): # 70 cm: 29 + 19 + 20
    d=shade(c,.72); T='#45c4d6'
    tractor_car=flat(32,80)+R(52,30,32,7,'#6b7d98',2)+''.join(f'<circle cx="{x}" cy="38" r="3.6" fill="{K}"></circle>' for x in (55,63,72,81))+R(58,20,17,11,c,2)+R(61,22,10,6,W,1)+S('M78 26 L89 18',Y,2)+R(36,39,8,3,T,1)
    dome=flat(118,72)+R(120,33,68,10,c,2)+P('M122 33 V25 q0 -8 8 -8 H178 q8 0 8 8 V33 Z','#b9d8ea')+''.join(R(x,17,2.5,16,c) for x in (136,153,170))+R(120,40,68,2.5,T)
    loco=P('M197 45 V19 q0 -4 4 -4 H272 L296 33 q2 2 2 5 V45 Z',L)+P('M197 45 V19 q0 -4 4 -4 H236 L222 45 Z',c)+P('M236 15 H262 L248 45 H222 Z',d)+P('M270 18 L288 32 H262 V20 q0 -2 2 -2 Z',W)+''.join(R(201+i*4,24,2,14,d) for i in range(5))+R(207,11,12,4,G,1.5)+R(223,11,12,4,G,1.5)+R(197,42,101,3,T)+R(289,37,6,3,Y,1.5)+P('M296 38 L311 50 V53 H296 Z',T)+R(203,45,89,3,K)+bogies(198,98,13)
    return tractor_car+link(115)+dome+link(193),loco


def fast(c): # 81 cm: 30 + 21 + 28, a rounded white nose at both ends and the color around the dark windows
    d=shade(c,.72)
    def head(cabin): # faces right, from x = 194 to 312
        return P('M194 44 V19 q0 -4 4 -4 H256 C279 15 296 26 308 35 q6 5 3 9 Z',L)+P('M194 19 H266 L251 31 L257 41 H194 Z',c)+P('M198 23 H255 L246 31 L250 36 H198 Z',W)+''.join(R(x,23,2.5,13,d) for x in (211,227))+P('M270 19 C280 21 288 25 294 30 H274 q-4 0 -4 -4 Z' if cabin else 'M272 21 C280 22 286 26 291 30 H275 q-3 0 -3 -3 Z',W)+R(299,34,7,3,Y,1.5)+P('M194 41 H312 q-1 7 -8 7 H198 q-4 0 -4 -4 Z','#6b7d98')+bogies(194,112,14)
    middle=R(106,15,84,29,L,3)+R(106,19,84,22,c)+R(110,23,76,13,W,1.5)+''.join(R(x,20,8,21,d,1.5)+R(x+2,24,4,10,W,1) for x in (120,168))+R(106,41,84,6,'#6b7d98',1)+bogies(106,84)
    tail=f'<g transform="translate(296 0) scale(-1 1)">{head(False)}</g>'
    return tail+link(104)+middle+link(192),pantograph(203)+head(True)


def tram(c): # 17 cm, one car: a closed half with windows and an open one with a bench, wreaths at both ends
    d=shade(c,.72); B='#e3cb98'; N='#35a35c'
    wreath=lambda x: f'<ellipse cx="{x}" cy="40" rx="3" ry="6" fill="{N}"></ellipse><ellipse cx="{x}" cy="40" rx="1.3" ry="2.4" fill="{Y}"></ellipse>'
    top=P('M258 14 q1 -4 5 -4 H291 q4 0 5 4 Z',L)+R(261,14,32,4,c)+''.join(R(x,14.5,6,3,W,.5) for x in (264,274,284))+R(248,15,6,2.5,G,1)+R(300,15,6,2.5,G,1)+P('M241 22 q1 -5 7 -5 H306 q6 0 7 5 Z',L)+R(245,22,64,2,d)
    body=R(245,24,64,11,B)+R(281,26,24,18,W)+''.join(R(x,26,5.5,8,W,1) for x in (254.5,261.3,268.1,274.9))+R(247,26,5,8,W,1)+R(245,35,36,1.5,N)+R(305,35,4,1.5,N)+R(245,36.5,36,8,c)+R(305,36.5,4,8,c)+R(257,37.5,17,5,W,1)+S('M260 40 H271',Y,1.4)
    bench=R(287,31,13,5.5,'#a8683f',1.5)+R(286,38,15,3,'#a8683f',1)+R(288,41,11,3,G)
    return '',wheel(259)+wheel(295)+R(244,44,66,4.5,K,1.5)+R(281,44,24,2,B)+top+body+bench+S('M254 36 V43 M279 36 V43 M303 36 V43',L,1.8)+wreath(245.5)+wreath(309.5)


VIEW = '-54 -9 372 66'  # the same for every train, so that lengths can be compared
# id (saved in browsers, never rename), set number, drawing, middle of the locomotive, middle of the whole train
SETS = [
    ('expres', '60337', express, 248, 138),
    ('osobni', '60197', passenger, 248, 158),
    ('nakladni', '60336', freight, 254, 128),
    ('diesel', '60198', logs, 254, 134),
    ('pristavni', '60509', harbor, 270, 189),
    ('parni', '71044', steam, 258, 145),
    ('historicky', '60511', vintage, 273, 219),
    ('polarni', '60470', polar, 254, 172),
    ('policejni', '60508', police, 255, 144),
    ('rychlovlak', '60536', fast, 252, 148),
    ('krokodyl', '10277', crocodile, 212, 212),
    ('tramvaj', '10308', tram, 277, 277),
    ('duploparni', '10874', duplo.steam, 258, 206),
    ('duplonakladni', '10875', duplo.cargo, 261, 156),
    ('duplozeleny', '10427', duplo.adventure, 259, 202),
    ('duplozluty', '10428', duplo.community, 259, 156),
]
DUPLO = {'10874', '10875', '10427', '10428'}  # offered only for DUPLO trains

# The motor is built in the other way round, so forward and reverse are swapped. The official instructions show it:
# the cable leaves the motor towards the wagons, and the remote drives this train forward with the minus button.
REVERSED = {'60509'}

COLORS = {'60337': '#97d163', '60197': '#f5c542', '60336': '#6ea8ff', '60198': '#4f9f63', '60509': '#45c4d6', '71044': '#ff6b6b', '60511': '#4f9f63', '60470': '#ff9446', '60508': '#6ea8ff', '60536': '#ff9446', '10277': '#b98556', '10308': '#ff6b6b', '10874': '#ff6b6b', '10875': '#ff9446', '10427': '#97d163', '10428': '#f5c542'}


def loco_view(name, x):
    return '108 -21 208 100' if name == 'krokodyl' else f'{x - 68} -9 136 66'


def compact(svg):
    return re.sub(r' rx="0"', '', re.sub(r'></(rect|path|circle)>', '/>', svg))


def main():
    rows = []
    for i, num, art, x, middle in SETS:
        wagons, loco = art('{c}')
        rows.append({'id': i, 'num': num, **({'reversed': True} if num in REVERSED else {}), **({'duplo': True} if num in DUPLO else {}), 'loco': loco_view(i, x), 'view': VIEW, 'card': f'{middle - 186} -9 372 66', 'wagons': compact(wagons), 'art': compact(loco)})
    block = 'const SETS = [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n];'
    html = APP.read_text(encoding='utf-8')
    new = re.sub(r'const SETS = \[\n.*?\n\];', lambda _: block, html, count=1, flags=re.S)
    # the train on the website: its control has the same picture as the card in the app
    paint = lambda r, c: r.replace('{c}', c).replace('{d}', shade(c, .72)).replace('{e}', shade(c, .75))
    train = next(r for r in rows if r['num'] == '60336')
    loco = f'<svg viewBox="{train["loco"]}" aria-hidden="true">{paint(train["art"], "#ff9446")}</svg>'
    page = SITE.read_text(encoding='utf-8')
    new_page = re.sub(r'(<!-- locomotive: [^>]*-->).*?(?=<!-- end of locomotive -->)', lambda m: m[1] + loco, page, count=1, flags=re.S)
    # the icons of DUPLO, City and other trains
    kinds = re.findall(r"^  (duplo|city|other): '<svg class=\"kind\" viewBox=\"([^\"]*)\"[^>]*>(.*)</svg>',?$", new, flags=re.M)
    symbols = '<svg hidden>' + ''.join(f'<symbol id="kind-{k}" viewBox="{v}">{art}</symbol>' for k, v, art in kinds) + '</svg>'
    new_page = re.sub(r'(<!-- kinds: [^>]*-->).*?(?=<!-- end of kinds -->)', lambda m: m[1] + symbols, new_page, count=1, flags=re.S)
    if '--check' in sys.argv:
        sys.exit(0 if new == html and new_page == page else 'site/play/index.html or site/index.html is out of date, run python tools/drawings.py')
    APP.write_text(new, encoding='utf-8')
    SITE.write_text(new_page, encoding='utf-8')
    folder = APP.parent.parent / 'img' / 'sets'
    folder.mkdir(exist_ok=True)
    for r in rows: # the same pictures for the website, in the colors of the sets
        c = COLORS[r['num']]
        svg = paint(r['wagons'] + r['art'], c)
        (folder / (r['num'] + '.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEW}">{svg}</svg>\n', encoding='utf-8')
    print(len(rows), 'drawings written')


if __name__ == '__main__':
    main()
