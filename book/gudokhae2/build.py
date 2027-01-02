# 구독해 Lv.2 강별 교재. python build.py week01 → week01/book.html → promo/render.ps1 book/gudokhae2/week01/book.html pdf → python check.py week01
# 정답을 직접 푼 강(2강부터)은 '검수 필요' 표시가 붙는다. 검수가 끝나면 build.py week02 final로 뺀다.
# 지문·선지·해석은 드라이브 원본 PDF에서 바로 뽑고, 직접 쓴 글은 weekNN/data.py에 둔다(저장소에 올리지 않음).
import sys,os,re,importlib.util
import pymupdf as fz
H=os.path.dirname(os.path.abspath(__file__))
DRV=os.path.expanduser('~')+'/내 드라이브(neverthelessjy@gmail.com)/16.교재작업/구독해/구독해 Lv.2'
C='①②③④⑤'
def load(wk):
    s=importlib.util.spec_from_file_location('data',f'{H}/{wk}/data.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def cl(t):   # 줄바꿈 잇기: 원본은 낱말 사이에서 끊긴 줄 끝에만 빈칸이 있다
    t=re.sub('[\x00-\x08\u200c]','',t).replace('\n','').replace('\xa0',' ');t=re.sub(r'\s+',' ',t).strip()
    t=re.sub(r"(?<=\w)'(?=\w)",'’',t);return re.sub(r' ?[―—] ?',' — ',t) if re.search('[a-z]{3}',t) and not re.search('[가-힣]',t) else t
def opts(t): return [cl(x) for x in re.split('[①-⑤]',t)[1:]]
def tests(d,D):
    out=[]
    if hasattr(D,'TYP'):   # 출처 표시가 없는 원본(2강): 발문으로 나누고 선지는 한 줄에 하나
        for n in D.TESTS:
            for b in d[n-1].get_text().split(f'다음 글의 {RO(D.TYP)} 가장 적절한 것은?')[1:]:
                i=b.index('①');p,_,note=b[:i].partition('\n*');no=len(out)+1
                out.append(dict(src='고난도' if no in D.HARD else '',typ=D.TYP,p=cl(p),note='*'+cl(note) if note else '',op=[cl(x) for x in re.findall(r'[①-⑤](.*)',b[i:])]))
        return out
    for n in D.TESTS:
        t=d[n-1].get_text()
        for y,m,num,typ,body in re.findall(r'(20\d\d)_(\d+)월_고2_\S+_(\d+)\n\d\. 다음 글의 (요지|주제)로 가장 적절한 것은\?\d\)\n(.*?)(?=20\d\d_\d+월_고2|\Z)',t,re.S):
            i=body.index('①');p=body[:i];note=''
            k=re.search(r'^\*.*',p,re.S|re.M)
            if k: note=cl(k[0]);p=p[:k.start()]
            out.append(dict(src=f'{y}년 {m}월 고2 학평 {num}번',typ=typ,p=cl(p),note=note,op=opts(body[i:])))
    return out
def keys(d,D):
    if not hasattr(D,'KEYS'): return [(k['ans'],k['ko']) for k in D.KEY]   # 원본에 정답이 없으면 원고에서
    out=[]
    for n in D.KEYS: out+=[(a,cl(k)) for a,k in re.findall(r'^\d\) ([①-⑤])\n\[해석\] (.*?)(?=\[어휘|^\d\) [①-⑤]|\Z)',d[n-1].get_text(),re.S|re.M)]
    return out
NOTE={}
def it(t,D):   # 원본의 기울임
    for w in getattr(D,'ITAL',['hyperbolic discounting']): t=t.replace(w,f'<em>{w}</em>' if hasattr(D,'ITAL') else f'<i>{w}</i>')
    return t
RO=lambda w:w+('으로' if (ord(w[-1])-44032)%28 not in(0,8) else '로')
def ex(d,n,start,end,m=0):   # 가이드 쪽 지문·선지
    t=d[n-1].get_text();t=t[max(0,t.find('기출문제')):] if m<0 else t;i=[x.end() for x in re.finditer(re.escape(start),t)][max(m,0)];t=t[i:];j=t.index('①');o=t[j:]
    a,_,note=t[:j].partition('\n*');NOTE[cl(a)]='*'+cl(note) if note else ''
    return cl(a),opts(o[:re.search(end,o).start()])
CSS='''@page{size:210mm 297mm;margin:17.2mm}*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;font-family:K,P,N,sans-serif;color:#1d2028;word-break:keep-all;font-size:10pt;line-height:1.7}
.p{break-before:page;height:262mm;display:flex;flex-direction:column}.p.first{break-before:auto}.s{font-family:E,N,serif}.n{color:#2b3f8f}
.hd{display:flex;align-items:center;border-bottom:.8pt solid #1d2028;padding-bottom:7pt;gap:9pt}.hd .no{font:700 24pt/1 E;color:#2b3f8f}.hd h2{font:800 16pt/1.2 P;margin:0}.hd .r{margin-left:auto;font-size:9.5pt;color:#5b6070;align-self:flex-end}
.pill{border:.9pt solid #2b3f8f;color:#2b3f8f;border-radius:20pt;font:700 9.5pt/1 P;padding:4.5pt 9pt}
.lab{font:700 8pt/1.3 P;letter-spacing:.08em;color:#2b3f8f}.ask{font:700 12.2pt/1.5 P;margin:10pt 0 6pt}
.tx{font-family:E,serif;text-align:justify;hyphens:none}.big{font-size:11.2pt;line-height:1.87}.mid{font-size:10.4pt;line-height:1.68}
.fn{text-align:right;font-size:9pt;color:#5b6070;margin-top:3pt}.op{margin-top:8pt;font-size:10.6pt;line-height:1.68}.op div{display:flex;gap:6pt}.op i{font-style:normal;font-family:N;font-weight:400}.op.e{font-family:E,N,serif;font-size:11.2pt}
.lead{font-size:10pt;color:#3a3f4c;margin:8pt 0}
table{border-collapse:collapse;width:100%}.kt td{padding:4.3pt 8pt;border-bottom:.6pt solid #d8dae0;font-size:9.8pt;line-height:1.5}.kt td:first-child{width:62pt;padding-left:0}.kt b{display:block;background:#2b3f8f;color:#fff;border-radius:2pt;text-align:center;font-size:9pt;line-height:1.35;padding:2.5pt 0}.kt td:last-child{text-align:right;color:#2b3f8f;font-family:E,P;font-weight:600;padding-right:0}
.tip{background:#f5f5f2;border-radius:3pt;padding:5.5pt 9pt;font-size:9.4pt;color:#3a3f4c;margin-top:8pt;line-height:1.55}.tip b{color:#2b3f8f;margin-right:6pt}
.wu{background:#eef0f6;border-radius:3pt;padding:8pt 11pt;margin-top:9pt;font-size:9.8pt;line-height:1.6}.wu .s{font-size:10.2pt}
.ck{display:inline-block;width:9pt;height:9pt;border:.9pt solid #2b3f8f;background:#fff;vertical-align:-1pt;margin-right:5pt}
.q{display:flex;gap:9pt;font-size:9.8pt;line-height:1.75;margin-top:7pt}.q>b{color:#2b3f8f}.q>div{flex:1}.q u{display:inline-block;width:78pt;border-bottom:.8pt solid #1d2028;text-decoration:none;height:11pt;vertical-align:-1pt}.wl{border-bottom:.8pt solid #9aa0ae;height:18pt}
.pat{background:#eef0f6;border-left:3.2pt solid #2b3f8f;border-radius:2pt;padding:11pt 14pt;margin-top:12pt}.pat b{display:block;font:800 15pt/1.4 P;margin-top:2pt}.pat span{font:700 9pt P;color:#2b3f8f}
.pt{background:#eef0f6;border-radius:3pt;padding:9pt 12pt;margin-top:11pt;font-size:9.8pt;line-height:1.7}.ko{font-size:9.2pt;line-height:1.75;color:#4a4f5c;text-align:justify;margin:2pt 0 9pt}hr{border:0;border-top:.6pt solid #d8dae0;margin:12pt 0;width:100%}
.chip{display:inline-block;background:#2b3f8f;color:#fff;border-radius:2.5pt;font:700 10pt/1 N;padding:3.5pt 9pt 4pt}
.memo{margin-top:12pt;flex:1}.ln{border-bottom:.7pt solid #d8dae0;height:20pt}.ln.f{height:3pt;border-color:#b9bdc8}
.voc{background:#f5f5f2;border-radius:3pt;padding:8pt 10pt;font-size:8.2pt;line-height:1.72;color:#5b6070}.voc span{display:inline-block;margin-right:10pt}.voc b{color:#1d2028;font-weight:700}
.an{display:grid;grid-template-columns:46pt 1fr;break-inside:avoid;padding:13pt 0;border-top:.6pt solid #d8dae0}.an>div:first-child b{display:block;font:700 17pt/1.1 E;margin-bottom:5pt}.an p{margin:2pt 0 7pt;font-size:9.7pt;line-height:1.72;text-align:justify;color:#2a2e39}.an p.o{font-size:9.1pt;color:#4a4f5c;margin-bottom:0}.an p:last-child{margin-bottom:0}
.ak{display:grid;grid-template-columns:repeat(6,1fr);border:.9pt solid #1d2028;border-radius:4pt;margin:12pt 0 3pt}.ak div{display:flex;justify-content:space-between;padding:6.5pt 10pt;border-right:.6pt solid #d8dae0;font:600 10pt/1.4 E}.ak div:nth-child(6n){border-right:0}.ak div:nth-child(n+7){border-top:.6pt solid #d8dae0}.ak i{font:700 11.5pt/1.2 N;color:#2b3f8f}'''
def face():
    f="@font-face{font-family:K;src:url('../../../promo/assets/fonts/NotoSansKR-400.ttf');unicode-range:U+2460-2473}"+''.join(f"@font-face{{font-family:N;font-weight:{w};src:url('../../../promo/assets/fonts/NotoSansKR-{w}.ttf')}}" for w in (400,700))
    f+=''.join(f"@font-face{{font-family:P;font-weight:{w};src:url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/web/static/woff2/Pretendard-{n}.woff2')}}" for w,n in ((400,'Regular'),(700,'Bold'),(800,'ExtraBold')))
    return f+''.join(f"@font-face{{font-family:E;font-weight:{w};src:url('https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/files/source-serif-4-latin-{w}-normal.woff2')}}" for w in (400,600,700))
CHK="<span class=pill style='align-self:center'>검수 필요</span>"
EM="@font-face{font-family:E;font-weight:400;font-style:italic;src:url('https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/files/source-serif-4-latin-400-italic.woff2')}"
def op(o):
    e=not re.search('[가-힣]',o[0]);return f"<div class='op{' e' if e else ''}'>"+''.join(f'<div><i>{C[i]}</i><span>{x}</span></div>' for i,x in enumerate(o))+'</div>'
def an(no,a,ko,why,trap,o,chk=''):
    s=lambda l,t,c='':f"<div class=lab>{l}</div><p{c}>{t}</p>" if t else ''
    return f"<div class=an><div><b>{no}</b><span class=chip>{a}</span></div><div>{s('확인',chk)}{s('해석',ko)}{s('풀이',why)}{s('오답 함정',trap)}{s('선택지 해석',o,' class=o')}</div></div>"
def content(wk):
    D=load(wk);d=fz.open(f'{DRV}/{D.SRC}');T=tests(d,D);K=keys(d,D);assert len(T)==len(K)==len(D.KEY),(len(T),len(K),len(D.KEY))
    for n,x,y in D.FIX:   # 원본 해석을 고친 곳
        k=K[n-1];assert k[1].count(x)==1,(n,x,k[1].count(x));K[n-1]=(k[0],k[1].replace(x,y))
    G=[ex(d,g['page'],'가장 적절한 것은?',r'Q1|UNIT|\Z') for g in D.GUIDES]
    P=[]
    for q in D.PATTERNS:
        a=ex(d,q['page'],'고르시오.' if '고르시오' in q['ask'] else '가장 적절한 것은?',r'해석',0 if '고르시오' in q['ask'] else 1)
        b=ex(d,q['page'],'가장 적절한 것은?',r'요지나 주장은|자주 출제되는 오답',-1)
        t=d[q['page']-1].get_text();ko=cl(re.search(r'\n해석\n(.*?)\n(?:해설|정답)\n',t,re.S)[1]);P.append((a,b,ko))
    return D,T,K,G,P
def build(wk,final=False):
    D,T,K,G,P=content(wk);h=[];ng=len(G)+2*len(P);g=0
    toc=''.join(f"<tr><td class='s n' style='width:66pt;font-weight:700;padding:6pt 0'>{a}</td><td><b>{b}</b><span style='color:#5b6070'>{' — '+c if c else ''}</span></td></tr>" for a,b,c in D.TOC)
    h.append(f"<div class='p first'><div style='margin-top:58mm;width:38pt;height:4pt;background:#2b3f8f'></div><div style='font:700 13pt/1 P;margin-top:16pt' class=n>구독해 Lv.2 · {D.NO}강</div><div style='font:700 45pt/1.13 E;letter-spacing:-.01em;margin-top:14pt'>Logical<br>Thinking <span class=n>3.0</span></div><div style='font-size:13.5pt;margin-top:14pt;color:#3a3f4c'>{D.RANGE}</div><div style='margin-top:auto;margin-bottom:22mm;border-top:.9pt solid #1d2028;padding-top:11pt'><div class=lab style='color:#5b6070'>TABLE OF CONTENTS</div><table style='margin-top:4pt;font-size:10.8pt'>{toc}</table></div></div>")
    h.append(f"<div class=p><div class='s n' style='margin-top:62mm;font-weight:700;font-size:14pt'>1st STEP</div><div style='font:800 42pt/1.3 P;letter-spacing:-.02em'>{D.NAME}</div><div style='font-size:12pt;color:#5b6070'>{D.SUB}</div><div style='display:flex;gap:10pt;margin-top:24pt'>"+''.join(f"<div style='flex:1;background:#eef0f6;border-radius:4pt;padding:16pt 15pt'><div class='s n' style='font-weight:700;font-size:16pt'>0{i+1}</div><div style='font:700 13.5pt/1.7 P'>{a}</div><div style='font-size:10.2pt;color:#3a3f4c'>{b}</div></div>" for i,(a,b) in enumerate(D.CARDS))+"</div></div>")
    head=lambda n,t:f"<div class=hd><span class=no>{n}</span><h2>{t}</h2><span class=r>{D.NAME} 가이드 {n} / {ng}</span></div>"
    for q,(p,o) in zip(D.GUIDES,G):
        g+=1;w=q['warm']
        h.append(f"<div class=p>{head(g,q['title'])}<div class=lead>{q['lead']}</div><table class=kt>"+''.join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a,b,c in q['rows'])+f"</table><div class=tip><b>{q.get('tl','오답 주의')}</b>{q['tip']}</div><div class=wu><span class=lab>WARM UP</span> &nbsp;<b>{w[0]}</b><div class=s>{q['wp']+'<br>' if 'wp' in q else ''}"+'<br>'.join(f"<span style='font-family:N'>{C[i]}</span> {x}" for i,x in enumerate(w[1]))+(''.join(f"{'<br>' if i==0 else ' &emsp;&emsp; '}<span class=ck></span>{x}" for i,x in enumerate(w[2])))+f"</div></div><div class=ask>{q['ask']}</div><div class='tx mid'>{it(p,D)}</div>{f'<div class=fn>{NOTE[p]}</div>' if NOTE[p] else ''}{op([it(x,D) for x in o])}<div style='margin-top:auto'>"+''.join(f"<div class=q><b>Q{i+1}</b><div>{x}{'' if '<u>' in x else '<div class=wl></div>'}</div></div>" for i,x in enumerate(q['qs']))+"</div></div>")
    for i,(q,((a,ao),(b,bo),ko)) in enumerate(zip(D.PATTERNS,P)):
        g+=1
        for u in q['ul']: assert u in a,u;a=a.replace(u,f"<span style='text-decoration:underline;text-decoration-color:#2b3f8f;text-underline-offset:3pt'>{u}</span>")
        bl=''.join(f"<div>· {x}</div>" for x in q['bullets'])
        h.append(f"<div class=p>{head(g,f'불변의 패턴 {i+1}')}<div class=pat><span>패턴 빈출도 {q['star']}</span><b>{q['title']}</b></div><div class=lead style='margin-top:12pt'>{q['lead']}{bl}</div><div class=lab style='margin-top:10pt'>패턴 맛보기</div><div class=ask style='margin-top:4pt'>{q['ask']}</div><div class='tx big'>{a}</div>{op(ao)}<hr style='margin-top:auto'><div class=lab>해석</div><div class=ko>{ko}</div><div class=lab>해설</div><div class=ko>{q['why']}</div><div><span class=lab>정답</span> &nbsp;<span class=chip>②</span></div></div>")
        g+=1
        h.append(f"<div class=p>{head(g,f'기출 example · 패턴 {i+1}')}<div style='display:flex;align-items:baseline'><div class=ask>{q['exask']}</div><span style='margin-left:auto;font-size:9pt;color:#5b6070'>{q['src']}</span></div><div class='tx big'>{b}</div>{op(bo)}<div class=pt><div class=lab>유형해결 POINT</div>{q['point']}</div><hr style='margin-top:auto'><div class=lab>해석</div><div class=ko>{q['ko']}</div><div><span class=lab>정답</span> &nbsp;<span class=chip>{q['ans']}</span></div></div>")
    for i,(t,k) in enumerate(zip(T,D.KEY)):
        v=''.join(f"<span><b>{a}</b> {b}</span> " for a,b in (x.split('=') for x in k['voc'].split(';')))
        p=it(t['p'],D)
        h.append(f"<div class=p><div class=hd><span class=no>{i+1:02d}</span><span class=pill>{t['typ']}</span><span class=r>{t['src']}</span></div><div class=ask>다음 글의 {RO(t['typ'])} 가장 적절한 것은?</div><div class='tx big'>{p}</div>{f'<div class=fn>'+t['note'].replace(' **',' &nbsp;**')+'</div>' if t['note'] else ''}{op(t['op'])}<div class=memo><div class=lab>MEMO</div><div class='ln f'></div><div class=ln></div><div class=ln></div></div><div class=voc><div class=lab>WORDS &amp; EXPRESSIONS</div>{v}</div></div>")
    ak=''.join(f"<div>{i+1:02d}<i>{a}</i></div>" for i,(a,_) in enumerate(K))
    h.append(f"<div style='break-before:page'><div class=hd style='border-bottom-width:1pt'><h2 style='font-size:22pt'>정답과 해석</h2>{CHK if hasattr(D,'TYP') and not final else ''}<span class='r s n' style='font-weight:600;font-size:11.5pt'>Answer Key</span></div><div class=ak{'' if len(T)>5 else f' style="grid-template-columns:repeat({len(T)},1fr)"'}>{ak}</div>"+''.join(an(f'{i+1:02d}',a,ko,k['why'],k['trap'],k['op']) for i,((a,ko),k) in enumerate(zip(K,D.KEY)))+"</div>")
    h.append(f"<div style='break-before:page'><div class=hd style='border-bottom-width:1pt'><h2 style='font-size:18pt'>가이드 정답과 해석</h2><span class='r'>해결 전략 1–{len(G)}</span></div>"+''.join(an(f'G{i+1}',k['ans'],k['ko'],k['why'],k['trap'],k['op'],k['chk']) for i,k in enumerate(D.GKEY))+"</div>")
    open(f'{H}/{wk}/book.html','w',encoding='utf-8').write(f"<!doctype html><html lang=ko><meta charset=utf-8><title>{D.OUT}</title><style>{face()}{EM if hasattr(D,'ITAL') else ''}{CSS}</style><body>{''.join(h)}</body></html>")
    print(len(T),'문항',len(h)-2,'쪽 + 정답')
if __name__=='__main__': build(sys.argv[1],'final' in sys.argv)
