# 표지 그림(뒤표지+앞표지 펼침, 420x297mm). python rope.py [1mm당 화소] (미리보기 4, 인쇄 11.811). 밧줄 높이 지도를 만들어 빛과 그림자를 계산한다.
import sys,os
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import knot as K
# python rope.py loop N 이면 장 표지용 흰 바탕 띠(210x74mm, 고리 N개)를 rope-N.jpg로 만든다.
H=os.path.dirname(os.path.abspath(__file__));LOOP=int(sys.argv[2]) if sys.argv[1:2]==['loop'] else None;f4=np.float32
S=8 if LOOP is not None else float(sys.argv[1]) if len(sys.argv)>1 else 4;SS=1.5 if S>=8 else 2;G=S*SS
MW,MH=(420,297) if LOOP is None else (210,74);W,HH=int(MW*G),int(MH*G);R=7.5 if LOOP is None else 3.5;SEED=352
def line():
    if LOOP is not None:      # 고리 N개: 장이 넘어갈수록 하나씩 풀린다
        p,b,y=23,11.2,58;t=np.linspace(0,2*np.pi*LOOP,max(2,LOOP*400));x=105-p*LOOP/2+p*t/2/np.pi+b*np.sin(t);Q=np.stack([x,y-b*1.55*(1-np.cos(t))],1) if LOOP else np.array([[100.,y]])
        a=np.arange(-20,Q[0,0]-.2,.5);c=np.arange(Q[-1,0]+.4,231,.5);Q=K.resample(np.r_[np.stack([a,a*0+y],1),Q,np.stack([c,c*0+y],1)],.4);return Q,K.heights(Q,R*.95,14) if LOOP else np.zeros(len(Q))
    Q=K.cand(SEED,K.C,K.R,K.Y,K.X0,.5);Q=np.r_[np.stack([np.arange(-20,Q[0,0],.5),np.full(len(np.arange(-20,Q[0,0],.5)),K.Y)],1),Q];c=np.array([322,K.Y]);Q=c+(Q-c)*1.24+[6,6];Q=np.r_[[[-20.,Q[0,1]]],Q];Q=K.resample(Q,.5)
    return Q,K.heights(Q,R*1.05,17)
def blur(a,r):
    r=max(1,int(r))
    for ax in (0,1):
        for _ in range(2):
            p=np.pad(a,[(r+1,r) if k==ax else (0,0) for k in (0,1)],'edge');c=np.cumsum(p,ax,dtype=np.float64);n=a.shape[ax]
            a=((np.take(c,range(2*r+1,2*r+1+n),ax)-np.take(c,range(0,n),ax))/(2*r+1)).astype(f4)
    return a
def build():
    Q,zc=line();Z=np.zeros((HH,W),f4);U=np.zeros((HH,W),f4);V=np.zeros((HH,W),f4);s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
    T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None];r=R*1.03
    for i in range(len(Q)):
        x,y=Q[i];x0,x1=int(max(0,(x-r-1)*G)),int(min(W,(x+r+1)*G));y0,y1=int(max(0,(y-r-1)*G)),int(min(HH,(y+r+1)*G))
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid((np.arange(x0,x1)+.5)/G-x,(np.arange(y0,y1)+.5)/G-y);u=X*T[i,0]+Y*T[i,1];v=-X*T[i,1]+Y*T[i,0]
        m=(np.abs(u)<.55)&(np.abs(v)<r);ph=np.arcsin(np.clip(v/r,-1,1));w=s[i]+u
        q=(1.5*(ph-w*2*np.pi/38))%np.pi;st=np.abs(np.sin(q))**.55                      # 세 가닥 꼬임
        yarn=np.sin((ph*7+w*2.35)+q*2.0);rad=r*(.80+.20*st)+.10*yarn*st
        h=rad**2-v**2;m&=h>0;z=np.where(m,np.sqrt(np.maximum(h,0))+zc[i]+R,0);end=s[-1]-w
        z=np.where((end<2.2)&m,z-(2.2-end)**2*.5,z)
        A=Z[y0:y1,x0:x1];b=m&(z>A);A[b]=z[b];U[y0:y1,x0:x1][b]=w[b];V[y0:y1,x0:x1][b]=st[b]
    return Z,U,V,s[-1]
def main():
    Z,U,V,L=build();rope=Z>.01
    gy,gx=np.gradient(Z,1/G);inv=1/np.sqrt(gx*gx+gy*gy+1);nx,ny,nz=-gx*inv,-gy*inv,inv;del gx,gy,inv
    l=np.array([-.50,-.62,.60]);l/=np.hypot(*l[:2])**2+0 and np.sqrt((l*l).sum())
    d=max(1,int(round(G/3)));z=Z[::d,::d];g=G/d;sh=np.zeros_like(z);tan=l[2]/np.hypot(l[0],l[1]);ux,uy=l[:2]/np.hypot(*l[:2])   # 그림자는 작은 지도에서 계산
    P=np.pad(z,int(42*g)+2);p=int(42*g)+2
    for t in np.arange(.6,42,1/g*1.0):
        dx,dy=int(round(ux*t*g)),int(round(uy*t*g));sh=np.maximum(sh,np.clip((P[p+dy:p+dy+z.shape[0],p+dx:p+dx+z.shape[1]]-z-t*tan)/(.5+t*.10),0,1))
    sh=blur(sh,.7*g);ao=np.clip((blur(z,3.2*g)-z)/9,0,1)*.62+np.clip((blur(z,9*g)-z)/16,0,1)*.45
    up=lambda a:np.asarray(Image.fromarray(a).resize((W,HH),Image.BICUBIC));sh=up(sh);ao=np.clip(up(ao),0,.85)
    dif=np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1);hz=l[2]+1;hl=np.sqrt(l[0]**2+l[1]**2+hz**2);spec=np.clip((nx*l[0]+ny*l[1]+nz*hz)/hl,0,1)**18
    yy,xx=np.mgrid[0:HH,0:W].astype(f4);glow=np.exp(-(((xx/G-300)/190)**2+((yy/G-120)/170)**2))
    bg=np.array([.012,.045,.275],f4)*(.62+.80*glow[...,None])
    rng=np.random.default_rng(1);grain=np.asarray(Image.fromarray(rng.normal(size=(int(MH*6),int(MW*6))).astype(f4)).resize((W,HH),Image.BICUBIC));bg=bg*(1+.035*grain[...,None]) if LOOP is None else np.ones((HH,W,3),f4)
    base=np.array([.95,.165,.035],f4);tape=(L-U<11)&rope if LOOP is None else rope&False;alb=np.where(tape[...,None],np.array([.93,.88,.78],f4),base*(.42+.58*V[...,None]))
    lit=dif*(1-.88*sh);amb=(.27+.24*nz-.12*ny)*(1-ao)
    rp=alb*(lit[...,None]*1.12*np.array([1.05,1,.93],f4)+amb[...,None]*np.array([.86,.92,1.12],f4))+(spec*(1-sh)*.09)[...,None]
    k=1 if LOOP is None else .55;fl=bg*((1-.72*k*sh)*(1-.75*k*ao))[...,None]
    c=np.where(rope[...,None],rp,fl);c=np.clip(c,0,None);c=np.where(rope[...,None]|(LOOP is None),c*(1+c*.12)/(1+c*.30),c);c=np.clip(c,0,1)**(1/2.2)
    im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((round(MW*S),round(MH*S)),Image.LANCZOS)
    im.save(os.path.join(H,f'rope-{LOOP}.jpg' if LOOP is not None else 'rope.png' if S<8 else 'rope-print.jpg'),**({} if S<8 else dict(quality=94,subsampling=0,dpi=(300,300))))
if __name__=='__main__': main()
