# 구독해 통합본. 1) python build.py pages → 직접 짠 쪽(표지·차례·장 표지 등) HTML  2) render.ps1 로 pages.pdf  3) python build.py book → book.pdf
# 원본 주차 PDF는 드라이브 `16.교재작업/구독해/`에서 읽기만 한다(원본은 고치지 않음).
import sys,os,glob,json
import numpy as np
import pymupdf as fz
H=os.path.dirname(os.path.abspath(__file__));SRC=os.path.expanduser('~')+'/내 드라이브(neverthelessjy@gmail.com)/16.교재작업/구독해'
FONT=os.path.join(H,'../../promo/assets/fonts');NAVY='#23398f';ROPE='#e2602f';T=('#ff8248','#ffffff','#ffd45e')   # T: 표지 제목 구·독·해 색
nv=tuple(int(NAVY[i:i+2],16)/255 for i in (1,3,5));gr=(.45,.47,.52)
# 이름, 부제, 단서 카드 2개, 가이드 쪽, 문항 쪽, 해설 쪽(원본 쪽 번호), 정답
C=[('대의파악','주제 · 요지 · 제목',[('구도파악','글 전체가 어떤 틀로 짜여 있는지 먼저 본다.'),('첫 문장','첫 문장에서 글의 화제와 방향을 잡는다.')],'수능 대표 지문 구조 7',(3,9),(10,13),(14,16),'②②①②'),
('함축의미 추론','밑줄 친 어구·문장의 숨은 의미',[('주제 먼저','밑줄 문장은 주제문을 바꿔 말한 것이다. 글의 주제부터 잡는다.'),('공통 속성','밑줄 어구와 공통 속성을 가진 어구를 지문에서 찾아 연결한다.')],'유형 분석 · 불변의 패턴 07 · 수능 기출 example',(3,5),(6,10),(11,15),'⑤⑤④②③'),
('빈칸추론','빈칸에 들어갈 단어·어구·문장 추론',[('빈칸 문장 먼저','빈칸 문장을 읽고, 글에서 무엇을 찾아야 하는지부터 정한다.'),('단서 연결','주제문·연결어·지시어에서 단서를 찾아 빈칸과 연결한다.')],'유형 분석 · Warm Up · 불변의 패턴 21 · 22',(3,6),(7,16),(17,26),'③①③④②③⑤①⑤④'),
('빈칸추론 2','빈칸의 위치로 단서가 있는 곳을 정한다',[('전반부·중반부 빈칸','전반부 빈칸은 주제문이다. 중반부 빈칸은 세부 사항의 핵심이므로 빈칸 앞뒤 문장에서 단서를 찾는다.'),('후반부 빈칸','후반부 빈칸은 결론이나 요약이다. 앞의 세부 사항을 종합해 주제문을 다시 말하는 선택지를 고른다.')],'빈칸 위치별 전략 · Warm Up · 해결전략 1 · 2',(3,6),(7,14),(15,22),'②④②④②①⑤②'),
('글의 순서','단락 첫머리의 단서로 앞에 올 내용을 정한다',[('단서가 있을 때','각 단락 첫 문장의 대명사·정관사·연결어를 찾는다. 그것이 가리키거나 이어받는 내용이 있는 단락이 바로 앞에 온다.'),('단서가 없을 때','시간의 흐름, 원인과 결과, 문제와 해결, 비교와 대조처럼 글의 구조를 보고 내용 전개상 가장 자연스러운 순서로 놓는다.')],'유형 분석 · 불변의 패턴 25 · 26 · Warm Up · 전략적용',(3,8),(9,14),(15,20),'②②④④④③'),
('문장 삽입','주어진 문장의 단서와 글의 끊긴 곳으로 자리를 정한다',[('주어진 문장의 단서','주어진 문장의 대명사·관사·연결어를 찾는다. 그것이 가리키거나 이어받는 내용이 있는 문장 바로 뒤가 들어갈 자리다.'),('흐름이 끊기는 곳','본문에서 가리킬 대상이 없는 대명사·지시어, 어색한 연결어가 나오는 문장을 찾는다. 그 문장 바로 앞이 정답이다.')],'유형 분석 · 불변의 패턴 27 · 28 · Warm Up · 전략적용',(3,10),(11,14),(15,18),'④⑤⑤②'),
('요약문 완성','요약문으로 찾을 것을 정하고, 핵심어를 바꿔 말한 단어를 고른다',[('요약문부터 읽기','요약문은 빈칸을 빼도 글의 요지를 담고 있다. 먼저 요약문을 읽고 (A)·(B)에 무엇이 들어가야 하는지 정한 뒤 글을 읽는다.'),('핵심어 바꿔 말하기','정답 선택지는 지문의 핵심 단어를 다른 말로 바꿔 쓴 것이다. (A)·(B)를 따로따로 지문의 근거와 맞춰 본다.')],'유형 분석 · 불변의 패턴 1 · 2 · 기출 example',(3,7),(8,13),(14,19),'①②②①①①')]
TOP,BOT=52,782
def sources(): return [fz.open(p) for p in sorted(glob.glob(SRC+'/구독해 [1-7]주차*.pdf'))]
def bands(p,x0=0,z=3,x1=999):   # 글줄 띠(위, 아래) 목록
    px=p.get_pixmap(matrix=fz.Matrix(z,z),colorspace=fz.csGRAY);a=np.frombuffer(px.samples,np.uint8).reshape(px.height,px.stride)[:,int(x0*z):min(px.width,int(x1*z))]
    r=(a<235).any(1);e=np.flatnonzero(np.diff(np.r_[0,r.astype(int),0]));return [(s/z,t/z) for s,t in zip(e[::2],e[1::2])]
def lay(ci,segs,SK):
    out=[]
    if 1:
        y=TOP+64;pg=[]
        i=0
        while i<len(segs):
            pn,a,b_,first=segs[i];gap=0 if not pg or y==TOP else (26 if first else 9);h=(b_-a)*SK
            # 문항 첫 덩어리는 다음 덩어리와 떨어지지 않게 한다
            need=h+gap+((min(60,(segs[i+1][2]-segs[i+1][1])*SK)) if first and i+1<len(segs) and not segs[i+1][3] else 0)
            if y+need>BOT and pg: out.append((ci,pg,SK));pg=[];y=TOP;continue
            y+=gap;pg.append((pn,a,b_,y,first and gap>0));y+=h;i+=1
        out.append((ci,pg,SK))
    return out
def answers(docs):
    """해설을 문항 단위로 잘라 쪽에 앉힌다 → [장, [(원본 쪽, 위, 아래, 놓을 y)]]"""
    out=[]
    for ci,c in enumerate(C):
        d=docs[ci];segs=[]
        for pn in range(c[6][0]-1,c[6][1]):
            b=bands(d[pn]);y0=0
            if pn==c[6][0]-1:   # 첫 쪽은 제목과 정답표를 뺀다(정답표는 새로 만든다)
                tb=[g for g in b if g[1]-g[0]>28 and g[0]>95];y0=tb[0][1]+2
            b=[g for g in b if g[0]>=y0 and g[1]-g[0]>1.2];cut=[0]+[i for i in range(1,len(b)) if b[i][0]-b[i-1][1]>14.5]+[len(b)]
            num=[g[0] for g in bands(d[pn],0,3,95) if g[1]-g[0]>7 and g[0]>=y0]
            for q in range(len(cut)-1):
                g=b[cut[q]:cut[q+1]];t,e=g[0][0]-2,g[-1][1]+2;new=any(t-4<=v<t+14 for v in num)
                if segs and segs[-1][0]==pn and segs[-1][2]-segs[-1][1]<18: segs[-1][2]=e
                else: segs.append([pn,t,e,new])
        lo=79 if ci in(1,2,3,4) else 82;best=min((lay(ci,segs,k/100) for k in range(lo,83)),key=lambda r:(len(r),-r[0][2]));out+=best
    return out
def plan(docs):
    P=[('gen','cover'),('gen','how'),('gen','toc'),('gen','clue')];pos=[]
    for ci,c in enumerate(C):
        if len(P)%2: P.append(('gen','note'))
        o=len(P)+1;P.append(('gen',f'ch{ci}'));g=len(P)+1;P+= [('src',ci,n-1) for n in range(c[4][0],c[4][1]+1)];q=len(P)+1;P+=[('src',ci,n-1) for n in range(c[5][0],c[5][1]+1)];pos.append([o,g,q,0])
    P.append(('gen','log'))
    if len(P)%2: P.append(('gen','note'))
    an=len(P)+1;P.append(('gen','ans'))
    for ci,pg,sk in answers(docs):
        if not pos[ci][3]: pos[ci][3]=len(P)+1
        P.append(('ans',ci,pg,sk))
    while len(P)%2==0: P.append(('gen','note'))
    P.append(('gen','back'));return P,pos,an
CSS=f'''@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font-family:S;color:#1d2230;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.p{{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page;padding:22mm 17mm}}.p:last-child{{break-after:auto}}.a{{position:absolute}}.m{{font-family:M;font-weight:900}}
h2{{font:900 25pt/1.3 M;margin:0 0 3mm;letter-spacing:-.02em}}.lead{{font-size:11pt;line-height:1.75;color:#4a5060;margin:0}}.n{{color:{NAVY}}}.r{{color:{ROPE}}}
table{{border-collapse:collapse;width:100%}}'''
def html(P,pos,an):
    for w in (400,500,700,900): pass
    ff=''.join(f"@font-face{{font-family:S;font-weight:{w};src:url('../../promo/assets/fonts/NotoSansKR-{w}.ttf')}}" for w in (400,500,700,900))+''.join(f"@font-face{{font-family:M;font-weight:{w};src:url('../../promo/assets/fonts/NotoSerifKR-{w}.ttf')}}" for w in (500,700,900))
    logo="<img src='../../promo/assets/leejae-logo-bubble-black.png' class=a style='{}'>";art="<img src='rope-print.jpg' class=a style='width:420mm;height:297mm;top:0;left:{}mm'>"
    G={}
    G['cover']=f"""<div class=p style='padding:0;color:#fff'>{art.format(-210)}
<div class='a' style='left:19mm;top:21mm;font:500 12.5pt/1 M;letter-spacing:.02em'>수능 영어 독해 유형 일곱 가지</div>
<div class='a m' style='left:14.5mm;top:27mm;font-size:143pt;line-height:1.06;letter-spacing:.005em;white-space:nowrap'><span style='color:{T[0]}'>구</span><span style='font-size:.68em'>.</span><span style='color:{T[1]}'>독</span><span style='font-size:.68em'>.</span><span style='color:{T[2]}'>해</span></div>
<div class='a' style='left:19mm;top:87.5mm;font:700 18pt/1.2 M;letter-spacing:.01em'><span style='color:{T[0]}'>구문</span>과 <span style='color:{T[1]}'>독해</span>의 <span style='color:{T[2]}'>해법</span></div>
<div class='a' style='right:19mm;top:21mm;font:700 12.5pt/1 M;'>통합본</div>
<div class='a' style='left:19mm;bottom:19mm;font:700 17pt/1.5 M'>구문이 보이면<br>독해가 풀린다</div>{logo.format('right:18mm;bottom:15mm;width:21mm')}</div>"""
    G['back']=f"""<div class=p style='padding:0;color:#fff'>{art.format(0)}
<div class='a' style='left:22mm;top:40mm;font:900 27pt/1.5 M;letter-spacing:-.02em'>엉킨 문장도<br>끝을 찾으면<br>한 줄로 풀린다.</div>
<div class='a' style='left:22mm;top:104mm;font:500 11pt/2.05 M;color:#d5dcf6'>{'<br>'.join(f"<span style='display:inline-block;width:8mm'>{i+1}</span>{c[0]}" for i,c in enumerate(C))}</div>
<div class='a m' style='left:22mm;bottom:19mm;font-size:15pt'>구.독.해 통합본</div>{logo.format('right:20mm;bottom:15mm;width:17mm')}</div>"""
    st=[('구','구문','문장의 뼈대를 찾고, 끊어 읽는 기준을 세웁니다.','지문을 읽으며 주어와 동사에 표시하고, 긴 문장은 의미 단위로 끊습니다.'),('독','독해','문장 단위의 이해를 글 전체의 흐름으로 넓힙니다.','한 문장씩 읽은 뜻을 이어 글이 무엇을 말하는지 한 줄로 적습니다.'),('해','해법','유형별 풀이 전략으로 실전 문제에 적용합니다.','장마다 먼저 배운 두 가지 단서로 답의 근거를 지문에서 찾습니다.')]
    use=[('유형 가이드','유형이 묻는 것과 푸는 순서를 예시 지문으로 익힙니다.'),('실전 문항','한 쪽에 한 문항입니다. 근거 문장에 밑줄을 긋고 MEMO에 이유를 적습니다.'),('Words &amp; Expressions','문항을 푼 뒤에 봅니다. 몰랐던 단어만 표시해 둡니다.'),('정답과 해설','책 뒤에 있습니다. 오른쪽 칸에 놓친 단서를 적습니다.')]
    G['how']="<div class=p><h2>이 책을 쓰는 법</h2><p class=lead>매주 한 유형씩 공부한 구.독.해 일곱 주 분량을 한 권으로 묶었습니다.</p>"+"<div style='margin-top:11mm'>"+''.join(f"<div style='display:flex;gap:9mm;padding:6.5mm 0;border-top:.3mm solid #c9cfdf'><div class='m n' style='font-size:44pt;line-height:1;width:18mm'>{a}</div><div><div style='font:700 14pt/1.4 S'>{b}</div><div style='font-size:11pt;line-height:1.7;margin-top:1mm'>{x}</div><div style='font-size:10pt;line-height:1.7;color:#5b6172'>{y}</div></div></div>" for a,b,x,y in st)+"</div><h2 style='font-size:16pt;margin:10mm 0 4mm'>한 장을 공부하는 순서</h2><table>"+''.join(f"<tr style='border-top:.25mm solid #dde1ec'><td style='width:48mm;padding:3.4mm 0;font:700 10.5pt/1.5 S' class=n>{a}</td><td style='font-size:10.5pt;line-height:1.6'>{b}</td></tr>" for a,b in use)+"</table></div>"
    G['toc']="<div class=p><h2>차례</h2><table style='margin-top:9mm'><tr style='font-size:8.5pt;color:#6b7183;text-align:right'><td colspan=2></td><td style='width:16mm'>가이드</td><td style='width:16mm'>문항</td><td style='width:16mm'>해설</td></tr>"+''.join(f"<tr style='border-top:.3mm solid #c9cfdf'><td class='m r' style='width:14mm;font-size:23pt;padding:5.2mm 0;vertical-align:top;line-height:1'>{i+1}</td><td style='padding:4.6mm 0'><div style='font:900 15pt/1.35 M'>{c[0]}</div><div style='font-size:9.5pt;line-height:1.6;color:#5b6172'>{c[3]} · 실전 {len(c[7])}문항</div></td>"+''.join(f"<td style='text-align:right;font:700 12pt/1 M;vertical-align:top;padding-top:6.6mm'>{pos[i][k]}</td>" for k in (1,2,3))+"</tr>" for i,c in enumerate(C))+f"<tr style='border-top:.3mm solid #c9cfdf'><td></td><td colspan=3 style='padding:5mm 0;font:900 13pt/1.4 M'>풀이 기록표 <span style='font:400 9.5pt S;color:#5b6172'>&nbsp;43문항을 두 번 푸는 표</span></td><td style='text-align:right;font:700 12pt/1 M'>{[k for k,x in enumerate(P,1) if x[1]=='log'][0]}</td></tr><tr style='border-top:.3mm solid #c9cfdf;border-bottom:.3mm solid #c9cfdf'><td></td><td colspan=3 style='padding:5mm 0;font:900 13pt/1.4 M'>정답과 해설</td><td style='text-align:right;font:700 12pt/1 M'>{an}</td></tr></table></div>"
    G['clue']="<div class=p><h2>유형별 첫 단서</h2><p class=lead>문제를 펴면 무엇부터 볼지 정해 두고 읽습니다. 시험 전에 이 쪽만 다시 봐도 좋습니다.</p><table style='margin-top:8mm'>"+''.join(f"<tr style='border-top:.3mm solid #c9cfdf;vertical-align:top'><td style='width:40mm;padding:4mm 0;font:900 12.5pt/1.5 M'>{i+1}&nbsp; {c[0]}</td>"+''.join(f"<td style='padding:4.2mm 0 4.2mm 5mm;width:68mm'><div class=n style='font:700 10.5pt/1.5 S'>{a}</div><div style='font-size:9.3pt;line-height:1.6;color:#3d4354'>{b}</div></td>" for a,b in c[2])+"</tr>" for i,c in enumerate(C))+"</table></div>"
    strip="<img src='rope-{}.jpg' class=a style='left:0;width:210mm;height:74mm;{}'>"
    for i,c in enumerate(C):
        o,g,q,s=pos[i]
        G[f'ch{i}']=f"""<div class=p>{strip.format(7-i,'top:30mm')}
<div class='a m n' style='left:17mm;top:122mm;font-size:17pt'>{i+1}장</div><div class='a m' style='left:16mm;top:130mm;font-size:46pt;letter-spacing:-.04em;line-height:1.3;white-space:nowrap'>{c[0]}</div><div class=a style='left:17mm;top:155mm;font-size:12.5pt;color:#4a5060'>{c[1]}</div>
<div class=a style='left:17mm;right:17mm;top:175mm;display:flex;gap:10mm'>{''.join(f"<div style='flex:1;border-top:.8mm solid {NAVY};padding-top:4mm'><div style='font:700 13.5pt/1.5 S'>{a}</div><div style='font-size:10.5pt;line-height:1.75;color:#3d4354;margin-top:1.5mm'>{b}</div></div>" for a,b in c[2])}</div>
<table class=a style='left:17mm;width:176mm;bottom:27mm;font-size:10.5pt'>{''.join(f"<tr style='border-top:.25mm solid #d3d8e6'><td class=n style='width:32mm;padding:3mm 0;font-weight:700'>{a}</td><td>{b}</td><td style='text-align:right;font:700 11.5pt M'>{n}</td></tr>" for a,b,n in (('유형 가이드',c[3],g),('실전 문항',f'{len(c[7])}문항',q),('정답과 해설','',s)))}</table></div>"""
    G['ans']=f"""<div class=p>{strip.format(0,'top:-22mm')}<div class='a m' style='left:16mm;top:62mm;font-size:46pt;letter-spacing:-.04em;line-height:1.3'>정답과 해설</div><div class=a style='left:17mm;top:88mm;font-size:12pt;line-height:1.7;color:#4a5060'>답을 맞춘 뒤, 해설의 근거와 내가 표시한 근거가 같은지 비교합니다.</div>
<table class=a style='left:17mm;width:176mm;top:112mm'>{''.join(f"<tr style='border-top:.3mm solid #c9cfdf'><td style='width:44mm;padding:4.2mm 0;font:900 12pt/1.7 M'>{i+1}&nbsp; {c[0]}</td><td>{''.join(f'<span style=display:inline-block;width:23mm;font-size:12pt;line-height:1.9><span style=color:#7a8092;font-size:9pt>{k+1:02d}</span>&nbsp; <b class=n>{x}</b></span>' for k,x in enumerate(c[7]))}</td><td style='text-align:right;width:14mm;font:700 11pt M'>{pos[i][3]}</td></tr>" for i,c in enumerate(C))}</table></div>"""
    box="<i style='display:inline-block;width:5.6mm;height:5.6mm;border:.3mm solid #9aa3bf;vertical-align:middle'></i>"
    G['log']="<div class=p><h2>풀이 기록표</h2><p class=lead>맞으면 ○, 답은 맞았지만 근거를 못 찾았으면 △, 틀리면 ×를 적습니다. △와 ×만 다시 풉니다.</p><table style='margin-top:8mm;font-size:9.5pt'>"+''.join(f"<tr style='border-top:.3mm solid #c9cfdf'><td style='width:35mm;font:900 11.5pt/1.5 M;vertical-align:top;padding-top:5mm'>{i+1}&nbsp; {c[0]}</td><td style='padding:3.6mm 0'>"+''.join(f"<span style='display:inline-block;width:27.5mm;padding:1.7mm 0'><span style='display:inline-block;width:7mm;color:#5b6172'>{k+1:02d}</span>{box} {box}</span>" for k in range(len(c[7])))+"</td></tr>" for i,c in enumerate(C))+"</table><p style='font-size:9pt;color:#6b7183;margin-top:5mm'>왼쪽 칸은 첫 번째, 오른쪽 칸은 두 번째 풀이입니다.</p></div>"
    G['note']="<div class=p><h2 style='font-size:17pt'>구문 노트</h2><p class=lead style='font-size:10pt'>해석이 막혔던 문장을 옮겨 적고, 주어와 동사를 표시해 다시 끊어 읽습니다.</p>"+"<div style='margin-top:7mm'>"+"<div style='height:10.6mm;border-bottom:.25mm solid #cfd4e2'></div>"*20+"</div></div>"
    keys=list(dict.fromkeys(x[1] for x in P if x[0]=='gen'))
    open(H+'/pages.html','w',encoding='utf-8').write(f"<!doctype html><html lang=ko><meta charset=utf-8><title>구독해 통합본</title><style>{ff}{CSS}</style><body>"+''.join(G[k] for k in keys)+'</body></html>');json.dump(keys,open(H+'/pages.json','w'))
def book(docs,P,pos,an):
    gen=fz.open(H+'/pages.pdf');keys=json.load(open(H+'/pages.json'));assert len(gen)==len(keys),(len(gen),keys)
    for p in docs[2]:   # 3주차의 '검수 필요' 표시를 지운다(2026-12-25 내용 대조함)
        for pill in [d['rect'] for d in p.get_drawings() if d.get('fill') and abs(d['fill'][0]-.984)<.004 and abs(d['fill'][2]-.894)<.004]:
            px=p.get_pixmap(clip=fz.Rect(pill.x0-4,pill.y0+4,pill.x0-2,pill.y0+6));p.add_redact_annot(pill+(-1,-1,1,1),fill=tuple(v/255 for v in px.pixel(0,0)))
        p.apply_redactions(images=0,graphics=1)
    for n in range(C[2][5][0]-1,C[2][5][1]):   # 3주차 원본의 굵게 뭉친 MEMO 줄을 다른 주차처럼 고르게 다시 긋는다
        p=docs[2][n];g=[d['rect'] for d in p.get_drawings() if d['rect'].width>450 and d['rect'].y0>250];box=max(r.y0 for r in g if r.height>40);y=max(r.y1 for r in g if r.height<2 and r.y1<box)
        assert not [w for w in p.get_text('words') if y+2<w[1]<box-2];p.draw_rect(fz.Rect(40,y-1.2,560,box-1),color=None,fill=(1,1,1))
        for k in (0,1,2):
            if y+k*21<box-14: p.draw_line((48.8,y+k*21),(547.5,y+k*21),color=(.90,.91,.93) if k else (.79,.80,.83),width=.75)
    B=fz.open();W,HT=595.28,841.89;fs={n:fz.Font(fontfile=f'{FONT}/{f}') for n,f in (('s','NotoSansKR-500.ttf'),('b','NotoSansKR-700.ttf'),('m','NotoSerifKR-900.ttf'))}
    def txt(p,x,y,t,f,s,c,al='l'):
        w=fs[f].text_length(t,s);tw=fz.TextWriter(p.rect,color=c);tw.append((x-(w if al=='r' else w/2 if al=='c' else 0),y),t,fs[f],s);tw.write_text(p)
    for no,x in enumerate(P,1):
        p=B.new_page(width=W,height=HT);ci=None
        if x[0]=='gen':
            p.show_pdf_page(p.rect,gen,keys.index(x[1]))
            if x[1] in('cover','back'): continue
            if x[1][:2]=='ch': ci=int(x[1][2:])
        elif x[0]=='src': ci=x[1];p.show_pdf_page(p.rect,docs[ci],x[2])
        else:
            ci=x[1];d=docs[ci];SK=x[3];ox=48-(56.5 if ci==0 else 48)*SK
            if no==pos[ci][3]:
                txt(p,48,TOP+22,f'{ci+1}  {C[ci][0]}','m',19,(.11,.13,.19));p.draw_line((48,TOP+36),(547,TOP+36),color=nv,width=1.2)
            for pn,a,b,y,rule in x[2]:
                if rule: p.draw_line((48,y-13),(462,y-13),color=(.82,.84,.89),width=.6)
                s=d[pn].rect;p.show_pdf_page(fz.Rect(ox,y,ox+s.width*SK,y+(b-a)*SK),d,pn,clip=fz.Rect(0,a,s.width,b))
            y0=TOP+52 if no==pos[ci][3] else TOP;txt(p,478,y0+8,'놓친 단서','b',7.5,nv)
            yy=y0+30
            while yy<BOT: p.draw_line((478,yy),(547,yy),color=(.84,.86,.91),width=.5);yy+=24
        odd=no%2==1;t='구.독.해 통합본' if ci is None else f'{ci+1}장  {C[ci][0]}'+('  정답과 해설' if x[0]=='ans' else '')
        txt(p,547 if odd else 48,812,str(no),'m',10.5,nv,'r' if odd else 'l');txt(p,547-24 if odd else 48+24,811.5,t,'s',7.5,gr,'r' if odd else 'l')
        if ci is not None:   # 책을 옆에서 봐도 장을 찾는 색 표시
            y=96+ci*62;p.draw_rect(fz.Rect(W-15 if odd else 0,y,W if odd else 15,y+46),color=None,fill=nv);txt(p,W-7.5 if odd else 7.5,y+27,str(ci+1),'m',10,(1,1,1),'c')
    toc=[[1,'이 책을 쓰는 법',2],[1,'차례',3],[1,'유형별 첫 단서',4]]
    for i,c in enumerate(C): toc+=[[1,f'{i+1}장 {c[0]}',pos[i][0]],[2,'유형 가이드',pos[i][1]],[2,'실전 문항',pos[i][2]]]
    toc+=[[1,'정답과 해설',an]]+[[2,f'{i+1}장 {c[0]}',pos[i][3]] for i,c in enumerate(C)];B.set_toc(toc)
    for no,x in enumerate(P,1):   # 차례의 쪽 번호를 누르면 이동
        if x[1]=='toc':
            for w in B[no-1].get_text('words'):
                if w[4].isdigit() and int(w[4])>4 and w[0]>400: B[no-1].insert_link({'kind':fz.LINK_GOTO,'from':fz.Rect(w[:4])+(-6,-6,6,6),'page':int(w[4])-1})
    B.set_metadata({'title':'구.독.해 통합본','author':'이재, 영어'});B.subset_fonts();B.save(H+'/book.pdf',garbage=4,deflate=True)
    # 펼침 표지(뒤표지+앞표지, A3 가로)
    S=fz.open();p=S.new_page(width=W*2,height=HT);p.show_pdf_page(fz.Rect(0,0,W,HT),gen,keys.index('back'));p.show_pdf_page(fz.Rect(W,0,W*2,HT),gen,0);S.save(H+'/cover-spread.pdf',garbage=4,deflate=True)
if __name__=='__main__':
    D=sources();assert len(D)==7;P,pos,an=plan(D);print(len(P),'쪽',pos,'해설',an,'문항',sum(len(c[7]) for c in C))
    html(P,pos,an) if sys.argv[1]=='pages' else book(D,P,pos,an)
