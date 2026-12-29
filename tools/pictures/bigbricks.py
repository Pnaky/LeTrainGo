"""Pictures of the part about DUPLO and the remote control on the home page. Own designs from big bricks, no copies of sets.

python bigbricks.py big-train 1 60   # train from the side; .5 14 is a preview
python bigbricks.py big-track 1 60   # one piece of the track, it repeats
python bigbricks.py big-loco 1 60    # locomotive from the front
python bigbricks.py remote 1 60      # remote control from above, and where its buttons are
python bigbricks.py p-remote 1 60    # remote control in the list of parts
"""
import sys,pathlib,json; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from real import *
from bpy_extras.object_utils import world_to_camera_view as w2c
name=sys.argv[1]; scale=float(sys.argv[2]); spp=int(sys.argv[3]); reset()
out=f'{HERE}/n-{name}{"-prev" if scale<1 else ""}.png'
RD,BLU,YLW,GRN,SKY,ORA,GRY,DGR,WHT,BLK='#d01019','#0a5fb4','#f7bd00','#2f9a3c','#5cb3e0','#f0720f','#a3a9ae','#60676d','#f4f4f1','#16181a'
T=lambda x,y,a=0,z=0:Group(Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z'))
# One big stud is two small ones wide, a big brick is twice as high
def studs(g,xs,ys,z,c,kind='abs'):
    for x in xs:
        for y in ys: g.cyl(x,y,z+.24,.62,.52,'z',c,kind,seg=44,bevel=.07)
def block(g,x,y,z,w,d,h,c,st=True,bev=.13):
    k=('B',w,d,h)
    if k not in MESH:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,0,h/2))@Matrix.Diagonal((w-.05,d-.05,h-.03,1))); kit.finish(bm,k,bev)
    o=kit.obj(MESH[k],mat(c),g.mw@Matrix.Translation((x,y,z)))
    if st: studs(g,[x-w/2+1+2*i for i in range(int(w//2))],[y-d/2+1+2*i for i in range(int(d//2))],z+h,c)
    return o
def slab(g,pts,y0,y1,c,kind='abs',bev=.16): return g.poly(pts,'y',y0,y1,c,kind,bev)
def soft(x0,x1,z0,z1,r,n=7):
    """rounded rectangle in the plane x, z"""
    P=[]
    for cx,cz,a0 in ((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        P+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return P
def darker(c): return '#%02x%02x%02x'%tuple(int(int(c[i:i+2],16)*.8) for i in (1,3,5))
def wheel(g,x,r=2.1,c=DGR,hub=YLW):
    for s in (-1,1):
        g.cyl(x,s*3.1,.75+r,r,1.1,'y',c,seg=64,bevel=.18); g.cyl(x,s*3.68,.75+r,r*.62,.16,'y',GRY,seg=48,bevel=.06); g.cyl(x,s*3.78,.75+r,r*.3,.22,'y',hub,seg=32,bevel=.07)
def hook(g,x,s):
    g.box(x+s*.9,0,2.3,2.2,1.5,.7,BLK); g.cyl(x+s*1.9,0,2.9,.62,1.1,'z',BLK,seg=32,bevel=.1)
def loco(g):
    """little steam locomotive with a face, front at x = 11"""
    for x in (-6,.2,6.2): wheel(g,x)
    slab(g,soft(-10.6,10.6,2.6,4.7,.7),-3.55,3.55,BLU); hook(g,-10.2,-1)
    for s in (-1,1): bar(g,(-6,s*4.05,2.85),(6.2,s*4.05,2.85),.3,YLW)
    # boiler, bands and front
    g.cyl(3.6,0,7.9,3.25,12.4,'x',RD,seg=80,bevel=.2); slab(g,soft(-2.4,9.6,4.65,7.2,.25),-3.05,3.05,RD)
    for x in (.4,4.6): g.cyl(x,0,7.9,3.34,.55,'x',YLW,seg=80,bevel=.1)
    g.cyl(9.9,0,7.9,3.0,.9,'x',DGR,seg=80,bevel=.22); g.cyl(10.4,0,7.9,2.6,.5,'x',YLW,seg=72,bevel=.14)
    for s in (-1,1): g.cyl(10.68,s*.98,8.5,.4,.16,'x',BLK,seg=40,bevel=.05); g.cyl(10.77,s*.98+.12,8.64,.12,.06,'x',WHT,seg=20,bevel=.02) # two dots and a smile on a yellow lid
    for a in range(-62,63,4): t=math.radians(a); g.cyl(10.66,1.45*math.sin(t),8.1-1.45*math.cos(t),.15,.14,'x',BLK,seg=20,bevel=.03)
    # chimney, dome and lamps
    g.cyl(7.2,0,11.7,1.05,2.6,'z',BLK,seg=56,bevel=.1); g.cyl(7.2,0,13.3,1.15,1.1,'z',BLK,r2=1.75,seg=56,bevel=.1); g.cyl(7.2,0,13.95,1.8,.34,'z',YLW,seg=56,bevel=.12)
    g.cyl(2.5,0,11.35,1.25,1.0,'z',YLW,seg=56,bevel=.1); g.cyl(2.5,0,12.0,1.25,.75,'z',YLW,r2=.55,seg=56,bevel=.16)
    block(g,10.3,0,3.0,2,6,1.3,YLW,False)
    for s in (-1,1): g.cyl(11.35,s*2.1,3.7,.52,.3,'x','#fff3cf','glow4',seg=36,bevel=.08)
    # cab
    block(g,-6.4,0,4.7,7.2,7,3.2,RD,False)
    for s in (-1,1):
        for x in (-9.3,-3.5): slab(g,soft(x-.62,x+.62,7.8,12.1,.1),s*3.5-(.9 if s>0 else 0),s*3.5+(0 if s>0 else .9),RD,bev=.1)
        slab(g,soft(-9.1,-3.7,5.5,7.0,.35),s*3.52-.06,s*3.52+.06,YLW,bev=.05); slab(g,[(-7.0,5.7),(-5.7,6.25),(-7.0,6.8)],s*3.6-.04,s*3.6+.04,RD,bev=.02)
    block(g,-6.4,0,7.8,5.4,5.6,.5,DGR,False); g.box(-3.75,0,8.6,.3,5,2.9,'#0b1218',kind='glass')
    slab(g,[(-10.9,12),(-1.9,12),(-2.0,12.75),(-3.2,13.5),(-9.6,13.5),(-10.8,12.75)],-4.1,4.1,YLW); studs(g,(-8.4,-6.4,-4.4),(-2,0,2),13.5,YLW)
def wagon(g,c,x0=-7.4,x1=7.4):
    for x in (-4.2,4.2): wheel(g,x,1.75,DGR,WHT)
    slab(g,soft(x0-.3,x1+.3,2.6,4.3,.6),-3.4,3.4,BLU); hook(g,x0,-1); hook(g,x1,1)
    slab(g,soft(x0,x1,4.3,7.9,.35),-3.6,-3.0,c); slab(g,soft(x0,x1,4.3,7.9,.35),3.0,3.6,c)
    for x in (x0+.3,x1-.3): g.box(x,0,4.3,.6,6.4,3.6,c)
    for k in range(5): slab(g,soft(x0+.85+k*2.7,x0+2.85+k*2.7,5.0,7.2,.3),-3.72,-3.55,darker(c),bev=.05)
def pup(g):
    """the dog from the other pictures, from big bricks"""
    block(g,0,0,0,5.6,4,3.4,WHT); block(g,2.4,0,3.4,4,4,3.0,WHT,False); block(g,2.2,0,6.4,4,4,1.1,'#7a4522')
    for s in (-1,1): slab(g,soft(.7,2.3,3.4,6.2,.4),s*2.0-(0 if s>0 else .7),s*2.0+(.7 if s>0 else 0),'#7a4522'); g.cyl(4.42,s*.95,5.35,.33,.16,'x',BLK,seg=30,bevel=.05); g.cyl(3.4,s*2.02,5.3,.33,.16,'y',BLK,seg=30,bevel=.05)
    block(g,4.6,0,3.5,1.3,2.2,1.4,WHT,False); g.cyl(5.3,0,4.55,.42,.3,'x',BLK,seg=30,bevel=.08)
def train():
    loco(T(28,0)); wagon(T(5.6,0),GRN); pup(T(4.3,0,0,4.6)); wagon(T(-13.4,0),YLW)
    for x,z,l,c in ((-18,4.4,4,RD),(-13.6,4.4,4,SKY),(-9.4,4.4,4,ORA),(-15.8,6.9,4,GRN),(-11.4,6.9,4,RD),(-13.6,9.4,4,YLW)): block(T(x,0,0,z),0,0,0,l,4,2.5,c)
def sky(v,c=(1,1,1,1)):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=c; w.node_tree.nodes['Background'].inputs[1].default_value=v
def side(px,py,width,target,cam): sky(.6); light('AREA',(-30,-70,70),(0,0,4),60000,'#ffffff',60); light('AREA',(60,-60,20),(0,0,4),16000,'#ffffff',40); camera(cam,target,50,ortho=width); render(out,px,py,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
def shadow(z): plane(-60,60,-60,60,z,mat('#ffffff','matt')).is_shadow_catcher=True
if name=='big-train': train(); side(1800,460,65,(9,0,7.3),(9,-120,26))
if name=='big-track':
    # 16 units repeat exactly, the camera has no perspective. export_big.py cuts out the middle piece, the others are there for the shadows.
    # In front the big track at y = 0, behind it the small one at y = 24
    for k in range(-2,2):
        g=T(k*16+8,0)
        for x in (-6,-2,2,6): slab(g,soft(x-1.05,x+1.05,-.2,.35,.12),-5.2,5.2,'#6a7178','matt',bev=.08); slab(g,soft(x-1,x+1,-.2,.35,.08),20,28,'#636b73','matt',bev=.05)
        for y,o,w,h in ((0,3.1,.5,.78),(24,2.5,.3,1)):
            for s in (-1,1): slab(g,[(-8.02,.2),(8.02,.2),(8.02,h),(-8.02,h)],y+s*o-w,y+s*o+w,'#8d949a','matt',bev=0)
        studs(g,range(-7,9,2),(-13,-11,-9,-7,7,9,11,13,15,17,31,33,35,37,39),-.02,'#35a044','matt')
    slab(T(0,0),[(-60,-1.4),(60,-1.4),(60,-.2),(-60,-.2)],-14,40,'#35a044','matt',bev=0); side(960,360,32,(0,0,1.92),(0,-120,20.7))
if name=='big-loco':
    loco(T(0,0)); shadow(.7); sky(.55); light('AREA',(-10,-40,44),(0,0,4),30000,'#ffffff',26); light('AREA',(54,-20,20),(0,0,6),11000,'#ffffff',18); camera((70,-52,30),(.6,0,6.9),75); render(out,1200,1000,spp,scale,transparent=True,look='AgX - Medium High Contrast')
if name in ('remote','p-remote'):
    LGT,DRK='#dfe2e3','#565d64'; g=T(0,0); W,D=22,13.6; B={}
    def pad(x,y,w,d,r,z0,z1,c,kind='abs',bev=.12): return g.poly([(px+x,pz+y) for px,pz in soft(-w/2,w/2,-d/2,d/2,r)],'z',z0,z1,c,kind,bev)
    pad(0,0,W,D,3.4,0,1.5,DRK,bev=.3); pad(0,0,W-.25,D-.25,3.3,1.5,3.1,LGT,bev=.45)
    for s,where in ((-1,'left'),(1,'right')):
        pad(s*6.4,0,5.6,11.6,2.7,3.0,3.2,DRK,bev=.08)
        for y,k in ((3.75,'plus'),(0,'red'),(-3.75,'minus')):
            g.cyl(s*6.4,y,3.55,1.62 if k!='red' else 1.42,.9,'z','#c9121b' if k=='red' else '#f2f3f1',seg=72,bevel=.26); B[f'{where}-{k}']=(s*6.4,y,4.0)
            if k!='red': g.box(s*6.4,y,3.96,1.5,.36,.1,DRK)
            if k=='plus': g.box(s*6.4,y,3.962,.36,1.5,.1,DRK)
    g.cyl(0,3.2,3.25,.95,.5,'z','#1f9c46',seg=56,bevel=.14); g.cyl(0,.35,3.1,.72,.24,'z',DRK,seg=48,bevel=.05); g.cyl(0,.35,3.2,.5,.2,'z','#ffffff','matt',seg=48,bevel=.08); B['led']=(0,.35,3.3)
    studs(g,(-1,1),(-3.1,-5.1),3.1,LGT); shadow(0); sky(.55); light('AREA',(-22,26,42),(0,0,0),17000,'#ffffff',20); light('AREA',(34,-26,24),(0,0,2),4200,'#ffffff',14)
    if name=='p-remote': camera((30,-46,38),(0,0,1.2),50,ortho=27); render(out,720,540,spp,scale,transparent=True,look='AgX - Medium High Contrast'); sys.exit()
    c=camera((0,-19,60),(0,-.2,1.4),50,ortho=27); sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1000,680; bpy.context.view_layer.update()
    at=lambda v: w2c(sc,c,Vector(v)); json.dump({k:[round(100*at(v).x,2),round(100-100*at(v).y,2)] for k,v in B.items()},open(f'{HERE}/remote.json','w')); render(out,1000,680,spp,scale,transparent=True,look='AgX - Medium High Contrast')
