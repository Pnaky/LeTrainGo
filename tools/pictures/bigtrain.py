"""The big-brick train put together from the shapes of bigshapes.py: engine, carriage, tipper and track."""
import pathlib; from real import *
SH=pathlib.Path(__file__).parent/'shapes'; RD,YL2,BK2,SV,GY='#a80408','#e6bb00','#0d0e10','#80858a','#7d8389'; _s={}
def shape(n,c,g,m=Matrix(),kind='abs'):
    if n not in _s:
        d=np.load(SH/f'{n}.npz'); me=bpy.data.meshes.new(n); v,t=d['v'],d['t']; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3)); me.polygons.foreach_set('loop_total',np.full(len(t),3)); me.update(); me.validate()
        me.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
        bm=bmesh.new(); bm.from_mesh(me)
        for _ in range(3): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        vol=bm.calc_volume(signed=True)
        if vol<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        bm.to_mesh(me); bm.free(); _s[n]=me
    return kit.obj(_s[n],mat(c,kind),g.mw@m)
at=lambda x,y,z:Matrix.Translation((x,y,z)); turned=Matrix.Rotation(math.pi,4,'Z')
def tubes(g,xs,ys,z,c): [shape('stud',c,g,at(x,y,z)) for x in xs for y in ys]
def printed(g,text,x,y,z,h,c,side=-1,sx=1):
    cu=bpy.data.curves.new('t','FONT'); cu.body=text; cu.font=bpy.data.fonts.load(str(HERE/'figtree800.ttf'),check_existing=True); cu.size=h*1.4; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.008; o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(c,'tile'))
    r=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X') if side==0 else (Matrix.Rotation(math.pi/2,4,'X') if side<0 else turned@Matrix.Rotation(math.pi/2,4,'X')); o.matrix_world=g.mw@at(x,y,z)@r@Matrix.Diagonal((sx,1,1,1)); return o
def line(g,x0,x1,z0,z1,y,c,w=.11,r=.35):
    """printed frame with round corners on the side of a body"""
    n=8; P=lambda e:[(cx+(r-e)*math.cos(math.radians(a+90*i/n)),cz+(r-e)*math.sin(math.radians(a+90*i/n))) for cx,cz,a in ((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)) for i in range(n+1)]
    A,B=P(0),P(w); m=len(A); V=[(p[0],y,p[1]) for p in A+B]; F=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]; me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.materials.append(mat(c,'tile')); o=bpy.data.objects.new('l',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=g.mw
def wheels(g,x): [shape('wheel',SV,g,at(x,s*3.02,2.62)@(Matrix() if s>0 else turned)) for s in (-1,1)]
def engine(g):
    shape('loco',RD,g); shape('loco_roof',YL2,g); tubes(g,(-8.3,-6.3,-4.3,-2.3),(-1,1),12.3,YL2); shape('skirt',BK2,g); shape('band','#e9eaea',g); [wheels(g,x) for x in (-5.2,4.6)]
    g.box(-5.2,0,3.9,6.4,6,.5,BK2); tubes(g,(-7,-5,-3),(-2,0,2),4.4,BK2); bar(g,(-10.9,0,2.75),(-9,0,2.75),.42,YL2)
    for r,w,c in ((2.12,.03,BK2),(2.03,.05,RD),(1.66,.07,BK2),(1.57,.09,YL2)): g.cyl(8.05,0,7.15,r,2*w,'x',c,seg=96,bevel=0)
    printed(g,'10',8.145,0,7.1,1.3,RD,0)
    for s in (-1,1):
        g.cyl(8.9,s*2.82,6.3,.6,.08,'x',SV,'metal',seg=56,bevel=.02); g.cyl(8.92,s*2.82,6.3,.47,.12,'x','#ffe6a8','glow2',seg=56,bevel=.05)
        y=s*3.735; printed(g,'10',-3.1,y,6.35,1.0,YL2,s); y=s*3.81; line(g,-4.6,-1.6,3.95,5.45,y,YL2); g.poly([(-3.6,4.2),(-2.5,4.7),(-3.6,5.2)],'y',min(y,y+s*.012),max(y,y+s*.012),YL2,bevel=0)
        for x in (-8.3,-5.25): line(g,x-.13,x+.13,3.9,5.7,y,BK2,.07,.12)
        for z in (4.1,4.75,5.4): line(g,-7.5,-6.05,z-.05,z+.05,y,BK2,.05,.05)
def carriage(g,text='LE TRAIN GO'):
    shape('under',BK2,g); shape('coach',RD,g); [shape('coach_roof',BK2,g,m) for m in (Matrix(),turned)]; tubes(g,range(-7,8,2),(-1,1),12.3,BK2); [wheels(g,x) for x in (-4.6,4.6)]; g.box(0,0,4.0,14,6,.6,BK2); tubes(g,range(-6,7,2),(-2,0,2),4.6,BK2)
    for s in (-1,1): y=s*3.735; line(g,-6.9,6.9,4.6,6.2,y,YL2,.12,.4); printed(g,text,0,y,5.4,.95,YL2,s,1.15)
def tipper(g):
    shape('under',BK2,g); [wheels(g,x) for x in (-4.6,4.6)]; shape('tub',YL2,g)
    for x,y,z,a,c in ((-3.4,-.6,6.2,8,GY),(1.2,.4,6.4,-14,'#2b2e31'),(3.5,-.5,6.1,20,GY),(-1.2,.3,8.3,24,'#2b2e31')): h=Group(g.mw@at(x,y,z)@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Rotation(math.radians(a*.5),4,'Y')); shape('brick',c,h); tubes(h,(-1,1),(-1,1),2.38,c)
def bigtrack(y,rng_=range(-9,10),z=.1):
    """straight pieces, 16 long: treads with ribs, guides inside, wide sleepers"""
    for k in rng_:
        g=Group(at(k*16+8,y,z))
        for x in (-6.9,-2.9,1.1,5.1): g.poly([(x-.2,-4.9),(x+2,-4.9),(x+2,4.9),(x-.2,4.9)],'z',-.55,.32,GY,bevel=.09)
        for s in (-1,1):
            Y=lambda a,b:(min(s*a,s*b),max(s*a,s*b)); g.poly([(-7.97,.0),(7.97,.0),(7.97,.6),(-7.97,.6)],'y',*Y(2.05,4.05),GY,bevel=.06); g.poly([(-7.97,.1),(7.97,.1),(7.97,.98),(-7.97,.98)],'y',*Y(2.05,2.42),GY,bevel=.07)
            for i in range(44): g.box(-7.7+i*.358,s*3.3,.58,.19,1.25,.07,GY)
def bigtrain(m,gap=.4):
    """m puts the front of the engine to x = 9.4"""
    G=lambda d:Group(m@at(-d,0,0)); engine(G(0)); carriage(G(19.4)); tipper(G(39.2))
