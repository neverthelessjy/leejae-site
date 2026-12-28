import fitz,re,sys
from collections import Counter
sys.path.insert(0,'book/secret/week01'); sys.dont_write_bytecode=True
from data import UNITS
n=lambda s:re.sub(r"[^A-Za-z0-9가-힣]","",re.sub(r"<[^>]+>","",s))
d=fitz.open("C:/Users/nevertheless/내 드라이브(neverthelessjy@gmail.com)/16.교재작업/Secret 문법과 서술형/Secret 문서 기본편/Secret 문법과 서술형 1주차.pdf")
src=n("".join(p.get_text() for p in d)); src=re.sub(r"Rank[\d]+","",src)
o=fitz.open('book/secret/week01/secret.pdf'); out=n("".join(p.get_text() for p in o))
bad=0; W=lambda s:Counter(re.findall(r"[a-z0-9]+",re.sub(r"<[^>]+>|\(.*?\)","",s).replace('__','').lower()))
for u in UNITS:
    for k in('warm','t1','t2'):
        for i,t in enumerate(u[k],1):
            for q in [t[0]]+([t[1]]+re.split(r"___|\|",t[2]) if k=='t2' else []):
                if n(q) not in src: bad+=1; print('원본과 다름',u['no'],k,i,q[:90])
                if n(q) not in out: bad+=1; print('PDF에 없음',u['no'],k,i,q[:90])
            if k=='t2': print(u['no'],i,'추가',dict(W(t[6])-W(t[1])),'미사용',dict(W(t[1])-W(t[6])))
    for f in ('t1','t2'):
        for t in u[f]:
            for q in t[4 if f=='t1' else 6:]:
                if n(q) not in out: bad+=1; print('해설 빠짐',q[:60])
print('문제',bad,'쪽',len(o))
for i,p in enumerate(o):
    for b in p.get_text('blocks'):
        if b[3]>790 and '주차 일치' not in b[4] and not b[4].strip().isdigit() or b[2]>546: print('넘침?',i+1,[round(x) for x in b[:4]],b[4][:50])
