"""Moulded shapes of a big-brick train: distance fields with soft joints, turned into meshes.   python bigshapes.py [step]  -> shapes/*.npz
1 unit = 8 mm, a big stud is every 2 units. Front at +x, z = 0 is the bottom of the sleepers. Own design of a moulded steam engine, not a copy of a set."""
import sys,os,numpy as np; from skimage.measure import marching_cubes
from concurrent.futures import ProcessPoolExecutor
H=float(sys.argv[1]) if len(sys.argv)>1 else .07
mn,mx,ab=np.minimum,np.maximum,np.abs
def box(x,y,z,c,h,r=0.):  # rounded box, c centre, h half sizes
    q=[ab(v-a)-b+r for v,a,b in zip((x,y,z),c,h)]; return np.sqrt(sum(mx(v,0)**2 for v in q))+mn(mx(q[0],mx(q[1],q[2])),0)-r
def rect(u,v,u0,u1,v0,v1,r): a=ab(u-(u0+u1)/2)-(u1-u0)/2+r; b=ab(v-(v0+v1)/2)-(v1-v0)/2+r; return np.sqrt(mx(a,0)**2+mx(b,0)**2)+mn(mx(a,b),0)-r
def ext(d,w,a,b,r=0.): p=d+r; q=ab(w-(a+b)/2)-(b-a)/2+r; return np.sqrt(mx(p,0)**2+mx(q,0)**2)+mn(mx(p,q),0)-r
def cyl(u,v,w,cu,cv,rad,a,b,r=0.): return ext(np.sqrt((u-cu)**2+(v-cv)**2)-rad,w,a,b,r)
def U(a,b,k=0.):
    if not k: return mn(a,b)
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def cut(a,b,k=0.): return -U(-a,b,k)
def plan(x,y,x0,x1,hw,rb,rf):  # outline from above, small corners at the back, large in front
    return np.where(x>(x0+x1)/2,rect(x,y,x0-20,x1,-hw,hw,rf),rect(x,y,x0,x1+20,-hw,hw,rb))
def grid(b): return np.meshgrid(*[np.arange(a,c+H,H,dtype=np.float32) for a,c in b],indexing='ij',sparse=True)
def frame(x,z,y,r,hw): d=rect(x,z,*r); return ext(ab(d-.3)-.17,ab(y),hw-.3,hw+.1,.07)
def roof(x,y,z,x0,x1,top,hw,drop,th):
    t=top-drop*(ab(y)/hw)**2.7; d=mx((z-t)*.86,(t-th-z)*.86); return U(ext(mx(d,ab(y)-hw),x,x0,x1,.16),1e3+0*z)
DOOR=(-8.35,-5.55,5.9,10.35,.5); WIN=(-4.35,-1.9,7.4,10.35,.5)
def loco():
    x,y,z=grid(((-9.9,10),(-4.3,4.3),(3.2,12.6))); a=ab(y)
    d=ext(plan(x,y,-9.4,9.4,3.72,.9,2.7),z,3.35,5.35,.32)                                             # base all around
    d=U(d,ext(rect(x,y,-9.4,-1.2,-3.7,3.7,.85),z,3.5,11.05,.1),.12)                                      # cab
    d=U(d,box(x,a,z,(.2,1.9,5.0),(2.3,1.72,1.75),.38),.25)                                              # tanks
    bo=cyl(y,z,x,0,7.15,2.72,-2,8.05,.3); d=U(d,U(bo,box(x,y,z,(3,0,5),(4.9,2.3,2),.3),.5),.55)          # boiler
    d=U(d,ext(mx(rect(x,z,4.2,8.3,4.6,8,.4),(z-5.1-(x-4.2)*.42)*.92),a,1.6,3.3,.25),.4)                  # sloping fenders
    d=U(d,cyl(a,z,x,2.82,6.3,.82,6.9,8.9,.14),.3)                                                      # lamps
    d=U(d,np.sqrt((x-1.7)**2+y*y+((z-9.75)*.95)**2)-1.2,.35)                                             # dome
    fu=cyl(x,y,z,6.0,0,.86,9,10.95,.08); fu=U(fu,cyl(x,y,z,6.0,0,1.42,10.62,11.05,.14),.3); fu=U(fu,cyl(x,y,z,6.0,0,.62,11,11.85,.06),.1); d=U(d,fu,.35); d=cut(d,cyl(x,y,z,6.0,0,.4,11.25,13),.04)
    d=U(d,cyl(x,z,a,3.9,8.75,.48,1.6,2.95,.07),.18); d=cut(d,cyl(x,z,a,3.9,8.75,.29,2.5,4),.04)          # pipes
    for r in (DOOR,WIN): d=U(d,frame(x,z,y,r,3.7),.05)
    d=cut(d,box(x,y,z,(-5.2,0,9.5),(3.5,3.12,4.4),.5),.1)                                                # inside
    for r in (DOOR,WIN): d=cut(d,rect(x,z,*r)+0*y,.12)
    d=cut(d,ext(rect(y,z,-2.4,2.4,6.2,10.35,.5),x,-12,-8.4),.1)
    return cut(d,ext(rect(y,z,-2.3,2.3,9.75,10.55,.35),x,-2.6,-.4),.08)
def loco_roof(): x,y,z=grid(((-10.4,.1),(-4.8,4.8),(10,12.9))); return mx(roof(x,y,z,-10.1,-.45,12.35,4.45,1.55,.55),ab(y)-4.45)
def skirt():
    x,y,z=grid(((-9.6,9.7),(-4,4),(1.3,3.7))); d=ext(plan(x,y,-9.1,9.32,3.62,.8,2.65),z,1.75,3.5,.12); return cut(d,ext(plan(x,y,-8.4,8.6,3.0,.6,2.2),z,0,2.4),.05)
def band(): x,y,z=grid(((4,9.8),(-4,4),(2,3))); return mx(mx(ext(plan(x,y,-9.1,9.4,3.7,.8,2.7),z,2.2,2.72,.05),-plan(x,y,-9.1,9.2,3.5,.8,2.55)),6.6-x)
W1,W2=(-6.9,-1.15,6.75,10.35,.55),(1.15,6.9,6.75,10.35,.55)
def coach():
    x,y,z=grid(((-8.4,8.4),(-4.1,4.1),(3.4,11.8))); d=ext(rect(x,y,-8,8,-3.7,3.7,.95),z,3.7,11.05,.1); d=U(d,ext(rect(x,y,-8.12,8.12,-3.82,3.82,1.0),z,3.7,4.25,.1),.12)
    for r in (W1,W2): d=U(d,frame(x,z,y,r,3.7),.05)
    d=cut(d,box(x,y,z,(0,0,9.6),(7.4,3.12,4.6),.6),.1)
    for r in (W1,W2): d=cut(d,rect(x,z,*r)+0*y,.12)
    return cut(d,rect(y,z,-2.2,2.2,6.2,10.35,.5)+0*x,.12)
def coach_roof(): x,y,z=grid(((-.2,8.9),(-4.8,4.8),(10,12.9))); return mx(roof(x,y,z,.03,8.6,12.35,4.45,1.55,.55),ab(y)-4.45)
def under():
    x,y,z=grid(((-10.6,10.6),(-3.6,3.6),(1.2,4))); a=ab(x); d=box(x,y,z,(0,0,3.3),(7.9,3.3,.5),.12); d=U(d,box(x,y,z,(0,0,2.6),(2.4,2.5,.8),.15),.1); d=U(d,box(a,y,z,(7.9,0,2.9),(.6,2.6,.75),.15),.15)
    d=U(d,cyl(y,z,a,0,2.75,.62,7.8,9.0,.08),.15); d=U(d,cyl(y,z,a,0,2.75,.88,8.9,9.75,.2),.15); return U(d,ext(rect(ab(a-4.6),z,-.9,.9,2.0,3.4,.2),ab(y),2.2,2.75,.08),.1)
def wheel():
    x,y,z=grid(((-2,2),(-.7,.7),(-2,2))); r=np.sqrt(x*x+z*z); d=ext(r-1.72,y,-.42,.36,.09); d=U(d,ext(r-1.92,y,-.62,-.3,.08),.05); sp=np.full(r.shape,9.,np.float32)
    for k in range(3): t=np.pi*k/3; sp=mn(sp,ab(x*np.sin(t)-z*np.cos(t))-.13)
    return cut(d,mx(mx(ext(ab(r-.93)-.42,y,.2,2),-sp),0*r-9),.05)
def stud(): x,y,z=grid(((-.8,.8),(-.8,.8),(-.2,.7))); return cut(cyl(x,y,z,0,0,.61,-.1,.56,.07),cyl(x,y,z,0,0,.41,.12,2),.05)
def tub():
    x,y,z=grid(((-8,8),(-4.6,4.6),(3.8,9.6))); k=(z-4)*.28; d=ext(rect(x,y,-6.2,6.2,-2.7,2.7,.5)-k,z,4.1,9.0,.15)*.94; d=U(d,mx(ext(rect(x,y,-6.2,6.2,-2.7,2.7,.5)-(9-4)*.28-.22,z,8.6,9.15,.1),0*x-9),.1); return cut(d,ext(rect(x,y,-5.8,5.8,-2.3,2.3,.4)-k,z,4.7,20),.1)
def brick(): x,y,z=grid(((-2.1,2.1),(-2.1,2.1),(-.1,2.6))); return box(x,y,z,(0,0,1.2),(1.98,1.98,1.19),.12)
ALL=(loco,loco_roof,skirt,band,coach,coach_roof,under,wheel,stud,tub,brick)
B={f.__name__:None for f in ALL}
def run(n):
    f=globals()[n]; org=[]; g=globals()['grid']
    def spy(b): org.append([a for a,_ in b]); return g(b)
    globals()['grid']=spy; d=np.array(f(),np.float32,order="C"); v,t,_,_=marching_cubes(d,0,spacing=(H,)*3); np.savez(f'shapes/{n}.npz',v=(v+np.float32(org[0])).astype(np.float32),t=t[:,::-1].astype(np.int32)); return n,len(v),v.min(0)+org[0],v.max(0)+org[0]
if __name__=='__main__':
    os.makedirs('shapes',exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        for r in p.map(run,B): print(r[0],r[1],r[2].round(1),r[3].round(1))
