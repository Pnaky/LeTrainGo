"""Pictures of the part about DUPLO and the remote control on the home page. Own designs from big bricks, no copies of sets. The train is from bigtrain.py, run bigshapes.py once before it.

python bigbricks.py big-train 1 60   # train from the side; .5 14 is a preview
python bigbricks.py big-track 1 60   # one piece of the track, it repeats
python bigbricks.py big-loco 1 60    # locomotive from the front
python bigbricks.py remote 1 60      # remote control from above, and where its buttons are
python bigbricks.py p-remote 1 60    # remote control in the list of parts
"""
import sys,pathlib,json; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from real import *
import bigtrain as big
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
def sky(v,c=(1,1,1,1)):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=c; w.node_tree.nodes['Background'].inputs[1].default_value=v
def side(px,py,width,target,cam): sky(.6); light('AREA',(-30,-70,70),(0,0,4),60000,'#ffffff',60); light('AREA',(60,-60,20),(0,0,4),16000,'#ffffff',40); camera(cam,target,50,ortho=width); render(out,px,py,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
def shadow(z): plane(-60,60,-60,60,z,mat('#ffffff','matt')).is_shadow_catcher=True
if name=='big-train': big.bigtrain(Matrix.Translation((30.2,0,.05))); side(1800,460,65,(9,0,7.3),(9,-120,26))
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
    big.engine(T(0,0)); shadow(.7); sky(.55); light('AREA',(-10,-40,44),(0,0,4),30000,'#ffffff',26); light('AREA',(54,-20,20),(0,0,6),11000,'#ffffff',18); camera((70,-52,30),(.6,0,6.6),80); render(out,1200,1000,spp,scale,transparent=True,look='AgX - Medium High Contrast')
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
