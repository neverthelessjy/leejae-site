# 표지 시안 3의 블록 그림. python cover_city.py [가로 화소] (기본 1654, 미리보기는 600). 코어별로 나눠 계산한다.
import sys,os,time
import numpy as np
from multiprocessing import Pool
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
C=16;gx,gy=66,100
def field():
    from cover import glyphs
    rng=np.random.default_rng(5)
    m=np.asarray(glyphs(gx*8,gy*8,'정공법',23.5*8,(.29,.525,.76),sx=1.62).resize((gx,gy),Image.BOX),float)/255
    ins=m>.5
    hh=np.where(ins,3.6+rng.random((gy,gx))*.55,.2+rng.random((gy,gx))**3*1.1)
    e=np.arange(C);ed=np.tile(e<1,gx)[None,:]|np.tile(e<1,gy)[:,None]
    hm=np.repeat(np.repeat(hh,C,0),C,1);hm=np.where(ed,hm-.18,hm).astype(np.float32)
    return hm,ins,(rng.random((gy,gx))*.12-.06).astype(np.float32)
def band(a):
    W,HH,r0,r1,hm,ins,jit=a;k=.62;sc=gx*.80/W
    X,Y=np.meshgrid(((np.arange(W)-W/2)*sc+gx/2).astype(np.float32),((np.arange(r0,r1)-HH/2)*sc+gy/2+1).astype(np.float32))
    def s(x,y): return hm[np.clip((y*C).astype(np.int32),0,gy*C-1),np.clip((x*C).astype(np.int32),0,gx*C-1)]
    top=4.3;n=170;z=np.full(X.shape,-1,np.float32);side=np.zeros(X.shape,bool)
    for q in range(n+1):
        zz=top*(1-q/n);h=s(X,Y+zz*k);hit=(h>=zz)&(z<0);side|=hit&((h-zz)>top/n*1.6);z[hit]=zz
    z=np.maximum(z,0);y=Y+z*k+np.where(side,.02,0).astype(np.float32)
    rng=np.random.default_rng(1);L=12;lit=np.zeros(X.shape,np.float32)
    for _ in range(L):
        dx=-.9+rng.normal()*.08;dy=.34+rng.normal()*.08;sh=np.zeros(X.shape,bool)
        for t in np.linspace(.1,5,40): sh|=s(X+dx*t,y+dy*t)>z+t*.85+.05
        lit+=~sh
    lit/=L;R=10;ao=np.zeros(X.shape,np.float32)
    for i in range(R):
        th=2*np.pi*i/R;sh=np.zeros(X.shape,bool)
        for t in (.25,.6,1.1,1.8,2.8): sh|=s(X+np.cos(th)*t,y+np.sin(th)*t)>z+t*.9+.05
        ao+=~sh
    ao/=R;iy=np.clip(y.astype(int),0,gy-1);ix=np.clip(X.astype(int),0,gx-1)
    base=np.where(ins[iy,ix][...,None],np.array([1.,.78,.10]),np.array([.95,.27,.16]))
    rgb=base*(1+jit[iy,ix][...,None])*((np.where(side,.42,1.)*lit*.72)[...,None]*np.array([1.,.98,.92])+((.16+.34*ao)*np.where(side,.85,1.))[...,None]*np.array([.88,.78,1.]))
    return (np.clip(rgb,0,1)**.85*255).astype('uint8')
if __name__=='__main__':
    t=time.time();W=int(sys.argv[1]) if len(sys.argv)>1 else 1654;HH=int(W*297/210);f=field()
    p=max(2,min(8,os.cpu_count()-2));b=np.linspace(0,HH,p*3+1).astype(int)
    with Pool(p) as pool: r=pool.map(band,[(W,HH,b[i],b[i+1],*f) for i in range(len(b)-1)],chunksize=1)
    Image.fromarray(np.concatenate(r)).save(H+'/cover-city.png');print(W,'px',round(time.time()-t,1),'s')
