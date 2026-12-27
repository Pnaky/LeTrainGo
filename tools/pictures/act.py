import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from stage import *
name=sys.argv[1]; scale=float(sys.argv[2]); spp=int(sys.argv[3]); reset(); out=f'{HERE}/a-{name}{"-prev" if scale<1 else ""}.png'
if name in('hero','stop','night'):
    P=Path([(175,96,0),(118,78,0),(66,50,0),(24,18,0),(-10,-14,0),(-36,-52,0),(-52,-98,0)]); track(P); ballast(P,7.4,8,near=((-12,-26),44))
    plane(-900,900,-300,1400,-.6,gmat('soil','#3c4022','#5f6234',.3,.95,.5)); con=gmat('con','#8f8b86','#b7b2aa',.3,.55,.14); 
    strip(P,8.2,24,-.8,1.9,con,30,250,9); strip(P,8.0,9.1,-.8,2.02,gmat('edge','#c9c6bf','#dedbd4',.6,.6,.08),30,250,9); strip(P,10.2,10.9,1.8,1.93,gmat('yl','#d9a514','#ecc035',1.5,.55,.05),30,250,9,.02,.02); strip(P,24.2,95,-.8,.6,gmat('con2','#6f6c69','#8f8b86',.3,.5,.14),20,250,14)
    s0=corner(P,-14,-19)
    for d,o in ((s0-30,18),(s0-66,18.5),(s0-104,18)):
        f=P.frame(d,1)@Matrix.Translation((0,o,1.9)); m=bmesh.new(); bmesh.ops.create_cube(m,size=1,matrix=Matrix.Translation((0,0,1.5))@Matrix.Diagonal((9,6,3,1))); bmesh.ops.bevel(m,geom=m.edges[:],offset=.12,segments=2,affect='EDGES'); me=bpy.data.meshes.new('pl'); m.to_mesh(me); m.free(); me.materials.append(con); ob=bpy.data.objects.new('pl',me); bpy.context.scene.collection.objects.link(ob); ob.matrix_world=f; v=f.translation; bush(v.x,v.y,v.z+2.9,4.2,4600,int(d))
    for d in (s0-14,s0-48,s0-85,s0-122): v=P.frame(d,1)@Vector((0,14.5,1.9)); lamp(*v)
    for i,(x,y,r,n) in enumerate(((-64,-2,8,4500),(-78,22,11,5200),(-30,72,12,5600),(6,92,13,5600))): bush(x,y,-.6,r,n,i)
    world_ground(P,None)
    arches(P,24,s0-34,46,40); skyline(-60,560,14,34,980,4,70,250); [bush(-190+i*44+(i%3)*9,250+(i%4)*22,-3,20,1500,60+i,(('#1f3018','#3f5228'),('#27391c','#4b5c2c'))) for i in range(11)]
    before=set(bpy.data.objects); 
    express(Group(P.frame(s0-10,8.5)),RED,glow=26,lens='#dcebff')
    train_front=set(bpy.data.objects)-before
    for k in range(1,5): coach(Group(P.frame(s0-10-29.9*k-.2,9.4)),RED,lit=9)
    keep=set(bpy.data.objects)-before
    nt=name=='night'; dusk(-70,.62) if not nt else dusk(-70,.16,1.2,top='#0b1a52'); light('SUN',(90,60,26),(0,0,0),4.6 if not nt else .5,'#ff9a55',angle=.03)
    f=P.frame(s0,1)
    light('AREA',(-70,-75,46),(-8,-14,4),62000 if not nt else 9000,'#fff0de' if not nt else '#7fa6ff',46); light('AREA',(-52,-6,26),(-12,-18,6),9000,'#8fb8ff',16)
    if name=='hero': c=camera((-22.5,-50.5,9.2),(1.4,-1,8.3),24,3.2,(-15,-23,5)); c.rotation_euler.rotate_axis('Z',math.radians(-3.5)); quick(out,1920,1200,spp,scale,keep,exposure=.25,look='AgX - High Contrast')
    if name=='stop':
        g=Group(P.frame(s0+11,1)@Matrix.Translation((0,-7.6,-5.2))); g.cyl(0,0,7,.32,14,'z','#3a4045',seg=24); g.box(0,0,0,2.4,2.4,1.6,DG); g.box(.1,0,12.6,1.1,3,6.6,'#111416')
        for z,cc,on in ((17.4,'#ff1a0a',1),(14.7,'#0c3a1c',0)):
            g.cyl(.75,0,z,1.05,.3,'x','#1d2125',seg=40); g.cyl(.86,0,z,.86,.22,'x',cc,'glow14' if on else 'glass',seg=40)
            pts=[(1.12*math.cos(t),z+1.12*math.sin(t)) for t in np.linspace(-.35,math.pi+.35,18)]; g.poly(pts+[(p[0]*.88,(p[1]-z)*.88+z) for p in pts[::-1]],'x',.9,2.3,'#16191c',bevel=0)
        q=g.mw@Vector((1.4,0,17.4)); light('POINT',q,q,9000,'#ff2a14')
        c=camera(P.frame(s0+27,1)@Vector((0,-3.2,8.6)),P.frame(s0-4,1)@Vector((0,-2.6,7.6)),30,2.4,P.frame(s0+9,1)@Vector((0,-6,11))); json.dump([tuple(w2c(bpy.context.scene,c,q))[:2]],open(f'{HERE}/a-stopred.json','w'))
        render(out,1200,900,spp,scale,exposure=.2,look='AgX - High Contrast')
    if name=='night':
        for y in (-2,2):
            A=f@Vector((-10+22.2,y,4.3)); B=f@Vector((40,y*3,0)); l=light('SPOT',A,B,240000,'#e6efff'); l.data.spot_size=math.radians(46); l.data.spot_blend=.8; l.data.shadow_soft_size=.2
        c=camera(P.frame(s0+34,1)@Vector((0,-7,4.6)),P.frame(s0-8,1)@Vector((0,1.5,6.4)),38,2.2,P.frame(s0,1)@Vector((0,0,5))); render(out,1200,900,spp,scale,exposure=.7,look='AgX - High Contrast')
    json.dump([tuple(w2c(bpy.context.scene,c,Group(P.frame(s0-10,8.5)).mw@Vector((19.6,y,4.25))))[:2] for y in (-2,2)],open(f'{HERE}/a-{name}.json','w'))

if name=='six':
    L=[(RED,LG),('#1c4c9c','#d9dcde'),('#1e6b3c','#e2d9b8'),('#d9660f','#30363a'),('#23272b','#b9bec2'),('#e6b412','#30363a')]; H=[]
    for k,(c1,c2) in enumerate(L):
        y=-32+k*13; P=Path([(-170,y,0),(-60,y,0),(40,y,0),(130,y,0)]); track(P); ballast(P,6.5,6,near=((26,y),46),seed=k+3); x=[4,-2,5,-3,3,-4][k]; g=T0=Group(Matrix.Translation((x,y,0))); express(g,c1,c2,'LTG 10%d'%(k+1),glow=26,lens='#dcebff'); H+=[g.mw@Vector((19.6,s_,4.25)) for s_ in (-2,2)]
        for j in (1,2): coach(Group(Matrix.Translation((x-29.9*j-.2,y,0))),c1,c2,lit=9)
    plane(-900,900,-900,900,-.7,gmat('soil','#4a453e','#6b645a',.3,.9,.4)); skyline(-420,0,90,30,860,9,60,230)
    for y in (-39,46): [lamp(x,y,0,19,6000) for x in (-60,-20,20,52)]
    dusk(200,.6); light('SUN',(-90,50,24),(0,0,0),4.4,'#ff9a55',angle=.03); light('AREA',(80,-50,50),(10,0,4),90000,'#fff0de',50); light('AREA',(60,60,36),(10,10,4),30000,'#8fb8ff',30)
    c=camera((63,-39,14),(9,-3.5,4.4),27,4,(24,-22,5)); c.rotation_euler.rotate_axis('Z',math.radians(-2)); render(out,1800,1000,spp,scale,exposure=.2,look='AgX - High Contrast')
    json.dump([tuple(w2c(bpy.context.scene,c,q))[:2] for q in H],open(f'{HERE}/a-six.json','w'))

if name=='phone':
    W,H=9.0,19.2; g=Group(Matrix.Rotation(math.radians(-17),4,'Z')@Matrix.Rotation(math.radians(-5),4,'X')@Matrix.Rotation(math.radians(4),4,'Y')); pts=[]
    for cx,cz,a0 in ((W/2-1,H/2-1,0),(-W/2+1,H/2-1,90),(-W/2+1,-H/2+1,180),(W/2-1,-H/2+1,270)):
        for i in range(13): a=math.radians(a0+i*7.5); pts.append((cx+math.cos(a),cz+math.sin(a)))
    g.poly(pts,'y',0,.95,'#3a4048','metal',bevel=.24); g.poly([(p[0]*.985,p[1]*.993) for p in pts],'y',-.03,.05,'#050607','glass',bevel=0)
    for z,l in ((4.5,2.4),(1.6,1.4)): g.box(W/2+.02,.48,z,.14,.4,l,'#4a5058',kind='metal')
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.55,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
    light('AREA',(30,-20,16),(0,0,0),9000,'#ffb27a',14); light('AREA',(-24,-26,20),(0,0,0),7000,'#ffffff',12)
    c=camera((0,-60,3),(0,0,0),85); bpy.context.view_layer.update(); sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1000,1600
    iw,ih=W*.945,H*.965; q=[tuple(w2c(sc,c,g.mw@Vector((x,-.035,z))))[:2] for x,z in ((-iw/2,ih/2),(iw/2,ih/2),(iw/2,-ih/2),(-iw/2,-ih/2))]
    json.dump({'q':[(a,1-b) for a,b in q]},open(f'{HERE}/phone2.json','w')); render(out,1000,1600,spp,scale,transparent=True)
