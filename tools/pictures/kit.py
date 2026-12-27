"""Original brick-built models (own designs) for the Le Train Go website. 1 unit = 1 stud."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
random.seed(7)
def hexc(h):
    f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return tuple(f(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); MESH.clear()
M={}; MESH={}
def mat(c,kind='abs'):
    k=(c,kind)
    if k in M: return M[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); I=b.inputs
    I['Base Color'].default_value=hexc(c); I['Roughness'].default_value=.22; I['Coat Weight'].default_value=.25; I['Coat Roughness'].default_value=.08
    if kind=='glass': I['Roughness'].default_value=.05; I['Coat Weight'].default_value=1
    if kind=='matt': I['Roughness'].default_value=.6; I['Coat Weight'].default_value=0
    if kind=='metal': I['Metallic'].default_value=1; I['Roughness'].default_value=.25
    if kind.startswith('glow'): I['Emission Color'].default_value=hexc(c); I['Emission Strength'].default_value=float(kind[4:] or 6)
    M[k]=m; return m
def obj(me,ma,mw):
    o=bpy.data.objects.new('p',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=mw
    if not me.materials: me.materials.append(None)
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=ma; return o
def finish(bm,key,bevel=.045,sm=True):
    me=bpy.data.meshes.new('m')
    if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.6],offset=bevel,segments=2,profile=.5,affect='EDGES')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if sm:
        for p in me.polygons: p.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(35))
    MESH[key]=me; return me
def add_studs(me,w,d,h):
    bm=bmesh.new(); bm.from_mesh(me)
    for i in range(int(w)):
        for j in range(int(d)):
            t=Matrix.Translation((i+.5-w/2,j+.5-d/2,h+.09))
            r=bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=.3,radius2=.3,depth=.2,matrix=t)
            top=[e for v in r['verts'] for e in v.link_edges if all(x.co.z>h+.1 for x in e.verts)]
            bmesh.ops.bevel(bm,geom=list(set(top)),offset=.035,segments=2,affect='EDGES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(35))
def box_mesh(w,d,h,studs):
    k=('b',w,d,h,studs)
    if k in MESH: return MESH[k]
    bm=bmesh.new(); g=.025
    bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,0,h/2))@Matrix.Diagonal((w-g*2,d-g*2,h-.02,1)))
    me=finish(bm,k)
    if studs: add_studs(me,w,d,h)
    return me
def poly_mesh(key,pts,axis,a,b,bevel=.05):
    """prism: pts in the plane, extruded along axis from a to b"""
    k=('p',key,tuple(pts),axis,a,b)
    if k in MESH: return MESH[k]
    f={'y':lambda p,t:(p[0],t,p[1]),'x':lambda p,t:(t,p[0],p[1]),'z':lambda p,t:(p[0],p[1],t)}[axis]
    bm=bmesh.new(); A=[bm.verts.new(f(p,a)) for p in pts]; B=[bm.verts.new(f(p,b)) for p in pts]; n=len(pts)
    bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(n): bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    return finish(bm,k,bevel)
class Group:
    """builds parts in a local frame"""
    def __init__(s,mw=Matrix()): s.mw=mw
    def box(s,x,y,z,w,d,h,c,studs=False,kind='abs'):  # x,y centre, z bottom
        return obj(box_mesh(w,d,h,studs),mat(c,kind),s.mw@Matrix.Translation((x,y,z)))
    def poly(s,pts,axis,a,b,c,kind='abs',bevel=.05): return obj(poly_mesh('',pts,axis,a,b,bevel),mat(c,kind),s.mw)
    def cyl(s,x,y,z,r,l,axis,c,kind='abs',r2=None,seg=40,bevel=.05):
        r2=r if r2 is None else r2; k=('c',r,l,r2,seg,bevel)
        if k not in MESH:
            bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r2,depth=l); finish(bm,k,bevel)
        rot={'z':Matrix(),'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix.Rotation(math.pi/2,4,'X')}[axis]
        return obj(MESH[k],mat(c,kind),s.mw@Matrix.Translation((x,y,z))@rot)
    def row(s,x0,x1,y,z,d,h,c,studs=False,lens=(4,6,8),kind='abs'):
        x=x0
        while x<x1-.01:
            l=min(random.choice(lens),x1-x)
            if 0<x1-x-l<2: l=x1-x
            s.box(x+l/2,y,z,l,d,h,c,studs,kind); x+=l
RED,CREAM,DK,GREY,BLK,YEL,NAVY='#d3121e','#f6f1e2','#3a4148','#8b949c','#15181c','#ffc814','#0f3f92'
GRN,DGRN,BRN,TEAL,ORG,TAN,GLASS='#1fa347','#0f6b3c','#6b3b1f','#0fa3a8','#f47a16','#e0c48c','#10202c'
def rounded(x0,x1,hw,r=1.6,n=6):
    pts=[(x0,-hw),(x1-r,-hw)]+[(x1-r+r*math.sin(a),-hw+r-r*math.cos(a)) for a in [math.pi/2*i/n for i in range(1,n+1)]]
    return pts+[(x,-y) for x,y in pts[::-1]]
def bogie(g,x,r=1.05):
    g.box(x,0,1.9,7,3.4,1.1,BLK); 
    for s in (-1,1):
        g.box(x,s*2.75,1.75,6.6,.5,.8,DK); g.box(x,s*2.95,1.95,2,.3,.9,GREY)
        for dx in (-2.1,2.1): g.cyl(x+dx,s*2.3,1+r,r,.55,'y','#2a2f35'); g.cyl(x+dx,s*2.62,1+r,.45,.2,'y',GREY)
def pantograph(g,x,z):
    g.box(x,0,z,4,4,.4,GREY,True)
    for y in (-1.2,1.2):
        for a,b in (((x-1.4,z+.6),(x+1.2,z+2.1)),((x+1.2,z+2.1),(x-1,z+3.7))):
            dx,dz=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dz)
            o=g.cyl(0,0,0,.14,L,'z',DK); o.matrix_world=g.mw@Matrix.Translation(((a[0]+b[0])/2,y,(a[1]+b[1])/2))@Matrix.Rotation(math.atan2(dx,dz),4,'Y')
    g.box(x-1,0,z+3.6,.7,5.6,.3,DK)
def express(g,c=RED,s=CREAM,glow=14):
    """streamlined electric locomotive, front at x=19"""
    bogie(g,-8); bogie(g,9); g.box(.5,0,2,9,5,1.4,DK)
    g.poly(rounded(13,18.5,2.7,1.8),'z',1.5,3.4,DK); g.box(17.6,0,1.2,1.6,4.2,.5,YEL)
    for z,h,cc,f in ((3.4,1.2,c,19),(4.6,.4,s,19.1),(5,1.2,c,18.7)):
        g.row(-13,12,0,z,6,h,cc); g.poly(rounded(12.03,f,2.98,1.9),'z',z+.01,z+h-.01,cc)
    for x in (16.6,17.6):
        for y in (-1.5,-.5,.5,1.5): g.cyl(x,y,6.28,.3,.2,'z',c,bevel=.03)
    # upper body
    g.row(-13,-9,0,6.2,6,2.4,c,lens=(4,)); g.box(-1.5,0,6.2,15,5.8,2.4,c)
    for x in range(-8,6,2):
        for y in (-2.93,2.93): g.box(x+.4,y,6.45,1.3,.16,1.9,DK)
    g.box(7.5,0,6.2,3,6,2.4,c); g.box(10.5,0,6.2,3,5.7,2.4,GLASS,kind='glass'); g.box(12.6,0,6.2,1.2,6,2.4,c)
    # windscreen
    W=[(13.2,6.2),(16.3,6.2),(14.4,8.6),(13.2,8.6)]
    g.poly(W,'y',-2.55,2.55,GLASS,'glass'); 
    for y in (-2.98,2.5): g.poly([(13.2,6.2),(16.35,6.2),(14.45,8.62),(13.2,8.62)],'y',y,y+.48,c)
    g.poly([(13.4,6.2),(16.38,6.2),(14.48,8.63),(13.4,8.63)],'y',-.12,.12,c)
    g.row(-13,12,0,8.6,6,.4,s); g.poly([(12,8.6),(14.7,8.6),(14.2,9),(12,9)],'y',-2.98,2.98,s)
    g.row(-13,13,0,9,6,.4,DK,True); g.box(-4,0,9.4,6,4,.8,GREY,True); g.box(9,0,9.4,4,3,.6,c,True); pantograph(g,3,9.4)
    # lamps
    for y in (-1.75,1.75): g.cyl(18.85,y,4,.62,.4,'x',DK); g.cyl(19.02,y,4,.46,.3,'x','#fff3cf','glow%d'%glow)
    g.box(13.6,0,9,1.2,1.6,.7,c); g.cyl(14.2,0,9.35,.36,.3,'x','#fff3cf','glow%d'%glow)
    g.cyl(18.72,0,5.6,.62,.2,'x',GRN); g.poly([(-.22,5.27),(.34,5.6),(-.22,5.93)],'x',18.8,18.88,'#ffffff',bevel=.01)
def coach(g,c=RED,s=CREAM,lit=True):
    bogie(g,-9); bogie(g,9); g.box(0,0,2,8,4.6,1.4,DK); g.box(0,0,3,27.6,5.4,.4,DK)
    for z,h,cc in ((3.4,1.2,c),(4.6,.4,s),(5,1.2,c),(8.6,.4,s)): g.row(-14,14,0,z,6,h,cc)
    g.box(0,0,6.2,27.4,5.4,2.4,GLASS,kind='glass')
    for x in (-13.6,-10.4,-6,-2,2,6,10.4,13.6): g.box(x,0,6.2,.8,6,2.4,c)
    for x0,x1 in ((-10,-6.4),(-5.6,-2.4),(-1.6,1.6),(2.4,5.6),(6.4,10)):
        if lit and random.random()<.8:
            for y in (-2.72,2.72): g.box((x0+x1)/2,y,6.45,x1-x0-.3,.08,1.9,'#ffbf5c',kind='glow1.2')
    for x in (-12,12):
        for y in (-2.96,2.96): g.box(x,y,3.7,2.1,.2,4.7,s); g.box(x,y*1.02,6.3,1.3,.2,1.7,GLASS,kind='glass')
    g.row(-14,14,0,9,6,.4,DK,True)
    for x in (-8,0,8): g.box(x,0,9.4,4,2,.4,GREY,True)
def steam(g,c=DGRN,glow=14):
    for x in (-5,-1,3):
        for y in (-2.45,2.45): g.cyl(x,y,2.9,1.85,.6,'y',RED,seg=56); g.cyl(x,y*1.12,2.9,1.35,.12,'y',BLK); g.cyl(x,y*1.14,2.9,.5,.3,'y',GREY)
    for y in (-3,3): g.box(-1,y,2.2,9.4,.3,.6,GREY)
    for x in (7.5,10.3):
        for y in (-2.2,2.2): g.cyl(x,y,2,1,.5,'y',BLK); g.cyl(x,y*1.13,2,.42,.2,'y',RED)
    g.box(2,0,2.6,19,3.6,1.4,BLK); g.row(-8,12,0,4,6,.4,RED,True)
    g.cyl(3.6,0,6.6,2.25,12.6,'x',c,seg=56); 
    for x in (0,3.5,7): g.cyl(x,0,6.6,2.32,.35,'x','#e2ac2b','metal',seg=56)
    g.cyl(10.6,0,6.6,2.3,1.8,'x',BLK,seg=56); g.cyl(11.6,0,6.6,1.75,.3,'x',DK,seg=48); g.cyl(11.85,0,6.6,.4,.3,'x','#e2ac2b','metal')
    g.cyl(9.8,0,9.7,.8,2.4,'z',BLK); g.cyl(9.8,0,11.2,.95,1,'z',BLK,r2=1.4)
    g.cyl(5.2,0,9.1,.95,1.2,'z','#e2ac2b','metal'); g.cyl(5.2,0,9.8,.95,.5,'z','#e2ac2b','metal',r2=.4); g.cyl(1.8,0,9,.7,.9,'z',c)
    # cab
    g.box(-5.5,0,4.4,5,6,2.4,c); g.box(-5.5,0,6.8,4.6,5.6,2.4,GLASS,kind='glass')
    for x in (-7.6,-3.4):
        for y in (-2.6,2.6): g.box(x,y,6.8,.8,.8,2.4,c)
    g.box(-3.3,0,6.8,.5,3.4,2.4,c); g.box(-5.5,0,9.2,7,7,.4,RED,True); g.box(-5.5,0,9.6,4,4,.4,RED,True)
    g.cyl(12,0,9.1,.75,1,'x',BLK); g.cyl(12.5,0,9.1,.55,.2,'x','#fff3cf','glow%d'%glow)
    for y in (-2,2): g.cyl(12.3,y,4.9,.5,.5,'x',BLK); g.cyl(12.6,y,4.9,.36,.15,'x','#fff3cf','glow%d'%glow)
    g.poly([(11.8,3.9),(13.2,3.9),(15,1.3),(12.6,1.3)],'y',-2.6,2.6,RED)
    for y in (-1.6,-.5,.5,1.6): g.poly([(12.6,4),(13.3,4),(15.1,1.3),(14.4,1.3)],'y',y-.18,y+.18,DK)
def tender(g,c=DGRN):
    bogie(g,-3.2,.95); bogie(g,3.4,.95); g.box(0,0,3,12.6,5,.6,BLK); g.row(-6,6,0,3.6,6,2.4,c,lens=(6,)); g.row(-6,6,0,6,6,.4,'#e2ac2b',lens=(6,))
    g.box(0,0,6,11,5,.7,BLK)
    for i in range(46): 
        o=g.box(random.uniform(-4.8,4.8),random.uniform(-1.9,1.9),6.5+random.random()*.7,1,1,.8,BLK); o.matrix_world=o.matrix_world@Matrix.Rotation(random.random()*6,4,'Z')@Matrix.Rotation(random.random()-.5,4,'X')
def shunter(g,c=YEL,d=NAVY,glow=14):
    bogie(g,-5); bogie(g,5); g.row(-10,10,0,3,6,.8,BLK); g.box(0,0,2,5,5,1,DK)
    g.row(-9.5,9.5,0,3.8,6,.4,d,True); g.box(5,0,4.2,8,4,2.4,c); g.box(5,0,6.6,8,4,.8,c,True); g.box(-7.2,0,4.2,4,4,2.4,c); g.box(-7.2,0,6.6,4,4,.4,c,True)
    for x in (2.6,4,5.4,6.8):
        for y in (-2.02,2.02): g.box(x,y,4.6,.8,.12,2.2,DK)
    g.box(-2.5,0,4.2,5.4,6,2,d); g.box(-2.5,0,6.2,5,5.6,2.6,GLASS,kind='glass')
    for x in (-4.8,-.2):
        for y in (-2.6,2.6): g.box(x,y,6.2,.8,.8,2.6,d)
    g.box(-2.5,0,8.8,6.6,6.6,.4,c,True); g.cyl(-2.5,1.6,9.6,.4,.7,'z',ORG,'glow3'); g.cyl(6,0,8,.4,1.4,'z',DK)
    for s in (-1,1):
        for i,y in enumerate((-2.5,-1.5,-.5,.5,1.5,2.5)): g.box(s*10.05,y,2.2,.3,1,1.4,BLK if i%2 else YEL)
    for y in (-1.3,1.3): g.cyl(9.05,y,5.6,.55,.25,'x',DK); g.cyl(9.2,y,5.6,.42,.2,'x','#fff3cf','glow%d'%glow)
def flat(g,loads):
    bogie(g,-6.5); bogie(g,6.5); g.row(-11,11,0,3,6,.8,DK); g.row(-11,11,0,3.8,6,.4,GREY,True)
    for x,l,cc in loads:
        g.box(x,0,4.2,l,5.6,4.4,cc); g.box(x,0,8.6,l,6,.4,cc,True)
        for i in range(int(l)-1):
            for y in (-2.86,2.86): g.box(x-l/2+1+i,y,4.7,.45,.2,3.4,cc)
def signal(g,state='go',h=13):
    g.box(0,0,0,4,4,.4,GREY,True); g.box(0,0,.4,2,2,1.2,DK,True); g.cyl(0,0,h/2+.6,.42,h-1,'z',GREY)
    g.box(0,0,h-1,2.6,1.6,5.4,BLK); g.box(0,0,h+4.4,3,2,.4,BLK,True)
    for z,c,on in ((h+3,'#ff1208',state=='stop'),(h+.7,'#06d44e',state=='go')):
        g.cyl(0,-.9,z,.95,.3,'y',DK); g.cyl(0,-1.02,z,.78,.3,'y',c if on else ('#4a1210' if 'ff' in c else '#0c3b20'),'glow2.6' if on else 'glass')
        g.poly([(-1,z+.3),(-.75,z+.95),(0,z+1.15),(.75,z+.95),(1,z+.3),(.9,z+.3),(.65,z+.83),(0,z+1),(-.65,z+.83),(-.9,z+.3)],'y',-2,-.8,BLK,bevel=0)
def tree(g,h=3,c='#2f9e3f'):
    g.box(0,0,0,2,2,1.2,BRN); g.box(0,0,1.2,2,2,1.2,BRN)
    z=2.4
    for i in range(h):
        w=8-2*i*6//max(1,(h-1))//2; w=max(2,w)
        for a in (0,1): g.box(0,0,z,w-(2 if a and w>2 else 0),w-(2 if a and w>2 else 0),1.2,c if (i+a)%2 else '#3fb54e',True); z+=1.2
def house(g,w,d,fl,c,trim=CREAM,roof=NAVY,lit=.6,win=True):
    z=0; g.box(0,0,0,w+.6,d+.6,.4,GREY); z=.4
    for f in range(fl):
        g.box(0,0,z,w,d,1.2,c); 
        for i in range(3): g.box(0,0,z+1.2+i*1.2,w,d,1.2,c)
        if win:
            for ax in range(int((w-1)//3)):
                x=-w/2+2+ax*3+((w-1)%3)/2; on=random.random()<lit
                for s in (-1,1): g.box(x,s*(d/2+.02),z+1.4,2.2,.3,2.6,trim); g.box(x,s*(d/2+.1),z+1.6,1.7,.3,2.2,'#ffb84d' if on else '#23465e',kind='glow1.3' if on else 'glass')
            for ay in range(int((d-1)//3)):
                y=-d/2+2+ay*3+((d-1)%3)/2; on=random.random()<lit
                for s in (-1,1): g.box(s*(w/2+.02),y,z+1.4,.3,2.2,2.6,trim); g.box(s*(w/2+.1),y,z+1.6,.3,1.7,2.2,'#ffb84d' if on else '#23465e',kind='glow1.3' if on else 'glass')
        z+=4.8
    g.box(0,0,z,w+1,d+1,.4,trim); g.box(0,0,z+.4,w,d,.4,roof,True); return z+.8
def platform(g,l=32,canopy=True):
    g.row(-l/2,l/2,0,0,8,2.4,GREY); g.row(-l/2,l/2,0,2.4,8,.4,TAN,True); g.row(-l/2,l/2,-3.6,2.8,.8,.12,YEL,lens=(8,))
    if canopy:
        for x in (-l/2+5,0,l/2-5): g.box(x,2,2.8,1,1,8,NAVY)
        g.row(-l/2+1,l/2-1,.6,10.8,7.4,.4,RED,True)
    for x in (-l/4,l/4): g.box(x,1.6,2.8,5,1.6,1.2,BRN); g.box(x,2.4,4,5,.4,1.6,BRN)
    if canopy:
        for x in (-l/4,l/4): g.box(x,0,10.3,3,1,.5,'#ffe2a6',kind='glow8')
class Path:
    def __init__(s,pts,n=600):
        c=[Vector(p) for p in pts]; s.p=[]
        # Catmull-Rom through the points
        c=[2*c[0]-c[1]]+c+[2*c[-1]-c[-2]]; m=n//(len(c)-3)
        for i in range(1,len(c)-2):
            for k in range(m):
                t=k/m; a,b,d,e=c[i-1:i+3]
                s.p.append(.5*((2*b)+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
        s.p.append(c[-2].copy()); s.s=[0]
        for a,b in zip(s.p,s.p[1:]): s.s.append(s.s[-1]+(b-a).length)
        s.len=s.s[-1]
    def at(s,d):
        import bisect
        i=min(max(bisect.bisect(s.s,d)-1,0),len(s.p)-2); t=(d-s.s[i])/(s.s[i+1]-s.s[i]); return s.p[i].lerp(s.p[i+1],t)
    def frame(s,d,half=9):
        a,b=s.at(d-half),s.at(d+half); u=b-a; m=(a+b)/2; m.z=0
        return Matrix.Translation(m)@Matrix.Rotation(math.atan2(u.y,u.x),4,'Z')
    def track(s,a=0,b=None):
        b=b or s.len; d=a+1
        while d<b-1:
            g=Group(s.frame(d,.6)); g.box(0,0,0,2,8,.4,DK if int(d/4)%1 else '#6d767e',True); 
            for y in (-2.5,2.5): g.box(0,y,.4,1.6,1.3,.16,GREY)
            d+=4
        for side in (-2.5,2.5):
            cu=bpy.data.curves.new('r','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); n=int((b-a)/1); sp.points.add(n)
            for i in range(n+1):
                q=a+(b-a)*i/n; f=s.frame(min(max(q,.7),s.len-.7),.6); v=f@Vector((0,side,.78)); sp.points[i].co=(v.x,v.y,v.z,1)
            pr=bpy.data.curves.new('pr','CURVE'); pr.dimensions='2D'; ps=pr.splines.new('POLY'); P=[(-.32,-.38),(.32,-.38),(.32,-.28),(.14,-.2),(.14,.02),(.3,.08),(.3,.22),(-.3,.22),(-.3,.08),(-.14,.02),(-.14,-.2),(-.32,-.28)]
            ps.points.add(len(P)-1); ps.use_cyclic_u=True
            for i,(x,y) in enumerate(P): ps.points[i].co=(x,y,0,1)
            po=bpy.data.objects.new('pr',pr); cu.bevel_mode='OBJECT'; cu.bevel_object=po; bpy.context.scene.collection.objects.link(po); po.hide_render=True
            o=bpy.data.objects.new('rail',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat('#7f8890'))
def ground(x0,x1,y0,y1,colf,size=8):
    g=Group()
    for x in range(int(x0),int(x1),size):
        for y in range(int(y0),int(y1),size): 
            c=colf(x+size/2,y+size/2)
            if c: g.box(x+size/2,y+size/2,-.4,size,size,.4,c,True)
def world(top='#0b3f94',mid='#4f93d8',hor='#ffd3a0',strength=1.0,bottom='#33557a'):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; bg.inputs[1].default_value=strength
    tc=n.nodes.new('ShaderNodeTexCoord'); sx=n.nodes.new('ShaderNodeSeparateXYZ'); cr=n.nodes.new('ShaderNodeValToRGB'); n.links.new(tc.outputs['Generated'],sx.inputs[0]); n.links.new(sx.outputs[2],cr.inputs[0]); n.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements; e[0].position=0; e[0].color=hexc(hor); e[1].position=.62; e[1].color=hexc(top); m=e.new(.2); m.color=hexc(mid)
def light(kind,loc,target,energy,color='#ffffff',size=6,angle=.05):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=hexc(color)[:3]
    if kind=='AREA': l.size=size
    if kind=='SUN': l.angle=angle
    o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,target,lens,fstop=None,focus=None,shift=(0,0),ortho=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=2000; c.shift_x,c.shift_y=shift
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus)-Vector(loc)).length
    o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
def render(path,w,h,spp=64,scale=1,transparent=False,exposure=0,look='AgX - Medium High Contrast'):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=5; s.cycles.adaptive_threshold=.03
    s.cycles.sample_clamp_indirect=4; s.render.film_transparent=transparent; s.render.resolution_x=int(w*scale); s.render.resolution_y=int(h*scale); s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exposure
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
