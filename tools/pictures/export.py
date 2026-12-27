import pathlib; HERE=str(pathlib.Path(__file__).parent)+'/'; ROOT=str(pathlib.Path(__file__).resolve().parents[2])+'/'
import os,json,cv2,numpy as np
from PIL import Image
from finish import finish
O=ROOT+'site/img/'; R=HERE
f=lambda n: R+n+'.png' if os.path.exists(R+n+'.png') and (not n.startswith(('k-f','k-hero','k-pass')) or os.path.exists(R+n+'-matte.png') or n=='k-front') else R+n+'-prev.png'
for n,o in (('k-hero','hero'),('k-passenger','station')):
    a=f(n); finish(a,a.replace('.png','-matte.png'),R+f'{o}-final.png'); Image.open(R+f'{o}-final.png').save(O+o+'.webp',quality=86,method=6)
for n,o in (('k-side2','train-express'),('n-p-hub','p-hub'),('n-p-motor','p-motor'),('n-p-medium','p-medium'),('n-p-light','p-light'),('k-front','front')):
    m=Image.open(f(n)).convert('RGBA')
    if n=='k-front':
        # light of the headlights on a transparent picture
        a=np.asarray(m).astype(np.float32)/255; h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        for x,y in json.load(open(R+'k-front.json')):
            d=np.hypot(xx-x*w,yy-(1-y)*h); L=np.clip(np.exp(-(d/(w*.016))**2)*.9+.30/(1+(d/(w*.022))**2.4),0,1)[...,None]; al=a[...,3:]; na=al+L*(1-al); a=np.concatenate([(a[...,:3]*al*(1-L)+L)/np.maximum(na,1e-3),na],2)
        m=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    if o.startswith('p-'):
        # the shadow must fade out before the edge of the picture
        a=np.asarray(m).astype(np.float32); h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; d=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/(w*.17); e=np.clip(d,0,1); e=e*e*(3-2*e)
        al=a[...,3]/255; core=np.clip((al-.80)/.15,0,1); sh=np.clip(al-.05,0,1)/.95*e*.8; a[...,3]=255*(core*al+(1-core)*sh); m=Image.fromarray(a.astype(np.uint8))
    m.save(O+o+'.webp',quality=86,method=6)
J=json.load(open(R+'phone2.json')); base=cv2.imread(f('a-phone'),cv2.IMREAD_UNCHANGED).astype(np.float32); h,w=base.shape[:2]; q=np.float32(J['q'])*[w,h]
for l in ('cs','en'):
    s=cv2.imread(R+f'app/phone-{l}.png'); sh,sw=s.shape[:2]; mk=np.zeros((sh,sw),np.uint8); r=74; cv2.rectangle(mk,(r,0),(sw-r,sh),255,-1); cv2.rectangle(mk,(0,r),(sw,sh-r),255,-1); [cv2.circle(mk,c,r,255,-1,cv2.LINE_AA) for c in ((r,r),(sw-r-1,r),(r,sh-r-1),(sw-r-1,sh-r-1))]
    up=2; M=cv2.getPerspectiveTransform(np.float32([[0,0],[sw,0],[sw,sh],[0,sh]]),np.float32(q*up)); A=cv2.resize(cv2.warpPerspective(s,M,(w*up,h*up)),(w,h),interpolation=cv2.INTER_AREA); m=cv2.resize(cv2.warpPerspective(mk,M,(w*up,h*up)),(w,h),interpolation=cv2.INTER_AREA)[...,None]/255
    o=base.copy(); o[...,:3]=base[...,:3]*(1-m)+(A+base[...,:3]*.07)*m; o[...,3:]=np.maximum(o[...,3:],m*255); cv2.imwrite(R+f'phone-{l}-cut.png',np.clip(o,0,255).astype(np.uint8)); im=Image.open(R+f'phone-{l}-cut.png'); bb=im.getbbox(); im.crop(bb).save(O+f'phone-{l}.webp',quality=90,method=6); print(bb)
