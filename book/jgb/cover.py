# 정공법 통합본 표지 시안 3종. python book/jgb/cover.py -> cover.html -> promo/render.ps1 로 PDF
import os,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));F=H+'/../../promo/assets/fonts/NotoSansKR-900.ttf';A='../../promo/assets/'

def glyphs(w,h,chars,size,ys,cx=.5,sx=1.0):
    """글자를 세로로 쌓은 흑백 그림(0~1). ys: 글자 중심의 세로 위치 비율"""
    im=Image.new('L',(w,h),0)
    for ch,y in zip(chars,ys):
        f=ImageFont.truetype(F,int(size));b=f.getbbox(ch);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0)
        ImageDraw.Draw(g).text((-b[0],-b[1]),ch,font=f,fill=255)
        g=g.resize((int(g.width*sx),g.height),Image.LANCZOS)
        im.paste(g,(int(w*cx-g.width/2),int(h*y-g.height/2)))
    return im

# ---------- 1. 미로: 정공법은 돌아가지 않고 곧장 뚫는다 ----------
def maze():
    random.seed(11);N,M,S=30,38,7.0   # 칸 수, 한 칸 7mm
    D=((1,0),(-1,0),(0,1),(0,-1));seen={(15,0)};st=[(15,0)];op=set();par={}
    while st:
        x,y=st[-1];nb=[(x+a,y+b) for a,b in D if 0<=x+a<N and 0<=y+b<M and (x+a,y+b) not in seen]
        if not nb: st.pop();continue
        n=random.choice(nb);seen.add(n);par[n]=(x,y);op|={((x,y),n),(n,(x,y))};st.append(n)
    bx0,bx1=15*S,16*S;w=[]   # 광선이 지나는 칸
    for y in range(M+1):
        for x in range(N):
            if x==15: continue
            if 0<y<M and ((x,y-1),(x,y)) in op: continue
            w.append((x*S,y*S,x*S+S,y*S))
    for x in range(N+1):
        for y in range(M):
            if 0<x<N and ((x-1,y),(x,y)) in op: continue
            w.append((x*S,y*S,x*S,y*S+S))
    path=[(15,M-1)]
    while path[-1] in par: path.append(par[path[-1]])
    pts=' '.join(f'{x*S+S/2:.1f},{y*S+S/2:.1f}' for x,y in path)
    lines=''.join(f'<path d="M{a} {b}L{c} {d}"/>' for a,b,c,d in w)
    # 뚫린 벽 조각
    deb=''
    for y in range(1,M):
        if ((15,y-1),(15,y)) in op: continue
        for s in (-1,1):
            for _ in range(random.choice((0,1,1,2))):
                cx=(bx0 if s<0 else bx1)+s*random.uniform(.6,3);cy=y*S+random.uniform(1.5,5.4);q=random.uniform(.7,1.7)
                deb+=f'<rect x="{-q/2:.2f}" y="-.45" width="{q:.2f}" height=".9" transform="translate({cx:.1f} {cy:.1f}) rotate({random.uniform(0,180):.0f})"/>'
    h=M*S
    return f'''<section class="pg m"><svg viewBox="0 0 210 297"><g stroke="#fff" stroke-width="1.1" stroke-linecap="square" fill="none">{lines}</g>
<polyline points="{pts}" fill="none" stroke="#8ea2ff" stroke-width=".7" stroke-linejoin="round" stroke-dasharray="1.6 1.6"/>
<g fill="#fff">{deb}</g><rect x="{bx0+.2}" y="-1" width="{S-.4}" height="{h+3}" fill="#ffd43b"/><path d="M{bx0-5} {h+1}H{bx1+5}L{(bx0+bx1)/2} {h+11}Z" fill="#ffd43b"/></svg>
<h1>정공법</h1><p class="s">돌아가지 않는다.<br>정해진 공식으로 푸는 문법</p><p class="v">통합본</p><img src="{A}leejae-logo-bubble-white.png"></section>'''

# ---------- 2. 선: 줄만 있는데 글자가 보인다 ----------
def lines():
    k=4;im=glyphs(210*k,297*k,'정공법',92*k,(.165,.455,.745),sx=1.7)
    g=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1*k)),float)/255
    o='';step=2.05;n=int(297/step)+8
    xs=np.arange(-2,212.1,.5)
    for i in range(n):
        y0=i*step-3
        v=np.array([g[min(max(int(y0*k),0),297*k-1),min(max(int(x*k),0),210*k-1)] for x in xs])
        yy=y0-v*4.4
        t=.34+v*.95
        up=' '.join(f'{x:.1f},{y:.2f}' for x,y in zip(xs,yy-t/2));dn=' '.join(f'{x:.1f},{y:.2f}' for x,y in zip(xs[::-1],(yy+t/2)[::-1]))
        o+=f'<polygon points="{up} {dn}"/>'
    return f'<section class="pg l"><svg viewBox="0 0 210 297"><g fill="#111">{o}</g></svg><div class="tag"><img src="{A}leejae-logo-bubble-black.png"><div><b>정공법</b><p>구조가 보이면 답이 보인다</p></div><i>통합본</i></div></section>'

# ---------- 3. 블록 도시: 그림은 cover_city.py 가 만든다 ----------
def city():
    return f'<section class="pg c"><img class="bg" src="cover-city.png"><div class="t"><span>통합본</span></div><p>정해진 공식으로<br>푸는 문법</p><img class="lg" src="{A}leejae-logo-bubble-white.png"></section>'

if __name__=='__main__':
  css='''.m{background:#1d35e0;color:#fff}.pg svg{position:absolute;inset:0;width:210mm;height:297mm}
.m h1{position:absolute;left:13mm;bottom:9mm;font-weight:900;font-size:38pt;line-height:1;letter-spacing:-.03em}
.m .s{position:absolute;left:122mm;bottom:9mm;font-weight:500;font-size:9.5pt;line-height:1.55}
.m .v{position:absolute;left:56mm;bottom:10mm;font-weight:700;font-size:11pt;line-height:1}
.m img{position:absolute;right:12mm;bottom:7.5mm;height:15mm}
.l .tag{position:absolute;left:0;right:0;bottom:0;height:27mm;background:#fff;display:flex;align-items:center;gap:5mm;padding:0 14mm;border-top:.6mm solid #111}
.l .tag img{height:16mm}.l .tag b{font-weight:900;font-size:19pt;line-height:1.2}.l .tag p{font-weight:500;font-size:9.5pt}.l .tag i{font-style:normal;font-weight:700;font-size:12pt;margin-left:auto}
.c{color:#fff}.c .bg{position:absolute;inset:0;width:210mm;height:297mm}
.c .t{position:absolute;left:14mm;top:13mm;display:flex;gap:3mm;align-items:baseline}.c .t b{font-weight:900;font-size:24pt;line-height:1}.c .t span{font-weight:900;font-size:17pt;line-height:1}
.c p{position:absolute;left:14mm;bottom:13mm;font-weight:700;font-size:12pt}.c .lg{position:absolute;right:14mm;top:12mm;height:19mm}'''
  open(H+'/cover.html','w',encoding='utf-8').write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>정공법 통합본 표지 시안</title><link rel="stylesheet" href="style.css"><style>{css}</style><body>{maze()}{lines()}{city()}</body></html>')
