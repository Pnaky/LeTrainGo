"""Box-like finishing: soft hazy surroundings, sharp models, clean colours."""
import cv2,numpy as np
def finish(src,matte,dst,hz=.34,b0=1.0,b1=4.2,haze=.10,sat=1.2):
    a=cv2.imread(src).astype(np.float32)/255; h,w=a.shape[:2]; m=cv2.imread(matte,cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255; m=cv2.resize(m,(w,h))[...,None]
    # surroundings without the models, so that their edges do not bleed
    k=1-m; bg=a*k; sc=w/1700
    def bl(s): return cv2.GaussianBlur(bg,(0,0),s*sc)/np.maximum(cv2.GaussianBlur(k,(0,0),s*sc)[...,None] if k.ndim==2 else cv2.GaussianBlur(k[...,0],(0,0),s*sc)[...,None],1e-3)
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; f=np.clip((hz+.16-y)/.2,0,1); s1,s2=bl(b0*2),bl(b1); soft=s1*(1-f)+s2*f; soft=a*(1-np.clip(f*3,0,1))+soft*np.clip(f*3,0,1)
    air=np.float32([.97,.92,.86])[None,None]; hz_=haze*np.clip((hz+.10-y)/.22,0,1); soft=soft*(1-hz_)+air*hz_
    l=soft@np.float32([.114,.587,.299]); soft=l[...,None]+(soft-l[...,None])*.86
    mod=a; l=mod@np.float32([.114,.587,.299]); mod=l[...,None]+(mod-l[...,None])*sat; sh=cv2.GaussianBlur(mod,(0,0),1.1*sc); mod=mod+(mod-sh)*.55
    o=soft*(1-m)+mod*m; o=np.clip(o,0,1); o=o+(o-.5)*.10*(1-np.abs(2*o-1)); cv2.imwrite(dst,(np.clip(o,0,1)*255).astype(np.uint8))
