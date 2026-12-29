"""Finishes the pictures from bigbricks.py and saves them to site/img."""
import pathlib
import cv2,numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).parent; O=HERE.parents[1]/'site/img'
def load(n): return np.asarray(Image.open(HERE/f'n-{n}.png').convert('RGBA')).astype(np.float32)/255
def color(a,sat=1.22): # as clean as the colors in finish.py
    c=a[...,:3]; l=(c@np.float32([.299,.587,.114]))[...,None]; a[...,:3]=np.clip(l+(c-l)*sat,0,1); return a
def save(a,n,w=None,q=88):
    i=Image.fromarray((np.clip(a,0,1)*255).round().astype(np.uint8)); i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) if w else i; i.save(O/f'{n}.webp',quality=q,method=6); print(n,i.size)
def shadow(a): # it must fade out before the edge of the picture
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; e=np.clip(np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/(w*.12),0,1); e=e*e*(3-2*e); al=a[...,3]; core=np.clip((al-.85)/.12,0,1); a[...,3]=core*al+(1-core)*np.clip(al-.04,0,1)*e*.9; return a
if __name__=='__main__':
    save(color(load('big-train')),'duplo-train')
    t=color(load('big-track'),1.1)[:,240:720]; rows=np.where(t[...,3].min(1)>.5)[0]; print('rows',rows[[0,-1]]); save(t[rows[0]-14:rows[-1]+1],'duplo-track')
    save(shadow(color(load('big-loco'))[130:,190:1120]),'duplo-loco'); save(shadow(color(load('remote'),1.1)),'remote'); save(shadow(color(load('p-remote'),1.1)),'p-remote',q=86)
