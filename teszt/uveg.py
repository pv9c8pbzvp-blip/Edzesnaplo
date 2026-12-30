"""A főoldali gombok üvege: sötét, vékony tábla, egyetlen csiszolt éllel; ott csillan, ahol a lámpa (230 px széles cső) fölötte van.
Futtatás: python3 teszt/uveg.py  ->  uveg1.webp, uveg2.webp, uveg3.webp (Push, Pull, Legs; 3x felbontás, veszteségmentes). A képek az index.html --g1, --g2, --g3 változóiban vannak."""
import numpy as np
from PIL import Image
S=3;SS=3
def sdf(x,y,w,h,r):
    qx=np.abs(x)-w/2+r;qy=np.abs(y)-h/2+r;return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def panel(w,h,r,cy,ero=1.0,PAD=16):
    """w, h, r: a tábla mérete és sarka; cy: a közepének helye a lapon (css px) – a lámpától távolabb gyengébben csillan. A kép körben PAD px-szel nagyobb (árnyék)."""
    k=S*SS;W=int((w+2*PAD)*k);HH=int((h+2*PAD)*k);y,x=np.mgrid[0:HH,0:W].astype(np.float32);x=(x+.5)/k-PAD-w/2;y=(y+.5)/k-PAD-h/2
    d=sdf(x,y,w,h,r);a=np.clip(.5-d*k/1.5,0,1)[...,None]
    e=.02;ny=(sdf(x,y+e,w,h,r)-sdf(x,y-e,w,h,r))/(2*e);nx=(sdf(x+e,y,w,h,r)-sdf(x-e,y,w,h,r))/(2*e)
    lam=np.clip((330/cy)**.75,.6,1.05);cs=np.exp(-(np.abs(x)/118)**2.6)            # a cső 230 px széles: ott csillan, ahol fölötte van
    ws=np.exp(-(np.abs(x)/(w*.52))**4)
    up=np.clip(-ny,0,1);dn=np.clip(ny,0,1)
    # egyetlen, hajszálvékony csiszolt él
    el=np.exp(-((d+.42)/.36)**2);el2=np.exp(-((d+1.5)/1.3)**2)
    E=el*(.030+.022*np.abs(nx)+up*(.040*ws+.62*cs*lam)+dn*(.022*ws+.15*cs*lam))+el2*(up*.050*cs*lam+dn*.022*cs*lam)
    # sötét, füstös test; a megvilágított fal tükre felülről lefelé, simán elhal
    v=(y+h/2)/h
    B=.0016+.0135*np.exp(-v/.30)*(.40+.60*np.exp(-(x/(w*.40))**2))*lam+.0040*np.exp(-(1-v)/.16)*np.exp(-(x/(w*.30))**2)
    B=B+.0030*np.exp(d/4.0)*(d<0)
    c=(B[...,None]*np.array([.95,1.,1.10])+(E*ero)[...,None]*np.array([.90,.98,1.12]))
    dd=np.maximum(d,0);out=(.0055*np.exp(-dd/3.5)*(y>0)*np.exp(-(x/95)**2)*lam)[...,None]*np.array([.80,.95,1.15])
    c=out*(1-a)+c*a;al=np.maximum(a[...,0],.55*np.exp(-np.maximum(sdf(x,y-2.5,w,h,r),0)/5))
    f=lambda q:q.reshape(HH//SS,SS,W//SS,SS,-1).mean((1,3));c=f(c);al=f(al)[...,0]
    q=1-np.exp(-1.35*c);return np.where(q<=.0031308,12.92*q,1.055*np.maximum(q,1e-9)**(1/2.4)-.055)*255,al,PAD

def kep(v,al,seed):
    rng=np.random.default_rng(seed);n=rng.random(al.shape)[...,None];A=np.round(np.clip(al,0,1)*255);k=np.maximum(A,1)[...,None]/255
    c=np.floor(np.clip(v/k,0,254.9)+n);c[A<1]=0
    return Image.fromarray(np.dstack([np.clip(c,0,255),A]).astype(np.uint8),'RGBA')
if __name__=='__main__':
    import os
    for i,y0 in enumerate((298.1,371.1,444.1)):
        v,al,P=panel(343,61,18,y0+30.5);f='uveg%d.webp'%(i+1);kep(v,al,i).save(f,lossless=True,quality=100,method=6);print(f,os.path.getsize(f)//1024,'KB')
