import sys,pathlib,json; sys.path.insert(0,str(pathlib.Path(__file__).parent))
import real; from real import *
from bpy_extras.object_utils import world_to_camera_view as w2c
RED='#c4101b'
def dusk(rot=0,k=1.0,sat=1.5,tint='#ff9a5a',top='#1b2f7a',ramp=('#ff8a3c','#ff9d6e','#a06a9c'),cloud='#ffc08a',mixv=.72):
    """photo of an evening sky with stronger colours"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; N=n.nodes.new; L=n.links.new; bg=n.nodes['Background']; bg.inputs[1].default_value=k
    e=N('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(ASSETS+'venice_sunset_1k.hdr'); mp=N('ShaderNodeMapping'); tc=N('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2]=math.radians(rot); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],e.inputs[0])
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; L(e.outputs[0],hs.inputs['Color'])
    sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0]); r=N('ShaderNodeValToRGB'); el=r.color_ramp.elements; el[0].position=0; el[0].color=hexc(ramp[0]); el[1].position=.55; el[1].color=hexc(top); a=el.new(.1); a.color=hexc(ramp[1]); b=el.new(.24); b.color=hexc(ramp[2]); L(sx.outputs[2],r.inputs[0])
    # wisps of clouds lit from below
    m2=N('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1.4,1.4,7); L(tc.outputs['Generated'],m2.inputs[0]); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.62; no.inputs['Distortion'].default_value=.6; L(m2.outputs[0],no.inputs[0]); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.48; cr.color_ramp.elements[1].position=.7; L(no.outputs[0],cr.inputs[0])
    mc=N('ShaderNodeMix'); mc.data_type='RGBA'; L(cr.outputs[0],mc.inputs[0]); L(r.outputs[0],mc.inputs[6]); mc.inputs[7].default_value=hexc(cloud)
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=mixv; L(hs.outputs[0],mx.inputs[6]); L(mc.outputs[2],mx.inputs[7]); L(mx.outputs[2],bg.inputs[0])
TW=[.2,1.5,('#3a3f66',None)]
def tower(x,y,w,d,h,rot=0,seed=0,lit=None,base='#4a4a6e'):
    lit=TW[0]; k='tw%d'%(seed%5)
    if (k,'t') not in M:
        m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
        tc=N('ShaderNodeTexCoord'); sep=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sep.inputs[0]); ad=N('ShaderNodeMath'); L(sep.outputs[0],ad.inputs[0]); L(sep.outputs[1],ad.inputs[1]); co=N('ShaderNodeCombineXYZ'); L(ad.outputs[0],co.inputs[0]); L(sep.outputs[2],co.inputs[1])
        br=N('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=2.6+seed%3; br.inputs['Row Height'].default_value=3.4; br.inputs['Mortar Size'].default_value=.45; br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(0,0,0,1); L(co.outputs[0],br.inputs[0])
        gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=1-lit; L(br.outputs[0],gt.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=TW[1]; L(gt.outputs[0],mu.inputs[0]); L(mu.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=hexc(('#ffcf8a','#ffe2b0','#ffc070','#bfe0ff','#ffd79a')[seed%5])
        mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(br.outputs['Fac'],mx.inputs[0]); mx.inputs[6].default_value=hexc(TW[2][0]); mx.inputs[7].default_value=hexc((TW[2][1] or (base,'#7d6a7e','#5a5c86','#8a7384','#52608c'))[seed%5]); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.25; M[(k,'t')]=m
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,0,h/2))@Matrix.Diagonal((w,d,h,1))); me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(M[(k,'t')]); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation((x,y,-1))@Matrix.Rotation(math.radians(rot),4,'Z')
def skyline(cx,cy,ang,n,spread,seed=1,hmin=40,hmax=170):
    r=random.Random(seed); a=math.radians(ang); u=(math.cos(a),math.sin(a))
    for i in range(n):
        t=(i/(n-1)-.5)*spread+r.uniform(-6,6); dd=r.uniform(-30,40); h=r.uniform(hmin,hmax)*(1-.5*abs(t)/spread); x,y=cx+u[0]*t-u[1]*dd,cy+u[1]*t+u[0]*dd; w=r.uniform(16,30); rr=ang+r.choice((0,0,8,-12)); tower(x,y,w,w*r.uniform(.7,1.1),h,rr,r.randrange(5))
        if r.random()<.35: tower(x,y,w*.55,w*.5,h*1.22,rr,r.randrange(5))
def arches(P,a,b,off,rad,step=15,wood='#d9dde0',glass='#5fb4e6'):
    """glass station hall along the path"""
    d=a; rings=[]
    while d<=b:
        f=P.frame(min(max(d,2),P.len-2),1); c=f@Matrix.Translation((0,off,0)); rings.append(c)
        cu=bpy.data.curves.new('a','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1.1; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); K=36; sp.points.add(K)
        for i in range(K+1): t=math.pi*i/K; sp.points[i].co=(0,-rad*math.cos(t),rad*.82*math.sin(t),1)
        o=bpy.data.objects.new('a',cu); bpy.context.scene.collection.objects.link(o); o.matrix_world=c; cu.materials.append(mat(wood,'tile')); d+=step
    gm=mat(glass,'clear'); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.12; gm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.02; gm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1
    K=14
    for c0,c1 in zip(rings,rings[1:]):
        V=[];F=[]
        for c in (c0,c1):
            for i in range(K+1): t=math.pi*i/K; V.append(tuple(c@Vector((0,-rad*math.cos(t),rad*.82*math.sin(t)))))
        F=[(i,i+1,K+1+i+1,K+1+i) for i in range(K)]; me=bpy.data.meshes.new('g'); me.from_pydata(V,[],F); me.materials.append(gm); o=bpy.data.objects.new('g',me); bpy.context.scene.collection.objects.link(o)
        for i in range(1,K):
            a_,b_=Vector(V[i]),Vector(V[K+1+i]); cu=bpy.data.curves.new('l','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.35; sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(*a_,1); sp.points[1].co=(*b_,1); o=bpy.data.objects.new('l',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(wood,'tile'))
def lamp(x,y,z=0,h=15,e=2600):
    g=Group(Matrix.Translation((x,y,z))); g.cyl(0,0,h/2,.28,h,'z','#20262b',seg=20); g.cyl(0,0,.4,.8,.8,'z','#20262b',seg=24); g.cyl(0,0,h+.7,.9,1.3,'z','#ffe0ac','glow9',seg=28); g.cyl(0,0,h+1.5,1.15,.3,'z','#20262b',seg=28); l=light('POINT',(x,y,z+h-1),(x,y,0),e,'#ffc983'); l.data.shadow_soft_size=1
def world_ground(P,near,inner=True,n=60000,box=(-80,60,-70,50),seed=5):
    G=[('#3d6a1c','#8fb83c'),('#356018','#7fae38'),('#4a7a20','#a0c44a'),('#38661f','#86b03c')]; rng=np.random.default_rng(seed); pts=np.array([(p.x,p.y) for p in P.p]); pos=[];sz=[]
    X=rng.uniform(box[0],box[1],n); Y=rng.uniform(box[2],box[3],n)
    for x,y in zip(X,Y):
        D=(pts[:,0]-x)**2+(pts[:,1]-y)**2; i=int(D.argmin()); d=math.sqrt(D[i]); u=pts[min(i+3,len(pts)-1)]-pts[max(i-3,0)]; side=u[0]*(y-pts[i][1])-u[1]*(x-pts[i][0])
        if d<7.6 or (inner and side>0): continue
        if math.sin(x*.21+1.3)*math.cos(y*.17)+rng.normal(0,.5)<-.7: continue
        pos.append((x,y,-.55)); sz.append(rng.uniform(.5,1.15))
    scatter(pos,sz,tufts(),[leafmat(*q) for q in G],.12,8)
def quick(path,w,h,spp,scale,keep=None,**k):
    """main picture and, for the matte, the same view with only the kept objects"""
    sc=bpy.context.scene; render(path,w,h,spp,scale,**k)
    if keep:
        for o in bpy.data.objects:
            if o.type in('MESH','CURVE','FONT') and o not in keep: o.hide_render=True
        sc.render.engine='CYCLES'; render(path.replace('.png','-matte.png'),w,h,4,scale,transparent=True)
def corner(P,x,y): return P.s[min(range(len(P.p)),key=lambda i:(P.p[i]-Vector((x,y,0))).length)]

DAY=dict(ramp=('#ffe3b0','#ffd9a8','#8fd0f2'),top='#1573cf',cloud='#ffffff',mixv=.93)
def daytowers(): TW[0]=.06; TW[1]=.8; TW[2]=('#3f86ad',('#7fb9d6','#d9c7b6','#a3b7d8','#e6b9a0','#8fd0d0'))
