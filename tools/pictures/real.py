"""Realistic versions: product-photo plastic, detailed trains, real ground. Own designs, no copies of sets."""
import pathlib; HERE=str(pathlib.Path(__file__).parent)+'/'; ROOT=str(pathlib.Path(__file__).resolve().parents[2])+'/'
import sys, os, pathlib
HERE=pathlib.Path(__file__).parent; sys.path.insert(0,str(HERE))
import kit
from kit import *
import numpy as np
ASSETS=f'{HERE}/assets/'
RED2,LG,DG,BK,WH,YL,TG='#c40f18','#a9afb4','#5a6167','#17191b','#f2f3f1','#f7c400','#149a43'
def mat(c,kind='abs'):
    k=(c,kind)
    if k in M: return M[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); I=b.inputs; N=nt.nodes.new; L=nt.links.new
    I['Base Color'].default_value=hexc(c); I['IOR'].default_value=1.53
    if kind in ('abs','tile'):
        oi=N('ShaderNodeObjectInfo'); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.94; mr.inputs[4].default_value=1.05; hs=N('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=hexc(c)
        L(oi.outputs['Random'],mr.inputs[0]); L(mr.outputs[0],hs.inputs['Value']); L(hs.outputs[0],I['Base Color'])
        tc=N('ShaderNodeTexCoord'); no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.9; no.inputs['Detail'].default_value=6; no.inputs['Roughness'].default_value=.7
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.75; r.inputs[3].default_value=.13; r.inputs[4].default_value=.3; L(tc.outputs['Object'],no.inputs[0]); L(no.outputs[0],r.inputs[0]); L(r.outputs[0],I['Roughness'])
        n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.3; bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.02; bu.inputs['Distance'].default_value=.12; L(tc.outputs['Object'],n2.inputs[0]); L(n2.outputs[0],bu.inputs['Height']); L(bu.outputs[0],I['Normal'])
        I['Subsurface Weight'].default_value=.06; I['Subsurface Radius'].default_value=(.3,.12,.08); I['Subsurface Scale'].default_value=.25
    elif kind=='glass': I['Roughness'].default_value=.03; I['Base Color'].default_value=hexc(c); I['Specular IOR Level'].default_value=.8
    elif kind=='clear': I['Transmission Weight'].default_value=1; I['Roughness'].default_value=.02; I['IOR'].default_value=1.2
    elif kind=='matt': I['Roughness'].default_value=.7
    elif kind=='metal': I['Metallic'].default_value=1; I['Roughness'].default_value=.3
    elif kind.startswith('glow'): I['Emission Color'].default_value=hexc(c); I['Emission Strength'].default_value=float(kind[4:] or 6)
    M[k]=m; return m
kit.mat=mat
_obj=kit.obj
def obj(me,ma,mw):
    j=lambda s:random.gauss(0,s)
    return _obj(me,ma,mw@Matrix.Translation((j(.006),j(.006),j(.003)))@Matrix.Rotation(j(.0009),4,'Z'))
kit.obj=obj
_ft=[None]
def label(g,text,x,y,z,h,c,side=1,font=str(HERE/'figtree800.ttf')):
    if not _ft[0] or _ft[0].users==0: _ft[0]=bpy.data.fonts.load(font)
    cu=bpy.data.curves.new('t','FONT'); cu.body=text; cu.font=_ft[0]; cu.size=h*1.4; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.004; o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat(c,'tile'))
    o.matrix_world=g.mw@Matrix.Translation((x,y,z))@(Matrix.Rotation(math.pi/2,4,'X') if side<0 else Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'))
def bar(g,a,b,r,c,kind='abs'):
    a,b=Vector(a),Vector(b); d=b-a; o=g.cyl(0,0,0,r,round(d.length,3),'z',c,kind,seg=16,bevel=.02); o.matrix_world=g.mw@Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return o
def grille(g,x,y,z,w,h,c,n=None):  # tile with slots on the side of the body
    s=1 if y>0 else -1; g.box(x,y,z,w,.12,h,BK); n=n or int(w/.25)
    for i in range(n): g.box(x-w/2+(i+.5)*w/n,y+s*.08,z+.08,w/n*.55,.12,h-.16,c)
def bogie(g,x,r=1.02):
    g.box(x,0,2.05,6.4,3.2,.9,BK); g.box(x,0,2.95,2,2,.45,BK)
    for s in (-1,1):
        y=s*2.72
        g.poly([(x-3.3,2.0),(x-2.7,1.55),(x-1.2,1.55),(x-.8,1.25),(x+.8,1.25),(x+1.2,1.55),(x+2.7,1.55),(x+3.3,2.0),(x+3.1,2.55),(x-3.1,2.55)],'y',min(y,y+s*.34),max(y,y+s*.34),'#24282b')
        for dx in (-2.1,2.1):
            g.box(x+dx,y+s*.42,1.6,.95,.3,.85,'#2d3236'); g.cyl(x+dx,y+s*.6,2.02,.3,.14,'y','#3a4045',seg=24,bevel=.03)
            for sx in (-.62,.62):
                for k in range(4): g.cyl(x+dx+sx,y+s*.42,1.72+k*.17,.17,.09,'z','#4a5157',seg=16,bevel=.02)
        for k in range(3): g.box(x-.45+k*.45,y+s*.4,1.5,.24,.24,.75,'#30363a')
        for dx in (-2.1,2.1):
            g.cyl(x+dx,s*2.32,1+r,r,.42,'y','#1b1e20',seg=56,bevel=.06); g.cyl(x+dx,s*2.12,1+r,r*1.14,.12,'y','#1b1e20',seg=56,bevel=.03); g.cyl(x+dx,s*2.53,1+r,.62,.05,'y','#2b3034',seg=32,bevel=.02)
def coupler(g,x,s=1):
    g.box(x+s*.9,0,1.75,1.9,.9,.5,BK); g.cyl(x+s*1.95,0,2,.42,.35,'x','#7c8389','metal',seg=28,bevel=.04)
    for y in (-1.7,1.7): g.cyl(x+s*.7,y,2.7,.26,1.2,'x',DG,seg=24); g.cyl(x+s*1.35,y,2.7,.56,.2,'x','#2b3034',seg=32,bevel=.05)
def roofline(g,x0,x1,c=DG,studs=True,z=9.4):
    g.row(x0,x1,0,z,4,.4,c,studs,lens=(4,6,8)); 
    x=x0
    while x<x1-.1:
        l=min(random.choice((4,4,6)),x1-x); l=x1-x if x1-x-l<2 else l
        for s in (-1,1): g.poly([(s*2,z+.39),(s*2.35,z+.36),(s*2.7,z+.2),(s*2.93,z-.12),(s*3,z-.55),(s*2,z-.55)],'x',x+.02,x+l-.02,c,bevel=.02)
        x+=l
def pantograph(g,x,z):
    for dx in (-1.5,1.5):
        for y in (-1.3,1.3): g.cyl(x+dx,y,z+.35,.26,.7,'z','#7a2f1c',seg=20); g.cyl(x+dx,y,z+.2,.36,.12,'z','#7a2f1c',seg=20,bevel=.02); g.cyl(x+dx,y,z+.5,.36,.12,'z','#7a2f1c',seg=20,bevel=.02)
    g.box(x,0,z+.7,3.8,.5,.22,DG); g.box(x-1.5,0,z+.7,.4,3.2,.22,DG); g.box(x+1.5,0,z+.7,.4,3.2,.22,DG)
    for s in (-1,1): bar(g,(x-1.3,s*.35,z+1),(x+1.7,s*.22,z+2.5),.13,DG); bar(g,(x+1.7,s*.22,z+2.5),(x-.7,s*.8,z+4),.09,DG)
    bar(g,(x+1.7,-.4,z+2.5),(x+1.7,.4,z+2.5),.16,BK)
    for dx in (-.35,.35): bar(g,(x-.7+dx,-2.2,z+4.05),(x-.7+dx,2.2,z+4.05),.1,'#33383c'); [bar(g,(x-.7+dx,s*2.2,z+4.05),(x-.7+dx,s*2.75,z+3.7),.1,'#33383c') for s in (-1,1)]
def curve(pts,n=8):
    out=[]
    for i in range(len(pts)-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,len(pts)-1)]
        for k in range(n):
            t=k/n; out.append(tuple(.5*(2*p1[j]+(p2[j]-p0[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(3*p1[j]-p0[j]-3*p2[j]+p3[j])*t**3) for j in (0,1)))
    return out+[pts[-1]]
def zat(c,x):
    for a,b in zip(c,c[1:]):
        if a[0]<=x<=b[0]: return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    return c[-1][1]
def express(g,c=RED2,low=LG,num='LTG 101',glow=5,lens='#dff0ff'):
    """electric express locomotive, front at x = 20"""
    bogie(g,-14.6); bogie(g,8.6); coupler(g,-20,-1)
    # underframe: transformer, tanks
    g.box(-3,0,1.75,14,4.6,1.5,DG)
    for s in (-1,1):
        for x in (-8.4,-5.7,-3,-.3,2.4): g.box(x,s*2.45,1.9,2.5,.5,1.2,'#3f464b'); g.box(x,s*2.75,2.1,2.1,.12,.8,'#4b5358')
    g.row(-20,13,0,3.4,6,.4,DG)
    # body in brick rows
    g.row(-20,11,0,3.8,6,.8,low,lens=(4,6,8)); g.row(-20,11,0,4.6,6,.4,YL,lens=(6,8)); 
    for z in (5,6.2,7.4): g.row(-20,-16.02,0,z,6,1.2,c,lens=(4,)); g.row(3,11,0,z,6,1.2,c,lens=(4,3,2))
    g.box(-6.5,0,5,19,5.7,3.6,'#22272a')
    for s in (-1,1):
        for x in range(-15,3,2):
            for z in (5.05,6.8): grille(g,x,s*2.86,z,1.92,1.65,'#30363a')
        # cab side window and door
        g.box(9.4,s*2.99,6.25,1.7,.1,2.1,BK); g.box(9.4,s*3.02,6.38,1.45,.1,1.85,'#0b1014','glass')
        g.box(6.4,s*3.0,3.95,2,.12,4.55,c); g.box(6.4,s*3.05,6.5,1.2,.1,1.5,'#0b1014','glass'); [bar(g,(6.4+d,s*3.28,4.1),(6.4+d,s*3.28,6.4),.09,LG) for d in (-1.25,1.25)]; [bar(g,(6.4+d,s*3,zz),(6.4+d,s*3.28,zz),.07,LG) for d in (-1.25,1.25) for zz in (4.1,6.4)]
        for k in range(2): g.box(6.4,s*3.0,2.5+k*.75,1.6,.7,.14,DG)
        label(g,num,-18,s*3.035,6.6,.62,WH,s); 
    g.row(-20,8,0,8.6,6,.8,c,lens=(4,6,8)); roofline(g,-20,8)
    # roof equipment
    pantograph(g,-16,9.8); g.box(-9.6,0,9.8,5,3,.6,LG,True); g.box(-2.6,0,9.8,6,3,.8,DG); [g.cyl(-4.2+k*1.9,0,10.65,.8,.16,'z','#30363a',seg=40,bevel=.03) for k in range(3)]; [g.cyl(-4.2+k*1.9,0,10.76,.62,.1,'z',BK,seg=40,bevel=.02) for k in range(3)]
    g.box(3.4,0,9.8,4,2,.4,LG,True); g.box(3.4,1,10.2,1,.5,.5,DG); bar(g,(-6.6,1.4,10.2),(1.5,1.4,10.3),.1,'#8a3c20')
    # nose: columns of curved slopes
    top={0:curve([(8,9.8),(10,9.72),(12.4,8.95),(15,7.35),(17.6,5.95),(19.6,4.95),(20.2,4.1)]),1:curve([(8,9.8),(10,9.45),(12.2,8.55),(14.8,6.95),(17.2,5.65),(18.9,4.75),(19.5,4.0)])}
    def col(k,y0,y1,x0,x1,cc,kind='abs',d=0,base=None):
        t=[(x0,zat(top[k],x0)+d)]+[p if not d else (p[0],p[1]+d) for p in top[k] if x0<p[0]<x1]+[(x1,zat(top[k],x1)+d)]
        b=(lambda x:max(3.8,zat(top[k],x)-.9)) if base is None else (lambda x:base)
        g.poly(t+[(p[0],min(b(p[0]),p[1]-.05)) for p in t[::-1]],'y',y0+.012,y1-.012,cc,kind,bevel=.025)
    edges=[8,10,12,14,16,18,19.45]
    for y0,y1 in ((-3,-2),(2,3)):
        for x0,x1 in zip(edges,edges[1:]):
            lv=int(max(0,(zat(top[1],x1)-3.98-.35)//1.2)); base=3.98+1.2*lv
            col(1,y0,y1,x0+.012,x1-.012,c,base=base)
            for k in range(lv): g.box((x0+x1)/2,(y0+y1)/2,3.98+1.2*k,x1-x0,1,1.2,c)
    for y in (-1.5,-.5,.5,1.5):
        col(0,y-.5,y+.5,8,10.6,c,base=8.4); pass
    for x in (16.5,17.5,18.5,19.4):
        zt=zat(top[0],min(x+.5,20))-.22; zt=3.98+.4*max(1,round((zt-3.98)/.4)); cc=YL if x in(17.5,) else (c if x>18 else BK)
        for q in np.arange(3.98,zt-.01,.4): g.box(x,0,q,1,4,.4,cc,q>zt-.45)
    # windscreen with a cab behind it
    col(0,-1.98,1.98,10.63,16.02,'#0c1216','glass'); g.box(12.9,0,3.85,4,3.96,1.8,BK)
    bar(g,(13.4,0,zat(top[0],13.4)+.1),(15.8,-.9,zat(top[0],15.8)+.1),.05,BK); bar(g,(15.8,-.9,zat(top[0],15.8)+.1),(15.9,.4,zat(top[0],15.9)+.08),.05,BK)
    g.box(11.2,0,3.85,.5,5.9,4.4,c)
    # lower front
    g.poly(rounded(11,20.1,2.98,2.3,10),'z',3.42,3.98,low); g.poly(rounded(11,19.6,2.9,2.3,10),'z',2.6,3.4,DG); g.poly(rounded(12.6,19.1,2.7,2.2,10),'z',1.5,2.58,'#2a2f33')
    g.box(19.3,0,1.45,.9,1.4,.7,BK); g.cyl(19.95,0,1.8,.36,.4,'x','#8a9096','metal',seg=28,bevel=.04); [ (g.cyl(19.6,yy,2.55,.24,.7,'x',DG,seg=24),g.cyl(20.0,yy,2.55,.5,.18,'x','#33383c',seg=36,bevel=.05)) for yy in (-1.55,1.55)]; [g.box(18.6-abs(yy)*.12,yy*1.0,3.05,2.2,.5,.12,'#3a4045') for yy in (-.9,-.3,.3,.9)]
    for s in (-1,1):
        o=g.box(0,0,0,.35,1.15,.5,BK); o.matrix_world=g.mw@Matrix.Translation((19.35,s*2.02,3.98))@Matrix.Rotation(s*.5,4,'Z')@Matrix.Rotation(-.2,4,'Y')
        for dy in (-.27,.27): o=g.cyl(0,0,0,.21,.12,'x',lens,'glow%g'%glow,seg=28,bevel=.03); o.matrix_world=g.mw@Matrix.Translation((19.35,s*2.02,4.23))@Matrix.Rotation(s*.5,4,'Z')@Matrix.Translation((.2,dy,0))@Matrix.Rotation(math.pi/2,4,'Y')
    g.cyl(9.9,0,9.95,.3,.5,'x',BK,seg=24); g.cyl(10.18,0,9.95,.23,.1,'x',lens,'glow%g'%glow,seg=24)
    # badge
    pass
def coach(g,c=RED2,low=LG,doors=None,lit=.35):
    doors=doors or c
    bogie(g,-9.4); bogie(g,9.4); coupler(g,14,1); coupler(g,-14,-1); g.box(0,0,1.95,8,4.4,1.3,DG)
    for s in (-1,1):
        for x in (-2.6,0,2.6): g.box(x,s*2.3,2.05,2.3,.4,1.05,'#3f464b')
    g.row(-14,14,0,3.4,6,.4,DG); 
    for s in (-1,1): g.row(-14,14,s*2.75,3.8,.5,1.6,low,lens=(4,6,8)); g.row(-14,14,s*2.75,5.4,.5,.4,WH,lens=(6,8)); g.row(-14,14,s*2.75,8.2,.5,1.2,c,lens=(4,6,8))
    g.box(0,0,3.8,27.6,4.9,.3,'#6d5a3e')
    for x in (-13.75,13.75): g.box(x,0,3.8,.5,5.9,5.6,c); g.box(x*1.012,0,4,.2,2.2,4.6,BK); g.box(x*1.016,0,6,.2,1.2,1.9,'#0b1014','glass')
    # windows, seats inside
    xs=[-8.2+i*2.34 for i in range(8)]
    for s in (-1,1):
        g.box(0,s*2.7,5.8,19.4,.12,2.4,'#5c6d78','clear'); 
        for i in range(9): g.box(-9.37+i*2.34,s*2.76,5.8,.42,.36,2.4,BK)
        g.box(0,s*2.8,5.8,19.4,.3,.22,BK); g.box(0,s*2.8,7.98,19.4,.3,.22,BK)
        for x in (-11.4,11.4):
            for d in (-.56,.56): g.box(x+d,s*2.86,3.85,1.06,.22,5.3,doors); g.box(x+d,s*2.92,5.9,.66,.18,2.5,'#0b1014','glass')
            g.box(x,s*3.0,3.3,2.4,.5,.14,DG)
            g.box(x+s*0-1.55,s*2.75,5.8,.7,.5,2.4,c); g.box(x+1.55,s*2.75,5.8,.7,.5,2.4,c)
        for x in xs: g.box(x-.5,s*1.4,4.1,.35,1.7,2.6,'#1f4f8c'); g.box(x+.1,s*1.4,4.1,1.1,1.7,1,'#1f4f8c')
    if lit>2: [g.box(x,0,5.9,2,.1,2.2,'#ffd9a0','x' and 'glow%g'%(lit*.09)) for x in (-8.2,-5.86,-3.52,-1.18,1.16,3.5,5.84,8.18)]
    g.box(0,0,9.1,27,4.6,.2,'#fff2d8','glow%g'%lit); roofline(g,-14,14)
    for x in (-9,0,9): g.box(x,0,9.8,4.2,2.6,.45,LG); [g.cyl(x-1+k*2,0,10.3,.7,.12,'z',DG,seg=36,bevel=.02) for k in range(2)]
def shunter(g,c='#d99a00',d='#1f2f4d',glow=5):
    bogie(g,-5); bogie(g,5); coupler(g,10,1); coupler(g,-10,-1); g.row(-10,10,0,3,6,.8,BK); g.box(0,0,1.8,4.6,5,1.3,DG)
    g.row(-10,10,0,3.8,6,.4,DG,True); 
    for z in (4.2,5.4): g.row(.6,9.4,0,z,4,1.2,c,lens=(4,3,2)); g.row(-9.4,-5.4,0,z,4,1.2,c,lens=(4,))
    g.row(.6,9.4,0,6.6,4,.4,DG,True); g.row(-9.4,-5.4,0,6.6,4,.4,DG,True); g.cyl(6.6,0,7.5,.45,1.2,'z',BK,seg=32); g.box(3.4,0,7,2,2,.4,LG)
    for s in (-1,1):
        for x in (2.2,4.2,6.2,8.1): grille(g,x,s*2.02,4.35,1.7,2.1,'#3a4045')
        for x0,x1 in ((.8,9.8),(-9.8,-5.6)):
            bar(g,(x0,s*2.85,6.3),(x1,s*2.85,6.3),.09,LG); [bar(g,(x,s*2.85,4.2),(x,s*2.85,6.3),.09,LG) for x in np.arange(x0,x1+.01,(x1-x0)/(4 if x1>0 else 2))]
        g.box(-2.4,s*2.75,4.2,5.6,.5,2,d); g.box(-2.4,s*2.78,8.4,5.6,.44,.4,d); g.box(-2.4,s*2.7,6.2,4.6,.14,2.2,'#0b1014','glass'); [g.box(x,s*2.75,6.2,.5,.5,2.2,d) for x in (-4.95,-2.4,.15)]
        label(g,'LTG 7',-2.4,s*3.03,5.2,.6,WH,s)
    for x in (-5,.2): g.box(x,0,4.2,.5,5.9,2.2,d); g.box(x,0,6.4,.2,5,2,'#0b1014','glass'); g.box(x,0,8.4,.5,5.9,.4,d)
    g.row(-5.8,1,0,8.8,6.6,.4,d,True); g.cyl(-2.4,1.6,9.55,.32,.6,'z','#e06a10','glow1',seg=24)
    for sx in (-1,1):
        for i in range(6): g.box(sx*10.05,-2.5+i,3.05,.12,.98,.72,YL if i%2 else BK)
        for y in (-1.3,1.3): g.cyl(sx*9.45,y,5.75,.42,.2,'x',BK,seg=32); g.cyl(sx*9.56,y,5.75,.32,.08,'x','#fff4d6','glow%g'%glow,seg=28)
# ---------- real ground ----------
def tex(m,kind):
    pass
def gmat(name,c1,c2,scale,rough=.9,bump=.3,detail=12):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=.68; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=hexc(c1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=hexc(c2)
    L(tc.outputs['Object'],n.inputs[0]); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*18; n2.inputs['Detail'].default_value=6; bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.12; L(tc.outputs['Object'],n2.inputs[0]); L(n2.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def plane(x0,x1,y0,y1,z,m):
    me=bpy.data.meshes.new('pl'); me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]); o=bpy.data.objects.new('pl',me); me.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def block(x0,x1,y0,y1,z0,z1,m,bev=.12):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Diagonal((x1-x0,y1-y0,z1-z0,1))); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES'); me=bpy.data.meshes.new('bl'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new('bl',me); bpy.context.scene.collection.objects.link(o); return o
def scatter(pos,size,child_meshes,mats,tilt=1.0,seed=1):
    """instances of the meshes on random small faces"""
    rng=np.random.default_rng(seed); n=len(pos); which=rng.integers(0,len(child_meshes),n)
    for k,cm in enumerate(child_meshes):
        idx=np.where(which==k)[0]; m=len(idx)
        if not m: continue
        p=np.asarray(pos)[idx]; s=np.asarray(size)[idx][:,None]
        nrm=np.stack([rng.normal(0,tilt,m),rng.normal(0,tilt,m),np.ones(m)],1); nrm/=np.linalg.norm(nrm,axis=1)[:,None]
        a=np.stack([rng.normal(size=m),rng.normal(size=m),rng.normal(size=m)],1); u=np.cross(nrm,a); u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(nrm,u)
        V=np.concatenate([p+(-u-v)*s/2,p+(u-v)*s/2,p+(u+v)*s/2,p+(-u+v)*s/2],1).reshape(-1,3); F=np.arange(4*m).reshape(-1,4)
        me=bpy.data.meshes.new('sc'); me.vertices.add(4*m); me.vertices.foreach_set('co',V.ravel()); me.loops.add(4*m); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start',np.arange(0,4*m,4)); me.update(calc_edges=True)
        o=bpy.data.objects.new('sc',me); bpy.context.scene.collection.objects.link(o); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.show_instancer_for_render=False
        c=bpy.data.objects.new('ch',cm); bpy.context.scene.collection.objects.link(c); c.parent=o
        if not cm.materials: cm.materials.append(mats[k%len(mats)])
def rocks():
    out=[]
    for k in range(6):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.5); rg=random.Random(k)
        pl=[(Vector((rg.gauss(0,1),rg.gauss(0,1),rg.gauss(0,1))).normalized(),rg.uniform(.24,.42)) for _ in range(11)]
        for v in bm.verts:
            for n,d in pl:
                q=v.co.dot(n)
                if q>d: v.co-=n*(q-d)
            v.co.z*=.8
        me=bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); out.append(me)
    return out
def rockmats(cols=('#8f8a82','#7c7871','#a29c92','#6e6a66','#98897a','#83807d')): return [gmat('r%d'%i,c,'#%02x%02x%02x'%tuple(min(255,int(int(c[j:j+2],16)*1.22)) for j in (1,3,5)),3,.88,.25,5) for i,c in enumerate(cols)]
def leafmat(c,c2):
    m=gmat('leaf'+c,c,c2,.9,.5,0,2); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0; m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.0; return m
def tufts():
    out=[]
    for k in range(4):
        rg=random.Random(k+50); V=[];F=[]
        for b in range(16):
            a=rg.uniform(0,6.28); x,y=rg.gauss(0,.22),rg.gauss(0,.22); h=rg.uniform(.6,1.5); w=rg.uniform(.025,.05); lx,ly=math.cos(a)*rg.uniform(.1,.6),math.sin(a)*rg.uniform(.1,.6); px,py=-math.sin(a)*w,math.cos(a)*w; i=len(V)
            for t in (0,.4,.75,1): 
                q=t*t; ww=(1-t)**.6; V+= [(x+lx*q+px*ww,y+ly*q+py*ww,h*t),(x+lx*q-px*ww,y+ly*q-py*ww,h*t)]
            F+=[(i+2*j,i+2*j+1,i+2*j+3,i+2*j+2) for j in range(3)]
        me=bpy.data.meshes.new('tuft'); me.from_pydata(V,[],F); [setattr(p,'use_smooth',True) for p in me.polygons]; out.append(me)
    return out
def leaves():
    out=[]
    for k in range(3):
        me=bpy.data.meshes.new('lf'); l,w=1,.42+.08*k; me.from_pydata([(-l/2,0,0),(-l/6,w/2,.09),(l/4,w/2.4,.07),(l/2,0,-.05),(l/4,-w/2.4,.07),(-l/6,-w/2,.09),(0,0,-.02)],[],[(0,6,1),(1,6,2),(2,6,3),(3,6,4),(4,6,5),(5,6,0)]); [setattr(p,'use_smooth',True) for p in me.polygons]; out.append(me)
    return out
def bush(cx,cy,cz,r,n,seed,cols=(('#2f4a1c','#5f7d33'),('#3a5a22','#7c9440'),('#28431a','#4f6b2a'))):
    rng=np.random.default_rng(seed); c=rng.normal(size=(9,3)); c/=np.linalg.norm(c,axis=1)[:,None]; c*=r*.55; c[:,2]=np.abs(c[:,2])*.9
    k=rng.integers(0,9,n); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=c[k]+d*(r*.52*rng.uniform(.75,1.05,n)[:,None]); p[:,2]+=r*.45; p+=np.array([cx,cy,cz]); p=p[p[:,2]>cz]
    scatter(p,rng.uniform(.55,1.1,len(p)),leaves(),[leafmat(*q) for q in cols],1.2,seed)
def hdri(path,rot=0,strength=1.0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; bg.inputs[1].default_value=strength; e=n.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(path); mp=n.nodes.new('ShaderNodeMapping'); tc=n.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2]=math.radians(rot); n.links.new(tc.outputs['Generated'],mp.inputs[0]); n.links.new(mp.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],bg.inputs[0]); return bg
def ballast(P,half=7.2,dens=9,x_lim=None,seed=3,near=None):
    """stones along the path; near = (point, radius) keeps the dense part close to the camera"""
    rng=np.random.default_rng(seed); pts=np.array([(p.x,p.y) for p in P.p]); pos=[];size=[]
    L=P.len; n=int(L*2*half*dens); d=rng.uniform(1,L-1,n); o=rng.uniform(-half,half,n); 
    for a,b in zip(d,o):
        q=P.at(a); 
        if near:
            r=math.hypot(q.x-near[0][0],q.y-near[0][1]); 
            if r>near[1] and rng.random()>max(.12,(near[1]/r)**2): continue
        t=(P.at(min(a+.5,L))-P.at(max(a-.5,0))).normalized(); x,y=q.x-t.y*b,q.y+t.x*b
        e=max(0,abs(b)-(half-1.6))/1.6; pos.append((x,y,-.3-e*.25+rng.uniform(-.1,.1)+(.18 if abs(b)>4.6 else 0))); size.append(rng.uniform(.4,.95))
    scatter(pos,size,rocks(),rockmats(),1.5,seed); return len(pos)

def strip(P,o0,o1,z0,z1,m,a=2,b=None,seg=10,gap=.12,bev=.1):
    """slabs along the path between two side distances"""
    b=b or P.len-2; d=a
    while d<b-1:
        e=min(d+seg,b); c=[]
        for t in np.linspace(d+gap/2,e-gap/2,6):
            q=P.at(t); u=(P.at(min(t+.6,P.len))-P.at(max(t-.6,0))).normalized(); c.append((q,Vector((-u.y,u.x,0))))
        ring=[q+n*o0 for q,n in c]+[q+n*o1 for q,n in c[::-1]]
        bm=bmesh.new(); A=[bm.verts.new((v.x,v.y,z0)) for v in ring]; B=[bm.verts.new((v.x,v.y,z1)) for v in ring]; k=len(ring); bm.faces.new(B)
        for i in range(k): bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); top=[ed for ed in bm.edges if all(abs(v.co.z-z1)<1e-4 for v in ed.verts)]; bmesh.ops.bevel(bm,geom=top,offset=bev,segments=2,affect='EDGES')
        me=bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new('st',me); bpy.context.scene.collection.objects.link(o); d=e

import kit as _k
def track(P,a=0,b=None):
    n=len(bpy.data.objects); P.track(a,b)
    for o in list(bpy.data.objects):
        if o.name.startswith('rail'): o.data.materials.clear(); o.data.materials.append(mat('#6a7076','tile'))

# ---------- toys around the track, all built from bricks ----------
BL,OR,TE,LI,PK,BR='#0a63c2','#f26a12','#0aa3a6','#9ccb1c','#e8488a','#6d3b1e'
def car(g,c=BL,roof=WH):
    g.box(0,0,.7,9,4,.4,DG); g.row(-4.5,4.5,0,1.1,4,.8,c,lens=(3,4)); 
    for x in (-2.8,2.8):
        for s in (-1,1): g.cyl(x,s*2.05,.95,.95,.6,'y','#1a1c1e',seg=40,bevel=.1); g.cyl(x,s*2.36,.95,.5,.06,'y',LG,seg=28,bevel=.02); g.poly([(x-1.45,1.1),(x-1.1,2.05),(x+1.1,2.05),(x+1.45,1.1),(x+1.1,1.1),(x+.8,1.8),(x-.8,1.8),(x-1.1,1.1)],'y',s*1.95-.12,s*1.95+.12,BK)
    g.box(3.5,0,1.9,2,4,.4,c,True); g.box(-3.5,0,1.9,2,4,.4,c,True); g.box(-.2,0,1.9,4.4,3.7,1.5,'#0b1014','glass'); [g.box(x,0,1.9,.3,4,1.5,c) for x in (-2.35,.1)]; g.poly([(2,1.9),(3,1.9),(2,3.4)],'y',-1.8,1.8,'#0b1014','glass'); g.box(-.4,0,3.4,4,4,.4,roof,True)
    for s in (-1,1): g.cyl(4.5,s*1.4,1.5,.3,.12,'x','#fff4d8','glow3',seg=24); g.cyl(-4.5,s*1.4,1.5,.3,.12,'x','#e01010','glow2',seg=24)
    g.box(4.45,0,1.15,.2,1.6,.4,LG)
def btree(g,h=5,cols=('#1f8f35','#37a83a','#5cbf3a'),r=5,fruit=None,seed=1):
    q=random.Random(seed); [g.cyl(0,0,.6+i*1.2,.95,1.18,'z',BR,seg=32,bevel=.06) for i in range(3)]; z=3.6
    for i in range(h*2):
        k=1-abs(i-h*.8)/(h*1.5); a=int(max(1,round(r*k/2)))*2
        for w,d,x,y in ((a,2,0,1),(a,2,0,-1),(2,a,1,0),(2,a,-1,0)) if i%2 else ((2,a,0,0),(a,2,0,0),(a-2,a-2,0,0)):
            if w>0 and d>0: g.box(x+q.choice((0,0,1,-1))*.5*0,y,z+q.uniform(-.003,.003)+(.004 if w==2 else 0),w,d,.6,q.choice(cols),True)
        if fruit and i%2==0:
            for _ in range(2): an=q.uniform(0,6.28); g.cyl((a/2+.1)*math.cos(an),(a/2+.1)*math.sin(an),z+.3,.42,.5,'z',fruit,seg=24)
        z+=.6
def pine(g,h=5):
    g.cyl(0,0,.6,.9,1.2,'z',BR,seg=32); z=1.2
    for i in range(h):
        w=2*(h-i)
        for k in range(2): w2=w-k*1 if w>2 else 2; g.box(0,0,z,w,w2 if w2%1==0 else w,.6,'#177a35' if k else '#259444',True); g.box(0,0,z+.003,w2,w,.6,'#177a35' if k else '#259444',True); z+=.6
    g.cyl(0,0,z+.4,.5,.8,'z','#259444',r2=.1,seg=24)
def flower(g,c): g.cyl(0,0,.5,.12,1,'z','#3aa63a',seg=10,bevel=0); g.cyl(0,0,1.15,.5,.3,'z',c,seg=20); g.cyl(0,0,1.36,.24,.16,'z',YL,seg=16,bevel=.02)
def kiosk(g,a=TE,b=WH):
    g.box(0,0,0,14,10,.4,DG,True)
    for r in range(3): [g.box(x,4,.4+1.2*r,4 if abs(x)<5 else 3,1,1.2,a) for x in (-5,-1.5,2.5,5.5)]; [g.box(s*6,y,.4+1.2*r,1,l,1.2,a) for s in (-1,1) for y,l in ((2,3),(-1.5,4),)]
    for x in (-4.5,-1.5,1.5,4.5): g.box(x,-3.2,.4,3,1,2.4,OR if int(x+4.5)%6==0 else YL)
    g.box(0,-3.4,2.8,12,2,.4,WH,True); [g.box(s*6,-3.2,2.8,1,1,3.4,a) for s in (-1,1)]; [g.box(s*6,y,4,1,1,2.2,a) for s in (-1,1) for y in (0,3.5)]; g.box(0,4,4,12,1,2.2,a)
    for i in range(7): g.poly([(-3,6.2),(-6.2,4.9),(-6.2,4.5),(-3,5.8)],'x',-7+i*2+.02,-5+i*2-.02,RED2 if i%2==0 else WH)
    g.row(-7,7,.5,6.2,7,.4,b,True); g.row(-7,7,.5,6.6,5,.4,a,True); g.box(0,-1.8,7,8,1,2,BL); 
    for x,c in ((-4,OR),(-2.6,RED2),(-1.2,LI),(1.6,YL),(3,PK)): g.cyl(x,-3.4,3.5,.45,.7,'z',c,seg=24)
def dog(g,c=WH,e=BR):
    for x in (-1.2,1.2):
        for y in (-.5,.5): g.box(x,y,0,.95,.95,1.2,c)
    g.box(0,0,1.2,4,2,1.2,c,True); g.box(.5,0,2.4,1,2,.4,e,True); g.box(2.1,0,2.2,2,2,1.4,c); g.box(3.3,0,2.2,.7,1.2,.7,c); g.cyl(3.7,0,2.75,.26,.2,'x',BK,seg=20); g.box(1.9,0,3.6,2,2,.4,e,True); [g.box(1.6,s*1.15,2.5,.9,.35,1.3,e) for s in (-1,1)]; [g.cyl(3.13,s*.55,3.05,.2,.1,'x',BK,seg=18) for s in (-1,1)]; g.box(-2.3,0,2.2,.5,.6,1.5,c); g.box(3.1,0,1.8,.9,.7,.35,PK)
def gate(g,down=True,l=20):
    g.box(0,0,0,4,4,.4,DG,True); g.box(0,0,.4,2,2,4.4,LG); g.box(0,0,4.8,2,2,.4,YL,True); a=0 if down else 70
    m=g.mw@Matrix.Translation((0,-1.4,4))@Matrix.Rotation(math.radians(-a),4,'Y'); k=Group(m)
    for i in range(l//2): k.box(1+i*2,0,-.4,2,.8,.8,RED2 if i%2==0 else WH)
    k.box(-1.5,0,-.6,3,1,1.2,DG); g.box(0,.2,5.2,.8,.8,5,LG); 
    for s in (-1,1): g.box(s*1.3,.2,7.4,2,.8,2,BK); g.cyl(s*1.3,-.3,8.4,.72,.25,'y','#ff1a0a' if s>0 else '#4a0f0c','glow8' if s>0 else 'glass',seg=32)
    for r,c in ((40,WH),(-40,WH)): o=g.box(0,0,0,6,.35,.9,c); o.matrix_world=g.mw@Matrix.Translation((0,.1,11.2))@Matrix.Rotation(math.radians(r),4,'Y'); [ (lambda q:setattr(q,'matrix_world',g.mw@Matrix.Translation((0,-.09,11.2))@Matrix.Rotation(math.radians(r),4,'Y')@Matrix.Translation((s*2.5,0,0))))(g.box(0,0,0,1,.2,.9,RED2)) for s in (-1,1)]
def wagon(g,kind='box',cols=(TE,OR)):
    bogie(g,-7); bogie(g,7); coupler(g,11.6,1); coupler(g,-11.6,-1); g.row(-11.5,11.5,0,3,6,.8,DG); g.row(-11.5,11.5,0,3.8,6,.4,YL if kind=='car' else DG,True)
    if kind=='box':
        for x,c in zip((-5.4,5.4),cols):
            for z in (4.2,5.4,6.6): g.row(x-5,x+5,0,z,5.6,1.2,c,lens=(4,3,2))
            for i in range(9):
                for s in (-1,1): g.box(x-4.4+i*1.1,s*2.86,4.35,.5,.24,3.3,c)
            g.row(x-5,x+5,0,7.8,6,.4,c,True)
    if kind=='logs':
        for x in (-9,-3,3,9): [g.box(x,s*2.7,4.2,.8,.5,4.6,LG) for s in (-1,1)]
        for y,z in ((-1.7,5.1),(0,5.1),(1.7,5.1),(-.85,6.6),(.85,6.6),(0,8.1)): g.cyl(0,y,z,.84,20,'x','#8a4b22',seg=36,bevel=.05); [g.cyl(s*10.02,y,z,.66,.1,'x','#e3b77c',seg=36,bevel=.02) for s in (-1,1)]
    if kind=='car': car(Group(g.mw@Matrix.Translation((5.2,0,3.6))),BL); car(Group(g.mw@Matrix.Translation((-5.2,0,3.6))),LI,BK)
def offset(P,o,a=2,b=None):
    b=b or P.len-2; return Path([tuple(P.frame(t,1)@Vector((0,o,0))) for t in np.linspace(a,b,26)])
