import sys,pathlib,json; sys.path.insert(0,str(pathlib.Path(__file__).parent))
from real import *
from bpy_extras.object_utils import world_to_camera_view as w2c
name=sys.argv[1]; scale=float(sys.argv[2]); spp=int(sys.argv[3]); reset()
out=f'{HERE}/n-{name}{"-prev" if scale<1 else ""}.png'
T=lambda x,y,a=0,z=0:Group(Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(a),4,'Z'))
def grass(cond,n,seed=8,z=-.55,lo=.6,hi=1.35,box=(-90,90,-60,90)):
    rng=np.random.default_rng(seed); pos=[];sz=[]
    for _ in range(n):
        x,y=rng.uniform(box[0],box[1]),rng.uniform(box[2],box[3])
        if cond(x,y) and math.sin(x*.21+1.3)*math.cos(y*.17)+rng.normal(0,.5)>-.4: pos.append((x,y,z)); sz.append(rng.uniform(lo,hi))
    scatter(pos,sz,tufts(),[leafmat('#4a5a22','#8a9444'),leafmat('#3c5220','#6f8238'),leafmat('#6b6a30','#a59a58'),leafmat('#435a26','#7a8c40')],.12,seed)
if name=='lights':
    P=Path([(-150,34,0),(-90,20,0),(-40,6,0),(0,0,0),(40,2,0),(90,14,0)]); track(P); ballast(P,7.4,8,near=((18,0),48)); plane(-600,600,-300,900,-.6,gmat('soil','#434526','#666638',.25,.95,.4))
    grass(lambda x,y:min((Vector((x,y,0))-p).length for p in P.p[::14])>7.8,30000)
    for i,(x,y,r,n) in enumerate(((-30,34,9,4500),(10,40,10,5000),(46,36,8,4500),(-70,48,11,5000))): bush(x,y,-.6,r,n,i)
    s0=P.s[min(range(len(P.p)),key=lambda i:abs(P.p[i].x-14))]
    f=P.frame(s0-10,8.5); express(Group(f),glow=60,lens='#fff1d6')
    for k in (1,2,3): coach(Group(P.frame(s0-10-29.9*k-.2,9.4)),lit=26)
    for y in (-2.02,2.02):
        a=f@Vector((21.4,y,4.3)); b=f@Vector((60,y*3,0)); l=light('SPOT',a,b,160000,'#ffe9c4'); l.data.spot_size=math.radians(40); l.data.spot_blend=.7; l.data.shadow_soft_size=.25
    hdri(ASSETS+'pedestrian_overpass_1k.hdr',150,.34); light('AREA',(-40,-60,50),(0,0,0),60000,'#8fb0e8',50)
    camera((43,-31,10),(13.5,1,4.4),36,2.4,(19,0,4.4)); render(out,1200,900,spp,scale,exposure=.3,look='AgX - Medium High Contrast')
if name=='yard':
    S=[]
    for k in range(4):
        y=k*17; P=Path([(-170,y,0),(-60,y,0),(40,y,0),(120,y,0)]); track(P); ballast(P,8.5,6,near=((14,y),52),seed=k+3); S.append(P)
    plane(-600,600,-300,900,-.6,gmat('soil','#4a4e2a','#6d7040',.3,.95,.5)); grass(lambda x,y:y<-8.5 or y>60,70000,box=(-90,70,-60,110))
    express(T(-1,0)); coach(T(-30.9,0)); coach(T(-60.8,0))
    shunter(T(7,17)); [flatc(T(7-23.5-23*j,17),j) for j in range(2)] if 'flatc' in globals() else None
    B='#1d3f73'; express(T(-14,34),B,'#c9ccce','LTG 102'); coach(T(-43.9,34),B,'#c9ccce'); coach(T(-73.8,34),B,'#c9ccce')
    G='#1f5136'; express(T(4,51),G,'#d9c9a0','LTG 103'); coach(T(-25.9,51),G,'#d9c9a0'); coach(T(-55.8,51),G,'#d9c9a0')
    for i in range(7): bush(-90+i*28,76+(i%2)*6,-.6,10,4200,i)
    hdri(ASSETS+'san_giuseppe_bridge_2k.hdr',0,.8); light('SUN',(50,-70,52),(0,0,0),5,'#ffdfb8',angle=.025)
    camera((49,-42,33),(1,17,2.5),38,3.2,(16,6,5)); render(out,1600,1000,spp,scale,look='AgX - Medium High Contrast')
if name=='home':
    # wooden floor
    w=bpy.data.materials.new('wood'); w.use_nodes=True; nt=w.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); br=N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=120; br.inputs['Row Height'].default_value=17; br.inputs['Mortar Size'].default_value=.07; br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(.5,.5,.5,1); br.offset=.37
    L(tc.outputs['Object'],br.inputs[0]); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.02,.42,1); ad=N('ShaderNodeVectorMath'); ad.operation='ADD'; sc=N('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=37; L(br.outputs[0],sc.inputs[0]); L(tc.outputs['Object'],ad.inputs[0]); L(sc.outputs[0],ad.inputs[1]); L(ad.outputs[0],mp.inputs[0])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.8; L(mp.outputs[0],n.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=hexc('#8a6440'); r.color_ramp.elements[1].position=.68; r.color_ramp.elements[1].color=hexc('#c79d6d'); L(n.outputs[0],r.inputs[0])
    hs=N('ShaderNodeHueSaturation'); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.86; mr.inputs[4].default_value=1.1; L(br.outputs[0],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(r.outputs[0],hs.inputs['Color']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(br.outputs['Fac'],mx.inputs[0]); L(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=hexc('#3a2614'); L(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.38; bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.1; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    f=plane(-300,300,-200,400,0,w); f.rotation_euler[2]=math.radians(12)
    pts=[(70*math.cos(a)-20,46*math.sin(a)+62,0) for a in np.linspace(-2.75,.6,14)]; P=Path(pts); track(P)
    s0=P.s[min(range(len(P.p)),key=lambda i:abs(P.p[i].x-27)+(P.p[i].y>60)*99)]; express(Group(P.frame(s0-10,8.5))); [coach(Group(P.frame(s0-10-29.9*k-.2,9.4)),lit=.6) for k in (1,2)]
    # room: wall, sofa block, rug, curtains of light
    plane(-500,500,-200,500,-.02,mat('#cfc6b8','matt')); wl=block(-500,500,230,236,0,300,mat('#d9d4ca','matt')); block(-500,500,228,230,0,9,mat('#f0eee8','matt')); block(30,46,150,166,0,15,mat('#e9e5dc','matt'),2); bush(38,158,15,13,9000,4)
    # window frame between the lamp and the wall
    fr=mat('#e8e6e0','matt'); [block(-210,-208,y,y+4,0,260,fr) for y in (60,108,156,204)]; [block(-210,-208,40,240,z,z+4,fr) for z in (60,150)]
    light('SUN',(-120,-30,95),(0,30,0),3.4,'#ffe6c8',angle=.02)
    W,H=9.0,19.2
    g=Group(Matrix.Translation((-7.5,-14,.9))@Matrix.Rotation(math.radians(9),4,'Z')@Matrix.Rotation(math.radians(-19),4,'X')); pts=[]
    for cx,cz,a0 in ((W/2-1,H-1,0),(-W/2+1,H-1,90),(-W/2+1,1,180),(W/2-1,1,270)):
        for i in range(13): a=math.radians(a0+i*7.5); pts.append((cx+math.cos(a),cz+math.sin(a)))
    pm=mat('#23262a','metal'); g.poly(pts,'y',0,.95,'#2b2f34','metal',bevel=.22); g.poly([(p[0]*.985,(p[1]-H/2)*.993+H/2) for p in pts],'y',-.03,.05,'#050607','glass',bevel=0)
    s=Group(Matrix.Translation((-7.5,-14,0))@Matrix.Rotation(math.radians(9),4,'Z')); s.row(-5,5,.6,0,4,1.2,LG,True,lens=(4,6)); s.row(-4,4,-1.05,0,.98,1.2,LG,True,lens=(4,)); s.row(-3,3,4.6,0,4,1.2,LG,True); s.row(-2,2,4.4,1.2,2,1.2,DG); s.row(-2,2,4.4,2.4,2,1.2,DG); s.row(-2,2,4.4,3.6,2,1.2,DG)
    for x,y,a,c,l in ((13,-21,24,RED2,4),(17.5,-17,-38,'#1d4f91',2),(9,-26,70,YL,3)): T(x,y,a).box(0,0,0,l,2,1.2,c,True)
    hdri(ASSETS+'exr/apartment.exr',60,.9); light('AREA',(-120,-40,90),(0,0,0),260000,'#fff0dc',80); light('AREA',(90,-80,80),(0,0,0),60000,'#cfe0ff',70)
    c=camera((2.5,-58,19),(-1.2,0,9.4),46,1.7,(-7.5,-14,10)); bpy.context.view_layer.update(); sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1200,1200
    iw,ih=W*.945,H*.965; q=[]
    for x,z in ((-iw/2,H/2+ih/2),(iw/2,H/2+ih/2),(iw/2,H/2-ih/2),(-iw/2,H/2-ih/2)): v=w2c(sc,c,g.mw@Vector((x,-.035,z))); q.append((v.x,1-v.y))
    json.dump({'q':q,'ratio':ih/iw},open(f'{HERE}/home.json','w')); render(out,1200,1200,spp,scale,look='AgX - Medium High Contrast',exposure=.1)

if name.startswith('p-'):
    g=T(0,0); z=2.2; s=15; R=(720,540); dx=0
    if name=='p-hub':
        g.box(0,0,0,7,4,2.6,DG); g.box(0,0,2.62,7,4,2.2,WH); g.row(-3.5,-1.5,0,4.82,4,.4,WH,True,lens=(2,)); g.row(1.5,3.5,0,4.82,4,.4,WH,True,lens=(2,)); g.box(0,0,4.82,3,4,.3,'#d5d8da'); g.box(0,.5,5.1,1.5,1.5,.28,TG); g.cyl(0,-1.1,5.14,.24,.12,'z','#bff7cd','glow2',seg=24); [g.box(3.52,y,1.1,.12,1.3,1,BK) for y in (-1,1)]; s=14
    def cable(p,e):
        cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.21; cu.resolution_u=24; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(p)-1)
        for b,q in zip(sp.bezier_points,p): b.co=q; b.handle_left_type=b.handle_right_type='AUTO'
        o=bpy.data.objects.new('c',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(BK)); T(e[0],e[1],e[2]).box(0,0,0,2,1.6,.9,BK)
    if name=='p-motor': gg=Group(Matrix.Translation((-1,0,-1))); bogie(gg,0); gg.box(0,0,3.4,8,4,.4,DG,True); gg.box(0,0,3,7,3.6,.42,BK); cable([(2.8,0,2.1),(5,.4,1.9),(6.4,2.8,.5),(4.6,5.2,.3),(3,5.6,.45)],(2.2,5.8,12)); s=16; z=1.2; dx=1
    if name=='p-medium': g.box(-1,0,0,6,2.9,2.8,LG); g.box(-1,0,2.82,6,2,.4,LG,True); g.box(-4.1,0,.3,.4,2.4,2.2,DG); g.cyl(2.2,0,1.4,1.2,.5,'x',DG,seg=40); g.box(2.5,0,1.28,.12,.75,.24,BK); g.box(2.5,0,1.02,.12,.24,.75,BK); cable([(-4.2,0,1.2),(-6,.4,.9),(-6.2,3.6,.25),(-3,4.8,.3),(-1.6,4.8,.45)],(-.6,4.8,0)); s=15; z=1; dx=-.8
    if name=='p-light':
        T(0,0,0).box(-1,0,0,2,1.8,.9,BK); 
        for sy in (-1,1): 
            cu=[(0,sy*.4,.45),(2.4,sy*1.2,.5),(3.4,sy*2.9,.25),(5,sy*2.6,.25)]
            c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=.1; c.resolution_u=20; sp=c.splines.new('BEZIER'); sp.bezier_points.add(3)
            for b,q in zip(sp.bezier_points,cu): b.co=q; b.handle_left_type=b.handle_right_type='AUTO'
            o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat(BK)); g.cyl(5.2,sy*2.6,.3,.28,.5,'x','#e8edf2','clear',seg=24); g.cyl(5.2,sy*2.6,.3,.16,.4,'x','#fff3d2','glow9',seg=20)
        s=11; z=.5; dx=2
    pl=plane(-60,60,-60,60,0,mat('#ffffff','matt')); pl.is_shadow_catcher=True
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    light('AREA',(-26,-18,40),(0,0,0),15000,'#ffffff',22); light('AREA',(34,-26,18),(0,0,2),4200,'#ffffff',14)
    camera((30+dx,-46,33+z),(dx,0,z),50,ortho=s); render(out,*R,spp,scale,transparent=True,look='AgX - Medium High Contrast')
