# 정공법 통합본 표지 시안 3차. cover_rook.py, cover_book.py 로 그림을 만든 뒤 이 파일 -> cover.html -> render.ps1
import os,math
H=os.path.dirname(os.path.abspath(__file__));A='../../promo/assets/'
def book(): return '<section class="pg"><img class="bg" src="cover-book.png"></section>'
def rook(): return f'<section class="pg r"><img class="bg" src="cover-rook.png"><h1>정공법</h1><p class="a">곧게, 정면으로.</p><p class="b">정해진 공식으로<br>푸는 문법 통합본</p><img class="lg" src="{A}leejae-logo-bubble-white.png"></section>'
R,Y,B,K,W='#d5402b','#f0b323','#1f5aa8','#1b1b1b','#fbfaf5'
def leaf(x,y,w,h,c,t,rot=0,tc='#fff'):   # 매단 점이 (x,y)
    p=f'M0 0C{w*.62} {h*.10} {w*.60} {h*.72} {w*.08} {h}C{-w*.50} {h*.86} {-w*.58} {h*.22} 0 0Z'
    return f'<g transform="translate({x} {y}) rotate({rot})"><path d="{p}" fill="{c}"/><circle cx="0" cy="1.6" r=".55" fill="#fff"/></g>',f'<text x="{x-h*.5*math.sin(math.radians(rot))+w*.03:.2f}" y="{y+h*.52:.2f}" fill="{tc}">{t}</text>'
def mobile():
    wire=[];sh=[];tx=[]
    def ln(x0,y0,x1,y1): wire.append(f'<path d="M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}"/>')
    def hang(n,x,y):
        drop=n.get('drop',10);ln(x,y,x,y+drop);y+=drop
        if 'arm' in n:
            l,r=n['kids'];wl,wr=wt(l),wt(r);a=n['arm']*wr/(wl+wr);b=n['arm']-a;k=n.get('tilt',0)   # 지렛대 균형으로 받침점을 정한다
            xl,yl,xr,yr=x-a,y+k*a+2.2,x+b,y-k*b+2.2;wire.append(f'<path d="M{xl:.2f} {yl:.2f}Q{x-a*.4:.2f} {y+k*a*.4-1.2:.2f} {x:.2f} {y:.2f}Q{x+b*.4:.2f} {y-k*b*.4-1.2:.2f} {xr:.2f} {yr:.2f}"/>')
            hang(l,xl,yl);hang(r,xr,yr)
        else:
            g,t=leaf(x,y-1.6,*n['leaf']);sh.append(g);tx.append(t)
            if 'sub' in n: hang(n['sub'],x+n['leaf'][0]*.08,y-1.6+n['leaf'][1]-1.4)
    def wt(n): return n.get('w',0)+sum(wt(k) for k in n.get('kids',[]))+(wt(n['sub']) if 'sub' in n else 0)
    tree=dict(drop=34,arm=106,tilt=.07,kids=[
      dict(drop=24,arm=74,tilt=-.09,kids=[dict(drop=12,w=10,leaf=(31,47,R,'주어',7)),
        dict(drop=40,arm=48,tilt=.08,kids=[dict(drop=10,w=6,leaf=(24,33,Y,'수식어',9,K)),dict(drop=22,w=7,leaf=(26,37,W,'목적어',-7,K))])]),
      dict(drop=22,w=26,leaf=(50,70,K,'동사',-5),sub=dict(drop=20,arm=38,tilt=-.09,kids=[dict(drop=12,w=8,leaf=(26,37,B,'접속사',6)),dict(drop=20,w=6,leaf=(21,29,R,'보어',-9))]))])
    hang(tree,122.5,-2)
    w=f'<g fill="none" stroke="#1b1b1b" stroke-width=".38" stroke-linecap="round">{"".join(wire)}</g>'
    allg=w+''.join(sh)
    import re;dark=re.sub(r'(fill|stroke)="#[0-9a-f]+"',r'\1="#43545a"',allg)
    return f'''<section class="pg mo"><svg viewBox="0 0 210 297"><defs><filter id="f" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.7"/></filter></defs><g transform="translate(12 -3) scale(.88)"><g transform="translate(9 11)" opacity=".20" filter="url(#f)">{dark}</g>{allg}<g class="tx">{"".join(tx)}</g></g></svg>
<div class="t"><h1>정공법</h1><p>정해진 공식으로 푸는 문법<br>통합본</p><img src="{A}leejae-logo-bubble-black.png"></div></section>'''
css='''@font-face{font-family:SK;src:local('Noto Serif KR Black'),local('NotoSerifKR-Black');font-weight:900}
.pg .bg{position:absolute;inset:0;width:210mm;height:297mm}.pg svg{position:absolute;inset:0;width:210mm;height:297mm}
.r{color:#f6efdf;font-family:'Noto Serif KR',Batang,serif}.r h1{position:absolute;left:17mm;top:19mm;font-weight:900;font-size:74pt;line-height:1;letter-spacing:-.04em}
.r .a{position:absolute;left:18.5mm;top:51mm;font-weight:500;font-size:15pt}.r .b{position:absolute;right:17mm;top:22mm;text-align:right;font-weight:500;font-size:10.5pt;line-height:1.65}.r .lg{position:absolute;right:17mm;bottom:14mm;height:19mm}
.mo{background:linear-gradient(160deg,#e6ecec,#cfdadc)}.mo .tx text{font:700 4.4px NK;text-anchor:middle}
.mo .t{position:absolute;left:17mm;right:17mm;bottom:15mm;display:flex;align-items:flex-end;gap:7mm}.mo h1{font-weight:900;font-size:44pt;line-height:.95;letter-spacing:-.04em}.mo p{font-weight:500;font-size:10pt;line-height:1.5}.mo .t img{height:19mm;margin-left:auto}'''
open(H+'/cover.html','w',encoding='utf-8').write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>정공법 통합본 표지 시안</title><link rel="stylesheet" href="style.css"><style>{css}</style><body>{book()}{rook()}{mobile()}</body></html>')
