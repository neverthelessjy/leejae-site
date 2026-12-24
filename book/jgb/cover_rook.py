# 표지 '룩' 장면. python cover_rook.py [가로 화소] (미리보기 600, 인쇄 2480). 직접 광선을 쏴서 계산한다.
import sys,os,time
import numpy as np
from multiprocessing import Pool
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));T=.004
def table():
    P=np.array([(0,0),(.45,0),(.48,.03),(.48,.10),(.455,.14),(.43,.15),(.435,.20),(.40,.25),(.33,.31),(.28,.40),(.25,.55),(.235,.75),(.235,.95),(.25,1.08),(.28,1.13),(.325,1.16),(.335,1.19),(.325,1.22),(.29,1.24),(.30,1.28),(.345,1.35),(.375,1.42),(.375,1.70),(.25,1.70),(.25,1.52),(0,1.52)])
    r,y=np.meshgrid(np.arange(0,1,T),np.arange(-.3,2.1,T));d=np.full(r.shape,9.);ins=np.zeros(r.shape,bool);Q=np.roll(P,-1,0)
    for (ax,ay),(bx,by) in zip(P,Q):
        if ax==0 and bx==0: ex=None
        else:
            t=np.clip(((r-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);d=np.minimum(d,np.hypot(r-ax-t*(bx-ax),y-ay-t*(by-ay)))
        if ay!=by: ins^=((ay>y)!=(by>y))&(r<(bx-ax)*(y-ay)/(by-ay)+ax)
    d=np.where(ins,-d,d)
    for _ in range(3): d=(np.roll(d,2,0)+np.roll(d,-2,0)+np.roll(d,2,1)+np.roll(d,-2,1)+d*2)/6 if _<2 else d
    d[:,:3]=d[:,3:4];return d.astype(np.float32)
def run(a):
    W,HH,r0,r1,tab=a;f4=np.float32
    def rook(p):
        x,y,z=p;r=np.sqrt(x*x+z*z);u=np.clip(r/T,0,tab.shape[1]-2);v=np.clip((y+.3)/T,0,tab.shape[0]-2);i=u.astype(int);j=v.astype(int);fu=u-i;fv=v-j
        d=(tab[j,i]*(1-fu)+tab[j,i+1]*fu)*(1-fv)+(tab[j+1,i]*(1-fu)+tab[j+1,i+1]*fu)*fv
        d=d+np.maximum(r-.98,0)+np.maximum(y-2.05,0)
        an=np.arctan2(z,x)+.30;s=np.pi/3;an=(an+s/2)%s-s/2
        slot=np.maximum(np.maximum(np.abs(r*np.sin(an))-.062,1.53-y),.12-r);k=.018;m=-slot;h=np.clip(.5-.5*(d-m)/k,0,1)
        return d*(1-h)+m*h+k*h*(1-h)
    n=lambda v:v/np.sqrt((v*v).sum(0))
    cam=np.array([1.95,4.0,7.3]);tg=np.array([.10,1.22,.55]);fw=n(tg-cam);ri=n(np.cross(fw,[0,1,0]));up=np.cross(ri,fw)
    px,py=np.meshgrid((np.arange(W)+.5-W/2)/HH,-(np.arange(r0,r1)+.5-HH/2)/HH);px=px.ravel();py=py.ravel()
    D=n(fw[:,None]*1.42+ri[:,None]*px+up[:,None]*py).astype(f4);O=np.repeat(cam[:,None],D.shape[1],1).astype(f4)
    def march(O,D,t0,tm,st=110):
        N=O.shape[1];t=np.full(N,t0,f4);hit=np.zeros(N,bool);b=(O*D).sum(0)-.85*D[1];c=((O-np.array([[0],[.85],[0]]))**2).sum(0)-1.02**2;act=np.nonzero(b*b-c>0)[0]
        t[act]=np.maximum(t0,-b[act]-np.sqrt(b[act]**2-c[act]))
        for _ in range(st):
            if not len(act): break
            d=rook(O[:,act]+D[:,act]*t[act]);h=d<.0008;hit[act[h]]=True;t[act]+=np.where(h,0,d*.85);act=act[~h&(t[act]<tm)]
        return t,hit
    L=n(np.array([-.62,.95,.42])).astype(f4)
    def shadow(P,seeds=10):
        rng=np.random.default_rng(3);s=np.zeros(P.shape[1],f4)
        for _ in range(seeds):
            l=n(L+rng.normal(size=3)*.085).astype(f4);s+=~march(P,np.repeat(l[:,None],P.shape[1],1),.01,4,45)[1]
        return s/seeds
    def env(d):   # 스튜디오 조명: 왼쪽 위 큰 조명판과 오른쪽 가는 조명판
        e=.10+.16*np.clip(d[1],0,1);g=lambda a,c,w:1/(1+np.exp(np.clip((np.abs(a-c)-w)/.02,-50,50)))
        az=np.arctan2(d[0],d[2]);return e+1.9*g(az,-1.0,.33)*g(d[1],.38,.30)+.7*g(az,1.45,.10)*g(d[1],.35,.38)
    BG=np.array([.012,.088,.070])
    def back(yy): return BG[:,None]*(1.0+.55*np.clip(1-np.abs(yy-.02)*2.1,0,1))
    def floor(P):
        x,z=P[0],P[2];e=.012;ix=np.floor(x+.5);iz=np.floor(z+.5);chk=(ix+iz)%2;path=(ix==0)&(iz>=1)
        c=np.where(chk>0,np.array([[.018],[.120],[.094]]),np.array([[.040],[.205],[.160]]));c=np.where(path,np.where(chk>0,np.array([[.93],[.60],[.05]]),np.array([[1.],[.70],[.10]])),c)
        gx=np.abs(x+.5-np.round(x+.5));gz=np.abs(z+.5-np.round(z+.5));return c*(1-.45*np.exp(-(np.minimum(gx,gz)/e)**2))
    def ao_floor(P): r=np.hypot(P[0],P[2]);return 1-.72*np.exp(-np.maximum(r-.44,0)*4.2)
    def shade_rook(P,V):
        e=.0025;N=n(np.stack([rook(P+np.eye(3,dtype=f4)[:,[i]]*e)-rook(P-np.eye(3,dtype=f4)[:,[i]]*e) for i in range(3)])).astype(f4)
        dl=np.clip((N*L[:,None]).sum(0),0,1);sh=shadow(P+N*.012,8);ao=np.ones(P.shape[1],f4)
        for q,w in ((.04,2.2),(.10,1.5),(.22,.7)): ao-=w*np.clip(q-rook(P+N*q),0,None)
        ao=np.clip(ao,.15,1);R=V-2*(V*N).sum(0)*N;F=.045+.6*(1-np.clip(-(V*N).sum(0),0,1))**5
        occ=.35+.65*(~march(P+N*.012,R.astype(f4),.01,3,40)[1]);alb=np.array([[.93],[.87],[.76]])
        gl=np.clip(-N[1]*.5+.5,0,1)*np.exp(-np.clip(P[1],0,9)*2.2)*np.clip(N[2]+.3,0,1)*np.array([[.55],[.34],[.04]])
        return alb*(dl*sh*.98*np.array([[1.],[.96],[.88]])+(.17+.15*N[1])*ao*np.array([[.80],[1.],[.96]])+gl*ao)+env(R)*F*occ
    t,hit=march(O,D,3.,14.);col=back(py)
    fl=~hit&(D[1]<-1e-4);tf=np.where(fl,-O[1]/np.where(fl,D[1],-1),0);i=np.nonzero(fl&(tf<60))[0]
    if len(i):
        P=(O[:,i]+D[:,i]*tf[i]).astype(f4);base=floor(P);sh=np.ones(len(i),f4);near=np.nonzero(np.hypot(P[0]-.6,P[2]+.4)<2.4)[0]
        if len(near): sh[near]=shadow(P[:,near]+np.array([[0],[.003],[0]],f4),14)
        c=base*(sh*.80+.24*ao_floor(P));R=D[:,i]*np.array([[1],[-1],[1]],f4);tr,hr=march(P+np.array([[0],[.004],[0]],f4),R,.005,6.,60)
        F=.05+.5*(1-R[1])**5;refl=np.repeat((BG*1.2)[:,None],len(i),1);j=np.nonzero(hr)[0]
        if len(j): refl[:,j]=shade_rook(P[:,j]+R[:,j]*tr[j],R[:,j])
        c=c*(1-F)+refl*F;fg=1-np.exp(-np.maximum(tf[i]-8.2,0)**1.5*.10);col[:,i]=c*(1-fg)+back(py[i])*fg
    j=np.nonzero(hit)[0]
    if len(j): col[:,j]=shade_rook((O[:,j]+D[:,j]*t[j]).astype(f4),D[:,j])
    col=col*1.18;col=col*(1+col/4)/(1+col*.62)*1.12
    g=np.random.default_rng(r0).normal(size=col.shape[1])*.004
    return (np.clip(np.clip(col,0,1)**(1/1.9)+g,0,1)*255).T.reshape(r1-r0,W,3).astype('uint8')
if __name__=='__main__':
    t=time.time();W=int(sys.argv[1]) if len(sys.argv)>1 else 1240;HH=int(W*297/210);tab=table();b=np.linspace(0,HH,41).astype(int)
    with Pool(8) as p: r=p.map(run,[(W,HH,b[i],b[i+1],tab) for i in range(40)],chunksize=1)
    Image.fromarray(np.concatenate(r)).save(H+'/cover-rook.png');print('rook',W,round(time.time()-t,1),'s')
