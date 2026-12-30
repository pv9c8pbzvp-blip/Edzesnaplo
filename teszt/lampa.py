# A háttérfény képe (index.html: --lf, --lf/--ln html.sat alatt). Futtatás: python3 lampa.py 1.0 4.6 → lampa*.webp; base64-ként kerül az index.html-be. Ha a rúd feljebb kerül (y<50), a lampa_f/lampa_n képet a TM/TN görbével kell kiegyenlíteni.
import numpy as np, sys
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
S=3; W,H=393,470          # css px, 3x felbontás
OFF=30                    # ennyivel a kép fölött is számolunk (a fényforrás a képernyőn kívül van)
LY=OFF+56.0               # vékony fényrúd közvetlenül az óra alatt: ott az iPhone már nem sötétít
CX=W/2; LL=232.0          # a lámpa hossza
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def render(expo=1.0,wall=1.0,lamp=True):
    w,h=W*S,H*S
    y,x=np.mgrid[0:h,0:w].astype(np.float32); x=(x+.5)/S; y=(y+.5)/S
    # --- a fal megvilágítása: a cső pontjainak összege (Lambert + távolság négyzete)
    E=np.zeros((h//S,w//S),np.float64); yy,xx=np.mgrid[0:H,0:W]+.5; yy=yy-LY
    for z,k,ny in ((9,1.0,.93),(26,1.35,.95),(70,1.2,.97)):      # közeli súroló fény + távolabbi, lágyabb rész (szórt fény)
        nz=np.sqrt(1-ny*ny); acc=np.zeros_like(E)
        for s in np.linspace(-LL/2+3,LL/2-3,121):
            dx=xx-(CX+s); r2=dx*dx+yy*yy+z*z; ce=np.maximum(0,yy*ny+z*nz)
            acc+=z*ce/(r2*r2)
        E+=k*acc*(LL/121)
    E=np.array(Image.fromarray(E.astype(np.float32)).resize((w,h),Image.BICUBIC))
    E=np.maximum(E,0)
    E*=1-smooth(300,H-6,y)                                         # a kép aljára tiszta fekete
    # fal: finom, matt vakolat (nagyon enyhe)
    rng=np.random.default_rng(7); n=rng.standard_normal((h,w)).astype(np.float32)
    tex=gf(n,1.1)*2.4+gf(n,5)*7+gf(n,22)*16; tex=1+np.clip(tex,-3,3)*.028
    L=E*wall*.42*tex
    img=np.stack([L*.985,L*.995,L*1.02],-1)
    if lamp:
        aa=lambda d:np.clip(.5-d*S,0,1)                              # élsimított alak előjeles távolságból
        def rr(cx,cy,hw,hh,r): qx=np.abs(x-cx)-hw+r; qy=np.abs(y-cy)-hh+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
        # opál búra (a világító felület)
        e=aa(rr(CX,LY-.9,LL/2-1.5,.95,.95)); ex=np.clip((LL/2-1.5-np.abs(x-CX))/16,0,1); em=(5.5+4.5*smooth(0,1,ex))*(1+.18*np.exp(-((y-(LY-.5))/.8)**2))
        img=img*(1-e[...,None])+(e*em)[...,None]*np.array([1.0,1.0,1.0])
        # a kamera/szem káprázása (bloom) több léptékben
        src=e*em; bl=sum(k*gf(src,s*S) for s,k in ((1.3,.10),(3.5,.055),(9,.034),(24,.020)))
        img+=bl[...,None]*np.array([.97,.99,1.05])
    img*=expo
    v=1-np.exp(-1.25*img); v=np.where(v<=.0031308,12.92*v,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
    v+=((rng.random((h,w))-rng.random((h,w)))/255)[...,None]*(v.max(-1)>0.002)[...,None]
    return Image.fromarray((np.clip(v,0,1)*255+.5).astype(np.uint8))
# az iPhone az óra mögötti sávot sötétíti: (y px, megmaradó fény), képernyőképről mérve
TM=[(0,.64),(8,.62),(16,.61),(24,.62),(32,.66),(40,.77),(48,.91),(56,1)];TN=[(0,.45),(6,.45),(12,.46),(18,.48),(24,.53),(30,.61),(36,.72),(42,.86),(48,.97),(52,1)]
if __name__=='__main__':
    import os
    a=np.asarray(render(float(sys.argv[1]),float(sys.argv[2])).crop((0,OFF*S,W*S,H*S))).astype(np.float32)
    yy=(np.arange(a.shape[0])+.5)/S
    for n,T in (("lampa",None),("lampa_f",None),("lampa_n",None)):
        v=a
        if T is not None:
            m=255*T[0][1]*.80; k=.45*m; v=np.where(a>k,k+(m-k)*(1-np.exp(-np.maximum(a-k,0)/(m-k))),a)   # a fal fénye a rúdénál halványabb marad, hogy a rúd látsszon
            f=smooth(205,250,a); v=v*(1-f)+255*f
            v=v/np.interp(yy,[p[0] for p in T],[p[1] for p in T])[:,None,None]
        im=Image.fromarray((np.clip(v,0,255)+.5).clip(0,255).astype(np.uint8)); im.save(n+'.png'); im.save(n+'.webp',quality=88,method=6); print('■',n,im.size,os.path.getsize(n+'.webp'))
    print('■ közép',[(y,int(a[int(y*S),589].mean())) for y in (0,5,10,20,30,50,80,120,200,300)],'szél',int(a[30,20].mean()))
