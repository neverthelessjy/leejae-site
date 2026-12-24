# 표지·장 표지에 쓰는 밧줄 곡선. python knot.py 로 후보를 찾아 knots.png에 그린다.
import sys,os,time
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ.setdefault(v,'1')
import numpy as np
H=os.path.dirname(os.path.abspath(__file__))
ST=3.0
def spline(P,step=1.2):
    P=np.asarray(P,float);n=len(P);t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T)**.6)]
    A=np.zeros((n,n));B=np.zeros((n,2));A[0,0]=A[-1,-1]=1;h=np.diff(t)          # 자연 3차 스플라인
    for i in range(1,n-1):
        A[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];B[i]=6*((P[i+1]-P[i])/h[i]-(P[i]-P[i-1])/h[i-1])
    M=np.linalg.solve(A,B);x=np.linspace(0,t[-1],n*30);k=np.clip(np.searchsorted(t,x,'right')-1,0,n-2);a=(t[k+1]-x)[:,None];b=(x-t[k])[:,None];hh=h[k][:,None]
    Q=M[k]*a**3/(6*hh)+M[k+1]*b**3/(6*hh)+(P[k]/hh-M[k]*hh/6)*a+(P[k+1]/hh-M[k+1]*hh/6)*b
    return resample(Q,step)
def resample(Q,step):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.linspace(0,s[-1],max(8,int(s[-1]/step)));return np.stack([np.interp(u,s,Q[:,i]) for i in (0,1)],1)
def crossings(Q):
    a=Q[:-1];d=np.diff(Q,axis=0);n=len(a);i,j=np.triu_indices(n,3);r=a[j]-a[i];c=d[i,0]*d[j,1]-d[i,1]*d[j,0];c=np.where(abs(c)<1e-9,1e-9,c)
    t=(r[:,0]*d[j,1]-r[:,1]*d[j,0])/c;u=(r[:,0]*d[i,1]-r[:,1]*d[i,0])/c;m=(t>=0)&(t<1)&(u>=0)&(u<1)
    ang=abs(c[m])/(np.hypot(*d[i[m]].T)*np.hypot(*d[j[m]].T));return i[m]+t[m],j[m]+u[m],ang
def heights(Q,h,w):   # 교차점마다 위·아래를 번갈아 놓는다
    i,j,_=crossings(Q);ev=sorted([(x,k) for k,x in enumerate(i)]+[(x,k) for k,x in enumerate(j)]);z=np.zeros(len(Q));sgn=1;x=np.arange(len(Q));W=np.zeros(len(Q))
    for p,k in ev:
        g=np.exp(-((x-p)/w)**2);z+=sgn*g;W+=g;sgn=-sgn
    return h*z/np.maximum(W,1)
def score(Q,r,C,R):
    i,j,ang=crossings(Q)
    if not 7<=len(i)<=13: return 'n'
    if ang.min()<.45: return 'ang'
    X=Q[i.astype(int)];D=np.hypot(X[:,None,0]-X[None,:,0],X[:,None,1]-X[None,:,1])+np.eye(len(X))*99
    if D.min()<2.3*r: return 'gap'
    d=np.diff(Q,axis=0);th=np.unwrap(np.arctan2(d[:,1],d[:,0]));k=abs(np.diff(th))/ST
    if k.max()>1/(1.45*r): return 'curve'
    f=np.abs(np.arange(len(Q))[:,None]-np.arange(len(Q))[None])>20/ST;DD=np.hypot(Q[:,None,0]-Q[None,:,0],Q[:,None,1]-Q[None,:,1]);near=((DD<2.3*r)&f).sum()/len(i)
    K=Q[Q[:,0]>C[0]-R];g=np.histogram2d(K[:,0],K[:,1],bins=5,range=[[C[0]-R,C[0]+R],[C[1]-R,C[1]+R]])[0]
    return near*.25+g.std()*1.0+(g<1).sum()*1.2+k.max()*r*4
def cand(seed,C,R,Y,x0,step=1.2):
    g=np.random.default_rng(seed);n=g.integers(8,11);th=g.uniform(0,6.283)+np.cumsum(g.uniform(1.7,2.9,n))*g.choice([-1,1]);rr=R*g.uniform(.55,1.0,n)
    P=np.stack([C[0]+rr*np.cos(th),C[1]+rr*np.sin(th)],1);return spline(np.r_[[[x0-60,Y],[x0-30,Y],[x0,Y]],P],step)
C=(322,176);R=62;Y=236;X0=248;RAD=6.4
def job(s):
    try: v=score(cand(s,C,R,Y,X0,ST),RAD,C,R)
    except Exception: v=None
    return (v,s)
if __name__=='__main__':
    from multiprocessing import Pool
    from PIL import Image,ImageDraw
    import collections
    L=[];why=collections.Counter();t0=time.time()
    with Pool(16) as p:
        for v,k in p.imap_unordered(job,range(10**7),100):
            if isinstance(v,float): L.append((v,k))
            else: why[v]+=1
            if time.time()-t0>float(sys.argv[1]): p.terminate();break
    L.sort();print(why)
    print(len(L),L[:12]);im=Image.new('RGB',(1720,1290),'white');dr=ImageDraw.Draw(im)
    for n,(v,s) in enumerate(L[:12]):
        Q=cand(s,C,R,Y,X0);z=heights(Q,1,9);o=np.array([n%4*430,n//3*0+n//4*430]);T=(Q-[200,80])*2.1+o
        for lo in (-1,0,1):
            for a in range(len(T)-1):
                if int(z[a]>.3)-int(z[a]<-.3)==lo and T[a,0]>o[0]: dr.line([tuple(T[a]),tuple(T[a+1])],fill='white',width=36);dr.line([tuple(T[max(a-3,0)]),tuple(T[min(a+3,len(T)-1)])],fill='#e2683c',width=25)
        dr.text(tuple(o+8),f'{s} {v:.1f}',fill='black')
    im.save(os.path.join(H,'knots.png'))
