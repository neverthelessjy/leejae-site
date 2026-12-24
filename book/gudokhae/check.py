# 통합본과 원본 7개를 대조한다. python check.py (book.pdf를 만든 뒤)
import re,collections,numpy as np,pymupdf as fz,build as B
D=B.sources();P,pos,an=B.plan(D);b=fz.open(B.H+'/book.pdf');bad=0;n=collections.Counter()
def no(*a):
    global bad;bad+=1;print('!!',*a)
assert len(b)==len(P)
W=lambda t:collections.Counter(re.sub('검수 필요','',t).split())
def gray(p,clip=None,z=1.5):
    x=p.get_pixmap(matrix=fz.Matrix(z,z),clip=clip,colorspace=fz.csGRAY);return np.frombuffer(x.samples,np.uint8).reshape(x.height,x.stride)[:,:x.width].astype(int)
T=lambda p:re.sub(r'\s','',p.get_text())
cover=collections.defaultdict(list)
for i,x in enumerate(P):
    if x[0]=='src':                       # 가이드·문항: 글자와 그림을 원본과 비교
        s=D[x[1]][x[2]];miss=W(s.get_text())-W(b[i].get_text());n['가이드·문항 쪽']+=1
        if miss: no(i+1,'글자 빠짐',dict(miss))
        if x[1]!=2:
            c=fz.Rect(18,0,577,785);tmp=fz.open();tp=tmp.new_page(width=595.28,height=841.89);tp.show_pdf_page(tp.rect,D[x[1]],x[2]);g=gray(tp,c);h=gray(b[i],c);m=(min(g.shape[0],h.shape[0]),min(g.shape[1],h.shape[1]));d=(abs(g[:m[0],:m[1]]-h[:m[0],:m[1]])>150).mean()
            if d>.004: no(i+1,'그림 차이',round(d,4))
    if x[0]=='ans':
        y1=0
        for pn,a,e,y,r in x[2]:
            cover[x[1],pn].append((a,e));y1c=y+(e-a)*x[3]
            if y<y1-.5 or y1c>B.BOT+6: no(i+1,'겹침/넘침',y,y1,y1c)
            y1=y1c
    if '검수' in b[i].get_text(): no(i+1,'검수 표시 남음')
for ci,c in enumerate(B.C):               # 해설: 원본의 모든 글줄이 한 번씩 들어갔는지
    for pn in range(c[6][0]-1,c[6][1]):
        first=pn==c[6][0]-1;bs=[g for g in B.bands(D[ci][pn]) if g[1]-g[0]>1.2]
        if first: k=next(j for j,g in enumerate(bs) if g[1]-g[0]>28 and g[0]>95);print(f'{ci+1}장 해설 첫 쪽에서 뺀 부분(제목·정답표):',[tuple(round(v) for v in g) for g in bs[:k+1]]);bs=bs[k+1:]
        for g in bs:
            n['해설 글줄']+=1;h=sum(a<=g[0]+.5 and g[1]-.5<=e for a,e in cover[ci,pn])
            if h!=1: no(ci+1,pn+1,'글줄',g,'들어간 횟수',h)
    if ci:                                # 정답: 원본 정답표와 비교(1주차는 글자 정보가 없어 눈으로 확인)
        t=D[ci][c[6][0]-1].get_text();q=re.findall(r'\b(\d\d)\s+([①-⑤])',t)[:len(c[7])];n['정답']+=len(q)
        if ''.join(v for _,v in q)!=c[7]: no(ci+1,'정답',q,c[7])
for i,(o,g,q,s) in enumerate(pos):
    if o%2==0: no('장 표지가 짝수 쪽',i+1)
    if '정답과해설' not in T(b[s-1]) or B.C[i][0].replace(' ','') not in T(b[o-1]): no('쪽 번호',i+1,repr(b[s-1].get_text()[-60:]),repr(b[o-1].get_text()[:80]))
print(dict(n),'해설 배율',sorted({(x[1]+1,x[3]) for x in P if x[0]=='ans'}),len(b),'쪽','문제 없음' if not bad else f'문제 {bad}건')
