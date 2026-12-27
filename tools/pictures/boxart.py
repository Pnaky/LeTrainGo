import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from stage import *
name=sys.argv[1]; scale=float(sys.argv[2]); spp=int(sys.argv[3]); reset(); out=f'{HERE}/k-{name}{"-prev" if scale<1 else ""}.png'
ORG_,NV,WHT,LBG,DBG,BLKK,REDD,TEAL_,YLW,TANN,GRNN,MBL='#e8650a','#12305e','#f1f2f0','#a3a9ae','#565d63','#16181a','#b80e14','#0a8f92','#f5bd00','#d9bf8c','#217a35','#0a5fb4'
def rail_v(g,x,y,z0,z1,c=LBG): bar(g,(x,y,z0),(x,y,z1),.13,c); [g.box(x,y-(.22 if y>0 else -.22),z,.4,.5,.3,c) for z in (z0,z1-.3)]
def cargo(g,a='#c60d16',b=WHT,n=BLKK):
    """freight electric locomotive, two cabs, front at x = 16"""
    bogie(g,-8.6); bogie(g,8.6); coupler(g,15,1); coupler(g,-15,-1); g.box(0,0,1.7,8.4,4.8,1.6,DBG); [g.box(x,s*2.5,2,2.4,.4,1.1,'#474e54') for s in (-1,1) for x in (-2.7,0,2.7)]
    g.row(-15,15,0,3.4,6,.4,BLKK,lens=(6,8)); g.row(-15,15,0,3.8,6,.4,YLW,lens=(6,8)); 
    for e in (-1,1):
        h=g if e>0 else Group(g.mw@Matrix.Rotation(math.pi,4,'Z'))
        for z in (4.2,5.4): h.box(13.5,0,z,3,6,1.2,b if z<5 else a); 
        h.box(14.55,0,6.6,.9,6,.4,a); 
        for y in (-2.5,-1.5,-.5,.5,1.5,2.5): h.cyl(14.55,y,7.08,.3,.2,'z',a,bevel=.03)
        for z,c in ((4.2,b),(5.4,a)): h.row(7,12,0,z,6,1.2,c,lens=(3,2))
        W=[(11,6.62),(14.05,6.62),(12.7,9.6),(11,9.6)]; h.poly(W,'y',-2.45,2.45,'#0b1218','glass')
        for y in (-2.98,2.48): h.poly([(12.2,6.62),(14.1,6.62),(12.75,9.62),(11.6,9.62)],'y',y,y+.5,a)
        h.poly([(12.35,6.64),(14.12,6.64),(12.77,9.62),(12.35,9.62)],'y',-.1,.1,BLKK); bar(h,(13.75,-1.9,7.35),(13.05,-.6,8.9),.05,BLKK); bar(h,(13.75,.5,7.35),(13.05,1.8,8.9),.05,BLKK)
        for s in (-1,1):
            h.box(10.3,s*2.9,6.62,2.6,.2,3,'#0b1218','glass'); h.box(11.75,s*2.85,6.62,.5,.3,3,a); h.box(8.8,s*2.85,6.62,.5,.3,3,a); h.box(7.8,s*2.98,4.25,1.6,.14,5.2,a); h.box(7.8,s*3.03,7.1,1,.1,1.7,'#0b1218','glass'); rail_v(h,6.7,s*3.3,4.4,8.6); rail_v(h,8.95,s*3.3,4.4,8.6)
            h.box(7.8,s*2.9,2.5,1.7,.9,.2,BLKK); h.box(7.8,s*2.9,1.7,1.7,.9,.2,BLKK)
        h.box(9.4,0,6.62,.3,5.6,3,'#22282d'); h.poly([(7,9.6),(12.95,9.6),(12.5,10.35),(11.8,10.55),(7,10.55)],'y',-2.98,2.98,a)
        for y in (-1.5,-.5,.5,1.5): h.cyl(9.5,y,10.64,.3,.2,'z',a,bevel=.03); h.cyl(8.5,y,10.64,.3,.2,'z',a,bevel=.03)
        for y in (-2,2):
            h.box(15.02,y,4.55,.25,1.5,.95,BLKK); [h.cyl(15.18,y+d,5.02,.3,.16,'x','#f4f7fa','glow2.4',seg=28,bevel=.03) for d in (-.36,.36)]
        h.box(15.04,0,4.6,.16,1.7,.8,b); label2(h,'6011',15.13,0,5.0,.62,n)
        h.cyl(11.2,1.2,10.75,.25,.4,'z',BLKK,seg=20)
        h.box(15.3,0,3.2,.7,5.6,.4,BLKK); [h.box(15.4,y,2.2,.5,.9,1,YLW if i%2 else BLKK) for i,y in enumerate((-2.4,-1.5,1.5,2.4))]
    # machine room
    g.row(-7,7,0,4.2,6,1.2,b,lens=(4,6)); g.box(0,0,5.4,14,5.7,4.2,b)
    for s in (-1,1):
        for x in (-6.5,6.5): g.box(x,s*2.88,5.4,1,.24,4.2,YLW)
        for i in range(3):
            for x in (-4.6,4.6): grille(g,x,s*2.9,5.45+i*1.38,2.7,1.3,LBG)
        g.box(0,s*2.9,5.4,6.2,.2,4.15,b); g.poly([(-1.3,5.75),(2.3,7.5),(-1.3,9.25)],'y',*(sorted((s*3.0,s*3.05))),ORG_,bevel=0); g.poly([(-2.5,5.75),(-1.8,5.75),(-1.8,9.25),(-2.5,9.25)],'y',*(sorted((s*3.0,s*3.05))),BLKK,bevel=0)
    g.row(-7,7,0,9.6,6,.8,n,lens=(4,6)); g.row(-7,7,0,10.4,6,.4,DBG,True); 
    for x in (-1.6,1.8): g.box(x,0,10.8,3,3,.8,LBG); g.cyl(x,0,11.65,1.15,.14,'z',BLKK,seg=44,bevel=.03); [g.box(x,0,11.7,.12,2.1,.06,LBG) ]
    for s in (-1,1):
        label3(g,'LE TRAIN GO',-.05 if False else 0,s,0) if False else None
        for x in (-6.5,6.5):
            for k in range(3): g.cyl(x,s*3.02,5.8+k*1.4,.16,.08,'y',LBG,seg=16,bevel=.01)
        g.box(0,s*2.62,2.05,8,.12,.9,'#3b4248'); [g.box(-3.4+k*1.36,s*2.7,2.12,1.1,.1,.76,'#586068') for k in range(6)]
    pantograph(g,-5.4,10.8); g.box(5.6,0,10.8,2,4,.4,REDD,True); bar(g,(-3.4,2.3,11.2),(5,2.3,11.2),.12,REDD)
def label2(g,text,x,y,z,h,c):
    cu=bpy.data.curves.new('t','FONT'); cu.body=text; cu.font=bpy.data.fonts.load(str(HERE/'figtree800.ttf')); cu.size=h*1.4; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004; o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(c,'tile')); o.matrix_world=g.mw@Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')
def crate(g,c,f,w=3,d=3):
    g.box(0,0,0,w,d,.4,c); [g.box(s*(w/2-.2),0,.4,.4,d,1,c) for s in (-1,1)]; [g.box(0,s*(d/2-.2),.4,w-.8,.4,1,c) for s in (-1,1)]
    for x in np.arange(-w/2+.8,w/2-.5,.8):
        for y in np.arange(-d/2+.8,d/2-.5,.8): g.cyl(x,y,1.25,.38,.5,'z',f,seg=20,bevel=.12)
def barrel(g,c): g.cyl(0,0,1.3,.95,2.6,'z',c,seg=40,bevel=.1); [g.cyl(0,0,z,1.03,.2,'z',c,seg=40,bevel=.05) for z in (.35,1.3,2.25)]; g.cyl(0,0,2.64,.7,.1,'z',DBG,seg=32,bevel=.02)
def under(g,l=23):
    bogie(g,-l/2+4.4); bogie(g,l/2-4.4); coupler(g,l/2,1); coupler(g,-l/2,-1); g.row(-l/2,l/2,0,3,5,.8,'#4a2f22' if False else DBG,lens=(6,8)); g.row(-l/2,l/2,0,3.8,6,.4,BLKK,True,lens=(6,8))
def openbox(g,c,l=10,h=5.6,fill=None):
    """container with an open side"""
    g.box(0,0,0,l,6,.4,c,True); [g.box(s*(l/2-.5),0,.4,1,6,h-.8,c) for s in (-1,1)]; g.box(0,2.6,.4,l-2,.8,h-.8,c)
    for s in (-1,1):
        for y in (-2.2,-1.1,0,1.1,2.2): g.box(s*(l/2+.04),y,.7,.2,.5,h-1.6,c)
    for x in np.arange(-l/2+1.5,l/2-1,1.1): g.box(x,2.15,.6,.5,.2,h-1.4,c)
    g.box(0,0,h-.4,l,6,.4,c,True)
    if fill: fill(Group(g.mw@Matrix.Translation((0,0,.4))))
def closed(g,c,l=10,h=5.6,sign=None):
    for z in np.arange(0,h-.5,1.2): g.box(0,0,z,l,5.7,1.2 if z+1.2<h-.4 else h-.4-z,c)
    for x in np.arange(-l/2+.6,l/2-.2,1.1): [g.box(x,s*2.93,.35,.55,.26,h-1.1,c) for s in (-1,1)]
    g.box(0,0,h-.4,l,6,.4,c,True)
def gondola(g,c,fill=None):
    for z in (0,1.2,2.4): [g.row(-10,10,s*2.75,z,.5,1.2,c,lens=(4,6)) for s in (-1,1)]; [g.box(s*9.75,0,z,.5,5,1.2,c) for s in (-1,1)]
    for x in np.arange(-9,9.1,2.25): [g.box(x,s*3.05,0,.5,.2,3.4,c) for s in (-1,1)]
    g.box(0,0,0,19,5,.4,DBG); [g.row(-10,10,s*2.5,3.6,1,.4,c,True,lens=(4,6)) for s in (-1,1)]
def lift(g,c=YLW,load=None):
    g.box(0,0,.9,7,4,.8,BLKK); [ (g.cyl(x,s*2.1,1.05,1.05,.9,'y','#1b1d1f',seg=44,bevel=.14),g.cyl(x,s*2.58,1.05,.55,.08,'y',c,seg=28,bevel=.02)) for x in (-2.3,2.2) for s in (-1,1)]
    g.box(-1.9,0,1.7,3.2,4,2.2,c); g.box(-1.9,0,3.9,3,4,.4,c,True); g.box(1.8,0,1.7,2.6,4,1,c); g.box(-.1,0,1.7,1.2,2.4,1.3,BLKK); g.box(-.7,0,3,.5,2.2,2,BLKK)
    for x,y in ((-3,1.8),(-3,-1.8),(2.6,1.8),(2.6,-1.8)): bar(g,(x,y,2.6 if x>0 else 4.2),(x*.86,y,8.4),.16,BLKK)
    g.box(-.2,0,8.3,5.6,4.4,.4,c,True); g.cyl(-1.6,0,9,.36,.6,'z','#f07a12','glow1.2',seg=24)
    for s in (-1,1): bar(g,(3.6,s*1,.5),(3.6,s*1,9.4),.24,LBG); g.box(5.6,s*.9,3.1,3.6,.55,.22,DBG)
    g.box(3.75,0,3.1,.4,3.2,1.6,DBG); g.box(3.6,0,9.2,.5,2.8,.4,DBG); bar(g,(1.9,-.8,3.2),(1.1,-.8,4.6),.1,DBG); g.cyl(1.05,-.8,4.7,.55,.12,'x',BLKK,seg=28)
    if load: load(Group(g.mw@Matrix.Translation((6,0,3.35))))
def cone(g): g.box(0,0,0,1.6,1.6,.25,BLKK); g.cyl(0,0,.95,.58,1.4,'z',ORG_,r2=.18,seg=28); g.cyl(0,0,.95,.45,.36,'z',WHT,r2=.36,seg=28)
def realtree(x,y,h,r,seed,cols=(('#3f5a24','#6d8a3c'),('#48642a','#7c9848'),('#36501f','#5f7c35'))):
    g=Group(Matrix.Translation((x,y,-.6))); q=random.Random(seed); bar(g,(0,0,0),(q.uniform(-1,1),0,h),1.1,'#4d3d2f','matt')
    for i in range(6): a=q.uniform(0,6.28); bush(x+math.cos(a)*r*.55,y+math.sin(a)*r*.55,h+q.uniform(-.25,.5)*r,r*.62,1900,seed*10+i,cols)
if name in('freight','hero'):
    u=Matrix.Rotation(math.radians(0),4,'Z'); P=Path([(-140,0,0),(-60,0,0),(0,0,0),(60,0,0)]); track(P); P2=Path([(-150,30,0),(-70,30,0),(0,30,0),(80,30,0)]); track(P2)
    con=gmat('con','#8d8a85','#a9a6a0',.18,.85,.16); con2=gmat('conb','#77736d','#999389',.12,.88,.3)
    plane(-900,900,-900,900,-.62,gmat('soil','#6a6558','#8a8473',.2,.95,.4)); ballast(P,6.6,9,near=((0,0),70)); ballast(P2,6.6,8,near=((-20,30),70),seed=8)
    block(-150,150,-60,-7.4,-.8,.35,con2,.05); [block(-150,150,a,b,.34,.37,mat(YLW,'matt'),.005) for a,b in ((-10.4,-9.7),)]
    block(-150,150,7.2,22.8,-.8,-.1,con,.05)
    rng=np.random.default_rng(4); X=rng.uniform(-150,110,9000); k=rng.random(9000)<np.clip(np.sin(X*.13)*.5+.35,0,1); X=X[k]; Y=np.where(rng.random(len(X))<.5,rng.normal(-7.2,.35,len(X)),rng.normal(7.1,.35,len(X))); G=[leafmat('#4c5f2a','#7f8f4a'),leafmat('#56662f','#8c9853'),leafmat('#6d6a3a','#a39a62'),leafmat('#43562a','#74863f')]; scatter(np.stack([X,Y,np.full(len(X),.0)],1),rng.uniform(.35,.8,len(X)),tufts(),G,.2,3)
    before=set(bpy.data.objects); R=Matrix.Rotation(math.pi,4,'Z'); V=lambda x,y:Matrix.Translation((-x,y,0))@R; up=lambda m,x,z=4.2:Group(m@Matrix.Translation((x,0,z)))
    turn=lambda g:Group(g.mw@R)
    cargo(Group(V(14,0)))
    def fruit(g): crate(Group(g.mw@Matrix.Translation((-2.4,-.8,0))),TANN,'#c4161c'); crate(Group(g.mw@Matrix.Translation((.9,-.8,0))),TANN,'#5c9e1f'); crate(Group(g.mw@Matrix.Translation((-2.3,-.8,1.75))),TANN,'#ef8d12')
    def drums(g): [barrel(Group(g.mw@Matrix.Translation((x,y,0))),c) for x,y,c in ((-2.6,-1,MBL),(-.4,-1,MBL),(1.8,-1,YLW),(-1.5,.9,YLW),(.7,.9,MBL))]
    w1=V(14-15-13.6,0); under(Group(w1)); openbox(turn(up(w1,5.4)),ORG_,fill=fruit); closed(up(w1,-5.4),LBG)
    w2=V(14-15-13.6-27.2,0); under(Group(w2)); openbox(turn(up(w2,5.4)),TEAL_,fill=drums); closed(up(w2,-5.4),WHT)
    w3=V(14-15-13.6-54.4,0); under(Group(w3)); gondola(up(w3,0),YLW)
    v1=V(-22,30); under(Group(v1),26); 
    for x in (-11,-3.8,3.8,11): [Group(v1).box(x,s*2.7,4.2,.9,.6,5,DBG) for s in (-1,1)]
    for y,z in ((-1.7,5.05),(0,5.05),(1.7,5.05),(-.85,6.55),(.85,6.55),(0,8.05)): Group(v1).cyl(0,y,z,.84,23,'x','#7a4526',seg=36,bevel=.05); [Group(v1).cyl(s*11.52,y,z,.66,.1,'x','#d9b27a',seg=36,bevel=.02) for s in (-1,1)]
    v2=V(-52,30); under(Group(v2),26); car(Group(v2@Matrix.Translation((6.2,0,3.6))),REDD,WHT); car(Group(v2@Matrix.Translation((-5.4,0,3.6))),WHT,BLKK)
    lift(Group(Matrix.Translation(((8,-21,.35) if name=='hero' else (16,-26,.35)))@Matrix.Rotation(math.radians(148),4,'Z')),YLW,load=lambda g:crate(g,TANN,'#5c9e1f'))
    crate(Group(Matrix.Translation(((-13.4,-19.4,.35) if name=='hero' else (-3,-24,.35)))@Matrix.Rotation(-.35,4,'Z')),TANN,'#c4161c'); crate(Group(Matrix.Translation(((-13.3,-19.4,2.1) if name=='hero' else (-2.9,-24,2.1)))@Matrix.Rotation(-.2,4,'Z')),TANN,'#ef8d12'); barrel(Group(Matrix.Translation((25,-14.2,.35))),MBL); barrel(Group(Matrix.Translation((27.4,-15.2,.35))),MBL)
    dog(Group(Matrix.Translation(((-8.5,-13.2,.35) if name=='hero' else (4,-14.4,.35)))@Matrix.Rotation(math.radians(-150),4,'Z')),'#e7dcc6','#7a4a28'); [cone(Group(Matrix.Translation((x,y,.35)))) for x,y in (((-26.5,-11.2),(-21.8,-12.6),(44,-13),(50,-12.4)) if name=='hero' else ((-17,-12.6),(-23,-13.6),(44,-13),(50,-12.4)))]
    keep=set(bpy.data.objects)-before
    # surroundings: a warehouse, containers and trees, all far and soft
    wall=gmat('wall','#a3aab0','#c2c7ca',.06,.8,.1); block(34,190,118,160,-1,21,wall,.3); [block(x,x+15,117.2,118.4,-1,13,gmat('door%d'%x,'#6f7d88','#8a97a0',.4,.7,.1),.1) for x in (46,70,94,118)]; block(32,192,117,118.2,18,21.6,gmat('trim','#3d6f9e','#5c8ab5',.2,.7,.05),.1)
    for k,(x,z,c) in enumerate(((-70,-1,'#7d3b34'),(-70,10,'#35606b'),(-44,-1,'#3f5f86'),(-44,10,'#8a8f92'),(-18,-1,'#35606b'),(-96,-1,'#8a8f92'))): block(x,x+25,72,84,z,z+10.8,gmat('ct%d'%k,c,c,.3,.7,.1),.2)
    for i,(x,y,h,r) in enumerate(((-128,92,15,17),(-98,112,18,19),(-60,108,16,17),(-24,104,15,17),(12,100,14,16),(66,150,24,20),(110,152,26,22),(212,100,16,19),(160,110,14,15))): realtree(x,y,h,r,i+3)
    for i in range(9): bush(-120+i*30,47+(i%2)*3,-.6,5.5,1500,200+i,(('#4a5f2c','#7b8f4c'),('#55692f','#8a9b58')))
    dusk(110,.95,ramp=('#cfe4f2','#a9d2f0','#6fb3e8'),top='#2f86d4',cloud='#ffffff',mixv=.9)
    light('AREA',(-70,-95,90),(10,4,3),105000,'#fff4e4',44); light('AREA',(-120,-10,34),(-10,0,5),34000,'#ffffff',26); light('AREA',(95,-80,55),(10,4,3),36000,'#dbe8ff',50); light('SUN',(-46,-62,70),(0,0,0),3.4,'#ffeed6',angle=.04)
    H=name=='hero'; el=math.radians(13.5 if H else 11.5); az=math.radians(41 if H else 44); D=58 if H else 101; t=Vector((-8.2,-1.8,8.0)) if H else Vector((3.2,-2.2,7.0)); q=t+Vector((-math.cos(az)*math.cos(el),-math.sin(az)*math.cos(el),math.sin(el)))*D
    c=camera(q,t,39 if H else 46); quick(out,*((1920,1240) if H else (1700,1150)),spp,scale,keep,exposure=.12,look='AgX - High Contrast')

def person(): pass
if name=='passenger':
    P=Path([(150,34,0),(96,16,0),(40,3,0),(0,0,0),(-60,0,0),(-120,0,0)]); track(P); ballast(P,6.8,9,near=((-14,0),60)); P2=Path([(150,-14,0),(70,-26,0),(10,-32,0),(-60,-34,0),(-130,-34,0)]); track(P2); ballast(P2,6.8,8,near=((-20,-33),50),seed=6)
    plane(-900,900,-900,900,-.62,gmat('soil','#66743f','#83905a',.2,.95,.45)); con=gmat('con','#9a968f','#bbb7af',.16,.7,.12); strip(P,-7.6,-24,-.8,.9,con,2,P.len-2,9) if False else None
    block(-150,54,-25.5,-7.8,-.8,1.0,con,.08); block(-150,54,-8.9,-7.7,-.8,1.15,gmat('edge','#c9c5bd','#dedad2',.5,.6,.05),.05); block(-150,54,-10.6,-9.9,.9,1.03,mat(YLW,'matt'),.01); [block(x,x+.12,-25.4,-8.9,.95,1.012,mat('#6f6b65','matt'),.001) for x in range(-150,54,9)]
    con3=gmat('con3','#8b8882','#aaa69f',.16,.8,.12); block(-200,220,8.2,60,-.8,.5,con3,.08)
    before=set(bpy.data.objects); s0=corner(P,-24,0); express(Group(P.frame(s0-10,8.5)),TEAL_,WHT,'LTG 204',glow=3); [coach(Group(P.frame(s0-10-7-29.9*k-.2,9.4)),TEAL_,WHT,doors=ORG_,lit=1.2) for k in (1,2,3,4)]
    # brick-built stop: base plate, bench, shelter, clock, ticket machine
    pz=1.0; B=lambda x,y,a=0:Group(Matrix.Translation((x,y,pz))@Matrix.Rotation(math.radians(a),4,'Z'))
    g=B(8,-17); g.box(0,0,0,24,8,.4,LBG,True); [g.box(x,2.5,.4,1,2,8.4,DBG) for x in (-10,0,10)]; g.row(-12,12,.8,8.8,7,.4,NV,True,lens=(6,8)); g.row(-12,12,-2.9,8.6,.6,.8,ORG_,lens=(6,8)); [g.box(x,3.1,1.6,8.6,.2,6,'#8fd0ea','clear') for x in (-5,5)]; [g.box(x,3.1,k,8.8,.4,.4,DBG) for x in (-5,5) for k in (1.2,7.6)]
    for x in (-5.5,5.5): [g.box(x+d,1,.4,1,2,1.2,DBG) for d in (-2.5,2.5)]; g.row(x-3.5,x+3.5,1,1.6,2,.4,TANN,lens=(4,3)); g.row(x-3.5,x+3.5,1.9,2,.4,1.6,TANN,lens=(4,3))
    g=B(-10,-16.5,-12); g.box(0,0,0,4,4,.4,LBG,True); g.cyl(0,0,5.6,.32,10.6,'z',NV,seg=24); g.cyl(0,0,12.6,2.1,.7,'y',NV,seg=56); [ (g.cyl(0,s*.36,12.6,1.8,.1,'y',WHT,seg=56),g.box(0,s*.44,12.5,.2,.06,1.4,BLKK),g.box(.42,s*.44,12.5,.95,.06,.2,BLKK)) for s in (-1,1)]
    g=B(26,-16,8); g.box(0,0,0,4,4,.4,LBG,True); g.box(0,0,.4,3,2,6,ORG_); g.box(0,-1.04,3.4,2.2,.14,2,'#0b1218','glass'); g.box(0,-1.06,1.4,2,.12,.9,WHT); g.box(0,0,6.4,3,2,.4,NV,True)
    dog(B(-22,-15,-150),'#e7dcc6','#7a4a28'); g=B(-1.5,-20.5,20); g.box(0,0,0,3,1.4,2.2,REDD,True); g.box(0,0,2.6,1,.4,.4,BLKK); g=B(-5.4,-21.4,-12); g.box(0,0,0,2,1.4,3,MBL,True); g.box(0,0,3.4,.9,.35,.5,BLKK)
    for x in (38,46): g=B(x,-18); g.box(0,0,0,6,4,1.6,DBG); g.box(0,0,1.6,5.4,3.4,.3,'#4b3424'); [flower(Group(g.mw@Matrix.Translation((x2,y2,1.8))),c) for x2,y2,c in ((-1.8,.6,REDD),(-.4,-.7,YLW),(.9,.7,REDD),(2,-.5,WHT))]
    keep=set(bpy.data.objects)-before
    for i,(x,y,h,r) in enumerate(((-128,82,15,17),(-88,96,18,19),(-46,92,16,17),(-4,100,18,19),(44,96,16,17),(96,104,20,20),(150,96,17,19))): realtree(x,y,h,r,i+3)
    for i in range(11): bush(-130+i*26,24+(i%2)*3,.4,5,1700,200+i,(('#4a5f2c','#7b8f4c'),('#55692f','#8a9b58')))
    daytowers(); TW[2]=('#7ea3bd',('#a9c3d3','#d6cfc6','#b7c5d8','#d9c6b6','#a9cfd6')); skyline(40,330,8,15,620,4,50,150)
    dusk(110,.95,ramp=('#cfe4f2','#a9d2f0','#6fb3e8'),top='#2f86d4',cloud='#ffffff',mixv=.9); light('AREA',(-70,-95,90),(10,4,3),105000,'#fff4e4',44); light('AREA',(-120,-10,34),(-10,0,5),34000,'#ffffff',26); light('AREA',(95,-80,55),(10,4,3),36000,'#dbe8ff',50); light('SUN',(-46,-62,70),(0,0,0),3.4,'#ffeed6',angle=.04)
    el=math.radians(12); az=math.radians(46); D=99; t=Vector((-2,-3.5,7)); q=t+Vector((-math.cos(az)*math.cos(el),-math.sin(az)*math.cos(el),math.sin(el)))*D
    c=camera(q,t,46); quick(out,1700,1150,spp,scale,keep,exposure=.12,look='AgX - High Contrast')
if name in('sidetrack','sidescene'):
    if name=='sidetrack': PT=Path([(-140,0,0),(-50,0,0),(50,0,0),(140,0,0)]); track(PT); ballast(PT,6.6,12,near=((0,0),70))
    else:
        for i,(x,h,r) in enumerate(((-104,13,14),(-72,17,17),(-20,15,16),(14,18,18),(62,13,14),(98,17,17))): realtree(x,40,h,r,i+3)
        for i in range(8): bush(-112+i*31,30,-.6,6,1500,300+i,(('#4a5f2c','#7b8f4c'),('#55692f','#8a9b58')))
        wall=gmat('wall','#b3bac0','#d2d7da',.06,.8,.1); block(-56,-30,60,80,-1,20,wall,.3) if False else None
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    light('AREA',(-30,-70,70),(0,0,4),60000,'#ffffff',60); light('SUN',(-30,-60,60),(0,20,0),2.6,'#fff0dc',angle=.1)
    if name=='sidetrack': camera((0,-120,13),(0,0,6.6),50,ortho=128); render(out,2000,330,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
    else: camera((0,-120,16),(0,0,15),50,ortho=240); render(out,2000,420,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')
if name in('side1','side2'):
    b=set(); Path([(-150,0,0),(-50,0,0),(50,0,0),(150,0,0)]).track() if False else None
    L=lambda x:Matrix.Translation((x,0,0)); 
    if name=='side1':
        cargo(Group(L(45))); D=22.6; m=L(45-15-1.6-10)
        F=[(ORG_,LBG,lambda g:[crate(Group(g.mw@Matrix.Translation(v)),TANN,c) for v,c in (((-2,-.8,0),'#c4161c'),((1.3,-.8,0),'#5c9e1f'),((-1.9,-.8,1.75),'#ef8d12'))]),(TEAL_,WHT,lambda g:[barrel(Group(g.mw@Matrix.Translation((x,-1,0))),c) for x,c in ((-2.3,MBL),(-.1,MBL),(2.1,YLW))])]
        for c1,c2,fl in F: under(Group(m),20); openbox(Group(m@Matrix.Translation((4.6,0,4.2))),c1,9,fill=fl); closed(Group(m@Matrix.Translation((-4.6,0,4.2))),c2,9); m=m@L(-D)
        under(Group(m),22); gondola(Group(m@Matrix.Translation((0,0,4.2))),YLW)
    else:
        express(Group(L(40)),TEAL_,WHT,'LTG 204',glow=2); [coach(Group(L(40-7-29.9*k-.2)),TEAL_,WHT,doors=ORG_,lit=1.2) for k in (1,2,3)]
    p=Path([(-140,0,0),(-50,0,0),(50,0,0),(140,0,0)])
    if name!='side1': track(p)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    light('AREA',(-30,-70,70),(0,0,4),60000,'#ffffff',60); light('AREA',(60,-60,20),(0,0,4),16000,'#ffffff',40); camera((0,-120,13),(0,0,6.6),50,ortho=128); render(out,2000,330,spp,scale,transparent=True,exposure=.1,look='AgX - High Contrast')

if name=='front':
    cargo(Group(Matrix.Identity(4))); track(Path([(-60,0,0),(-20,0,0),(20,0,0),(70,0,0)]))
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    light('AREA',(50,-60,60),(8,0,4),48000,'#fff6ea',40); light('AREA',(60,40,30),(8,0,4),16000,'#dbe8ff',40); c=camera((62,-50,24),(4,-.5,6),60); render(out,1200,900,spp,scale,transparent=True,exposure=.05,look='AgX - High Contrast')
    json.dump([tuple(w2c(bpy.context.scene,c,Vector((15.2,y,5.02))))[:2] for y in (-2,2)],open(f'{HERE}/k-front.json','w'))
