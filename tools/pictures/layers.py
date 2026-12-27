import pathlib; HERE=str(pathlib.Path(__file__).parent)+'/'; ROOT=str(pathlib.Path(__file__).resolve().parents[2])+'/'
import numpy as np, cv2
from PIL import Image
O=ROOT+'site/img/'
rgba=lambda n: Image.open(n).convert('RGBA')
rgba('k-side1.png').save(O+'play-train.webp',quality=88,method=6)
# one half of the track repeats: the stones cross-fade at the seam
a=np.asarray(rgba('k-sidetrack.png')).astype(np.float32)/255; a=a[240:300]; print('rows',np.where(a[...,3].max(1)>.5)[0][[0,-1]])
a[...,:3]*=a[...,3:]; n=1000; f=120; t=a[400:400+n] if False else a[:,400:400+n].copy(); w=np.linspace(0,1,f)[None,:,None]
t[:,:f]=t[:,:f]*w+a[:,400+n:400+n+f]*(1-w); t[...,:3]/=np.maximum(t[...,3:],1e-3)
Image.fromarray((np.clip(t,0,1)*255).astype(np.uint8)).save(O+'play-track.webp',quality=88,method=6)
b=rgba('k-sidescene.png').crop((0,0,2000,342)); m=np.asarray(b).astype(np.float32)/255; m[...,:3]*=m[...,3:]; m=cv2.copyMakeBorder(m,8,0,40,40,cv2.BORDER_WRAP if False else cv2.BORDER_CONSTANT); m=cv2.GaussianBlur(m,(0,0),2.2)[8:,40:-40]
al=m[...,3:]; c=m[...,:3]/np.maximum(al,1e-3); c=c*.78+np.array([.80,.88,.93])*.22; Image.fromarray((np.clip(np.concatenate([c,al],2),0,1)*255).astype(np.uint8)).resize((1400,239)).save(O+'play-trees.webp',quality=80,method=6)
