# 이재,영어 검은 말풍선 로고의 가장자리를 다시 딴다: 흰 테두리 제거 + '이' 세로획 끝을 말풍선 곡선에 맞춤. python clean_logo.py <입력.png> <출력.png>
import sys,numpy as np
from PIL import Image,ImageDraw
Z=3;L=Image.open(sys.argv[1]).convert('RGBA');w=Image.new('RGBA',(L.width+24,L.height+24),(255,)*4);w.alpha_composite(L,(12,12))   # 흰 종이에 올린 원래 모습
g=w.convert('L').resize((w.width*Z,w.height*Z),Image.BICUBIC);C=np.clip((np.asarray(g).astype(float)-20)/(235-20),0,1)   # 0 검정, 1 흰색
H,W=C.shape;yy,xx=np.mgrid[0:H,0:W]
# 말풍선 윗부분을 원으로 맞춘다
top=[(x,np.argmax(C[:,x]<.5)) for x in range(int(W*.12),int(W*.86),3) if (C[:H//2,x]<.5).any()];P=np.array(top,float)
for _ in range(6):
    A=np.c_[2*P[:,0],2*P[:,1],np.ones(len(P))];cx,cy,k=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0];r=np.sqrt(k+cx*cx+cy*cy);e=np.abs(np.hypot(P[:,0]-cx,P[:,1]-cy)-r);P=P[e<max(1.5,2.5*np.median(e))]
print('원 맞춤 오차(원본 화소)',round(e.max()/Z,2),'점',len(P),'중심',cx/Z,cy/Z,'반지름',r/Z)
d=np.hypot(xx-cx,yy-cy);col=np.flatnonzero((C[int(cy-r+20*Z)]>.5)&(np.abs(np.arange(W)-cx)<r*.2));a,b=col[0],col[-1]     # 흰 획의 좌우 끝
print('획 너비',(b-a)/Z)
notch=(xx>=a-2*Z)&(xx<=b+2*Z)&(yy<cy-r*.8)
m=Image.fromarray(np.where((C>.5)&~(notch&(d<r+Z)),255,0).astype(np.uint8)).copy();ImageDraw.floodfill(m,(0,0),128);out=np.asarray(m)==128
near=out.copy()
for _ in range(2*Z):   # 바깥에서 안쪽으로 2화소까지가 가장자리
    n=near.copy();n[1:]|=near[:-1];n[:-1]|=near[1:];n[:,1:]|=near[:,:-1];n[:,:-1]|=near[:,1:];near=n
alpha=np.where(near,1-C,1.);rgb=np.where(near,0.,C)
rowC=C[int(cy-r+20*Z)];cover=np.clip(r-d+.5,0,1);alpha=np.where(notch,cover,alpha);rgb=np.where(notch&(d>r-24*Z),rowC[None,:],rgb)
o=np.dstack([rgb]*3+[alpha]);o[...,:3]*=o[...,3:];h,v=H//2,W//2;o=o[:h*2,:v*2].reshape(h,2,v,2,4).mean((1,3));o[...,:3]/=np.maximum(o[...,3:],1e-6)
im=Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8),'RGBA');im=im.crop(im.getchannel('A').point(lambda x:255*(x>8)).getbbox());im.save(sys.argv[2],optimize=True);print(im.size)
