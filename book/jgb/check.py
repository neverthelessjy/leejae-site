# 넘침 검사 + 원본 대조. python check.py
import fitz,re,os,sys
from data import load
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__));d=fitz.open(H+'/book.pdf');mm=72/25.4;print(len(d),'쪽',os.path.getsize(H+'/book.pdf')//1024,'KB')
for i,p in enumerate(d,1):
    if i==1: continue
    B=[l for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) if ''.join(s['text'] for s in l['spans']).strip()]
    body=[l for l in B if l['bbox'][3]<283*mm] ; low=max(l['bbox'][3] for l in body)/mm if body else 0
    far=[l for l in B if l['bbox'][3]>=288*mm];rt=[l for l in B if l['bbox'][2]>194.5*mm and l['spans'][0]['size']<200]
    nm=[l for l in B if 279.5*mm<l['bbox'][3]<283*mm]
    if low>280 or far or rt: print('넘침',i,round(low,1),len(far),[''.join(s['text'] for s in l['spans'])[:40] for l in (rt+far+nm)[:3]])
# 책에 실린 문항을 원본 PDF와 글자 단위로 대조한다. 일부러 고친 곳만 나와야 한다.
import difflib
D=r"C:/Users/nevertheless/내 드라이브(neverthelessjy@gmail.com)/16.교재작업/정공법/"
CH=[(1,3,8),(1,14,20),(1,28,37),(1,41,46),(2,6,13),(2,18,25),(2,29,34)]
S={k:fitz.open(D+f"정공법 Season {k}.pdf") for k in (1,2)}
N=lambda s:re.sub(r'[^A-Za-z0-9①-⑤\[/]','',s)
Q=load();book=''.join(N(p.get_text()) for p in d);tot=0
for c,(s,a,b) in enumerate(CH,1):
    raw=''.join(S[s][i].get_text() for i in range(a-1,b));raw=N(re.sub(r'<([^<>]*/[^<>]*)>',r'[\1]',raw))
    for n,t in Q[c].items():
        if (c,n)==(5,17): print('새로 쓴 문항',c,n,N(t) in book);continue
        t=re.sub(r'\s\*(coel|get).*$','',t);k=N(t)
        if k not in book: print('책에 없음',c,n)
        if k in raw: tot+=1;continue
        h=k[:14];i=raw.find(h) if h in raw else raw.find(k[-14:])-len(k)+14
        w=raw[max(i,0):max(i,0)+len(k)+6]
        o=[(w[x1:x2],k[y1:y2]) for op,x1,x2,y1,y2 in difflib.SequenceMatcher(None,w,k,False).get_opcodes() if op!='equal']
        print('원본과 다름',c,n,o)
print('원본과 똑같은 문항',tot,'/',sum(map(len,Q.values())))
