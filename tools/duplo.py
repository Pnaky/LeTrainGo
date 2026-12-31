"""Drawings of the DUPLO trains, used by drawings.py. The same scale and colors {c}, {d} as there."""
import math

G,K,B,BS,Y,W,L,M='#1d2a3d','#46566f','#323d50','#46536a','#f5c542','#f2f5fa','#93a2b8','#6b7d98'
def R(x,y,w,h,f,r=0,o=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"{o}/>'
def P(d,f): return f'<path d="{d}" fill="{f}"/>'
def S(d,c,w=1.5): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def C(x,y,r,f): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>'
def studs(xs,y,f,w=7): return ''.join(R(x,y,w,5,f,1.5) for x in xs)
def wheel(x,r=8): # grey with spokes
    y=54-r
    return C(x,y,r,L)+C(x,y,r-2.2,M)+S(f'M{x-r+3} {y}H{x+r-3}M{x} {y-r+3}V{y+r-3}',L,1.4)+C(x,y,1.8,L)
def star(x,y,r=2.3):
    return 'M'+'L'.join(f'{x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5):.1f} {y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5):.1f}' for i in range(10))+'Z'
DIG={'9':'M3 2.600H1.200Q0 2.600 0 1.300T1.500 0 3 1.500V3Q3 5 .8 5','2':'M0 1.200Q0 0 1.500 0T3 1.300Q3 2.200 0 5H3','5':'M3 0H.3L0 2.200Q3 1.500 3 3.400T0 4.700','1':'M.3 .9 1.700 0V5','0':'M1.500 0Q3 0 3 2.500T1.500 5 0 2.500 1.500 0','4':'M2.300 5V0L0 3.500H3'}
def num(t,x,y,c,s=1.0):
    return ''.join(f'<g transform="translate({x+i*4.5*s:.1f} {y}) scale({s})">'+S(DIG[d],c,1.15)+'</g>' for i,d in enumerate(t))
skirt=lambda: ''.join(wheel(x,6) for x in (234,286))+P('M212 38H309V41Q309 48 301 48H217Q212 48 212 43Z',B)+S('M283 44H300Q306 44 306.500 40.500',W,1.8)
eye=lambda x,y,r: C(x,y,r+.9,G)+C(x,y,r,W)
def steam(c):
    loco=skirt()
    loco+=R(281,4,8,16,'{c}',1.5)+R(278.5,6.5,13,4,'{d}',2)+R(260,11.5,12,10,'{c}',5)+S('M262 17Q264 13 267 13','{d}',1.2)          # chimney and dome
    loco+=P('M212 39V8H258V17H289Q298 17 300 26L302 29Q309 30 309 36V39Z','{c}')+P('M258 27H301L302 29Q305 29.500 307 31H258Z','{d}')      # cab, boiler, running board
    loco+=P('M295 18.500Q300 20 300.500 26L299 28.500Q294.500 28 294.500 23.500T295 18.500Z',Y)+eye(301.5,33.3,2.6)+C(302.3,33.2,1.2,G)
    loco+=R(217,13,14,16,G,2)+R(236,13,17,12,G,2)
    loco+=num('925',259.5,32.6,Y,.95)+R(230,30.5,24,7,'none',1.5,f' stroke="{Y}" stroke-width="1"')+P(star(235.5,34.1)+star(242,34.1)+star(248.5,34.1),Y)
    loco+=studs((217,227,237,247),-4,Y)+P('M206 11Q207 -1 218 -1H249Q258 -1 263 7V11Z',Y)+P('M206 11V9H263V11Z','#d9a92b')
    wag=R(199,41,15,3.5,Y,1.5)+R(104,39,100,6,B,2)+C(105,43,3,B)+wheel(126)+wheel(182)
    wag+=R(108,8,92,32,'{c}',3)+R(117,13,28,14,G,2)+R(158,13,33,14,G,2)+studs((161,170,179),22,B,6)
    wag+=R(112,30,84,7.5,'none',2,f' stroke="{Y}" stroke-width="1"')+P(star(117.5,34)+star(190.5,34),Y)
    wag+=''.join(R(x,31.8,8.500,3.300,Y,.8) for x in (128,138.5,149))+P('M160 35V32H164V30.800H166V32.500H172L175 35Z',Y)+S('M124 36H180',Y,1)
    wag+=studs(range(111,193,10),-4,BS)+P('M102 11Q104 -1 113 -1H195Q204 -1 206 11Z',B)+S('M103 10.300H205',BS,1.2)
    return wag,loco
def cargo(c):
    loco=skirt()+studs((218,227),-5,'{c}')+studs((248,257),-5,'{c}')
    loco+=P('M212 39V6Q212 -2 220 -2H262Q268 -2 271 3L280 16Q296 17 303 25Q309 31 309 37V39Z','{c}')
    loco+=P('M218 5Q218 3 220 3H232V20H219.500Q218 20 218 18.500Z',G)+R(237,3,14,23,G,2)+P('M256 3H261.500Q264.500 3 266 5.500L274 17Q266 18.500 256 18.500Z',G)
    loco+=studs((240.5,),21,B,7)
    loco+=S('M214.500 29H262M214.500 33.500H262M289 28.500H300M289 33H305',Y,1.9)+P('M243 25.500L248.500 31.200 243 37 237.500 31.200Z','{c}')+S('M243 27.500L246.500 31.200 243 35 239.500 31.200Z',Y,1.5)
    loco+=num('1024',266.5,28.6,W,1.1)+C(296.5,21.5,4.2,M)+C(296.5,21.5,2.9,W)+eye(305,35,1.7)
    hop=lambda x: P(f'M{x+8} 14L{x+12} 6H{x+21}L{x+27} 14Z',L)+R(x+23,8,14,7,M,1)+studs((x+13,),3,L,6)+studs((x+27,),5,M,6)+P(f'M{x} 13H{x+47}L{x+41} 32Q{x+40} 35 {x+37} 35H{x+10}Q{x+7} 35 {x+6} 32Z',Y)+R(x-1,12.5,49,4,'#ffd866',2)+S(f'M{x+23.5} 18V34','#d9a92b',1.2)+R(x+17,33,13,7,'#d9a92b',2)+C(x+23.5,40,3.6,B)+C(x+23.5,40,1.5,BS)
    wag=R(200,41,14,3.5,K,1.5)+R(98,41,14,3.5,K,1.5)+R(106,39,98,6,B,2)+wheel(128)+wheel(184)+hop(107)+hop(156)
    wag+=S('M30 15L36.500 4.500',L,3.6)+S('M33.500 1.200L36 5 40.500 3',L,2.6)+R(4,39,98,6,B,2)+C(5,43,3,B)+wheel(26)+wheel(80)+R(7,12,92,28,'{c}',2.5)+R(5.5,11,95,4.5,'{c}',2)+S('M7 15.700H99','{d}',1.2)
    wag+=''.join(R(x,19,5,16,'{d}',2.5) for x in (13,22,31,40,60,69,78,87))+S('M52.500 16V39','{d}',1.4)
    return wag,loco

# The trains from 2025 stand on a dark blue frame and have big open windows
N,ND='#24406b','#1a3052'
lamps=lambda x,y: C(x,y,2.6,W)+C(x-6.5,y,2.6,W)
base=lambda: ''.join(wheel(x,6) for x in (234,284))+P('M210 37H310V41Q310 48 302 48H216Q210 48 210 42Z',N)+R(212,45,96,3,ND,1.5)
def carriage(x,w,c): # the passenger one, seen through its windows
    n=2; gap=(w-16-n*5)/(n+1)
    return R(x-4,40,w+8,6,N,2)+wheel(x+22)+wheel(x+w-22)+studs((x+6,x+w-13),-3,c,7)+R(x,0,w,40,c,5)+''.join(R(x+8+i*(gap+5),6,gap,18,G,2.5) for i in range(n+1))+R(x,34,w,6,'{d}',2)+studs(range(int(x)+14,int(x+w)-16,10),20,N,6)
def adventure(c):
    loco=base()+studs((217,228),-6,c)+P('M210 38V4Q210 -2 216 -2H268Q275 -2 279 4L302 27Q309 33 309 38Z',c)
    loco+=P('M266 2H268Q272 2 275 6L294 25Q290 27 284 27H266Q264 27 264 25V4Q264 2 266 2Z',G)+R(217,4,17,19,G,2.5)+R(239,4,20,19,G,2.5)+S('M268 8L281 22',M,1.4)
    loco+=num('1',222,28.5,Y)+P(star(233,31.2,3.2),Y)+num('2',240,28.5,Y)+S('M252 33V28L257 27V32',Y,1.3)+C(251,33,1.4,Y)+C(256,32,1.4,Y)+R(210,35,99,3,'{d}',1)+lamps(305,40.5)
    return R(200,41,14,3.5,Y,1.5)+R(94,41,10,3.5,N,1.5)+carriage(104,94,c),loco
def community(c):
    loco=base()+P('M210 38V2Q210 -3 215 -3H252Q256 -3 257 1L261 13H296Q305 13 308 22L309 38Z',c)
    loco+=R(217,3,15,20,G,2.5)+P('M238 3H249Q251 3 252 5L256 21Q256 23 254 23H238Q236 23 236 21V5Q236 3 238 3Z',G)+studs((267,277,287),8.5,c,7)
    loco+=S('M266 21H284M266 25.500H284','{d}',1.8)+R(210,35,99,3,'{d}',1)+P('M222 27.500L217.500 32H221L219.500 36 225.500 30.500H222Z','#ff9446')+S('M232 31.500H252',N,1.6)+lamps(305,40.5)
    tub=P('M6 9H98L90 32Q89 36 85 36H19Q15 36 14 32Z','#ff9446')+R(4,8,96,5,'#ffb066',2)+S('M36 16L39 32M68 16L65 32','#d9762f',1.5)+R(46,30,12,9,'#d9762f',2)+studs((26,36,62,72),3.5,'#97d163',7)
    return R(200,41,14,3.5,Y,1.5)+R(98,41,14,3.5,N,1.5)+carriage(108,90,c)+R(4,39,98,6,N,2)+wheel(26)+wheel(80)+tub,loco
