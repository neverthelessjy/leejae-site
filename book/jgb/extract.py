# 원본 두 권에서 문항을 밑줄까지 뽑아 q.txt 로 쓴다. 밑줄은 {..} 로 표시한다.
import fitz,re,sys,os
D=r"C:/Users/nevertheless/내 드라이브(neverthelessjy@gmail.com)/16.교재작업/정공법/"
H=os.path.dirname(os.path.abspath(__file__));sys.stdout.reconfigure(encoding='utf-8')
CH=[(1,3,8),(1,14,20),(1,28,37),(1,41,46),(2,6,13),(2,18,25),(2,29,34)]
docs={1:fitz.open(D+"정공법 Season 1.pdf"),2:fitz.open(D+"정공법 Season 2.pdf")}
def lines(p):
    hs=[]
    for d in p.get_drawings():
        r=d['rect']
        if r.height<1.6 and 3<r.width<400: hs.append(r)
    out=[]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            cs=[(c['c'],c['bbox'],s['size']) for s in l['spans'] for c in s['chars']]
            if not cs: continue
            t='';on=False
            for c,bb,sz in cs:
                mx=(bb[0]+bb[2])/2
                u=any(r.x0-.3<=mx<=r.x1+.3 and bb[1]+(bb[3]-bb[1])*.6<r.y0<bb[3]+3 for r in hs)
                if u!=on: t+='{' if u else '}';on=u
                t+=c
            out.append((round(cs[0][1][3]),cs[0][1][0],t+('}' if on else '')))
    out.sort(key=lambda x:(x[0],x[1]));m=[]
    for y,x,t in out:
        if m and abs(m[-1][0]-y)<4: m[-1][1]+=' '+t
        else: m.append([y,t])
    return [t for y,t in m]
o=''
for n,(s,a,b) in enumerate(CH,1):
    L=[]
    for i in range(a-1,b):
        L+=lines(docs[s][i])
    t='\n'.join(L)
    t=re.sub(r'^\s*(예비고1|\d+\s*예비고1|- \d+ -.*|[123][장강]\..*|준동사 .*난이도.*|접속사, 관계사, 의문사.*|대명사\s*)$','',t,flags=re.M)
    qs=re.split(r'^\s*(\d{1,2})\.(?=\s)',t,flags=re.M);o+=f'### {n}\n'
    for k in range(1,len(qs),2):
        x=re.sub(r'^\s*\d+\)','',qs[k+1]);x=re.sub(r'\n\s*\d{1,2}\s*$','',x);x=re.sub(r'\s+',' ',x).strip()
        x=re.sub(r'\}\s*\{',' ',x) if '} {' in x and not re.search(r'[①-⑤]',x) else x
        o+=f'{qs[k]}| {x}\n'
open(H+'/q.txt','w',encoding='utf-8').write(o);print(o)
