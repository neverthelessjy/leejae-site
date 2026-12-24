# 완성본을 원본과 대조한다. python check.py week01 (book.pdf를 만든 뒤)
import sys,re,pymupdf as fz,build as B
wk=sys.argv[1];D,T,K,G,P=B.content(wk);s=fz.open(f'{B.DRV}/{D.SRC}');b=fz.open(f'{B.H}/{wk}/book.pdf')
N=lambda t:re.sub(r"[^0-9A-Za-z가-힣①-⑤$%]",'',t)
pg=[N(p.get_text()) for p in b];al=''.join(pg);bad=0
for i,p in enumerate(s):   # 원본의 모든 줄이 완성본에 있는지(머리글과 새로 쓴 개념 설명만 남아야 한다)
    m=[l.strip() for l in p.get_text().split('\n') if len(N(l))>3 and N(l) not in al]
    if m: print(f'원본 {i+1}쪽에서 빠진 줄:',m)
q0=2+len(G)+2*len(P)
for i,(t,k) in enumerate(zip(T,K)):   # 문항 쪽: 지문·선지가 제 쪽에, 정답이 정답표에
    if any(N(x) not in pg[q0+i] for x in [t['p']]+t['op']) or len(t['op'])!=5: print('!! 문항',i+1);bad+=1
    if f'{i+1:02d}{k[0]}' not in pg[q0+len(T)]: print('!! 정답표',i+1);bad+=1
    if N(k[1]) not in ''.join(pg[q0+len(T):]): print('  해석이 쪽을 넘거나 빠짐',i+1)
    for v in D.KEY[i]['voc'].split(';'):   # 단어장의 낱말이 지문에 있는지(활용형은 앞 네 글자로 본다)
        w=[x for x in re.findall('[A-Za-z]+',v.split('=')[0]) if len(x)>2 and x not in('ing','upon')]
        if any(x[:4].lower() not in t['p'].lower()+t['note'] for x in w): print('  단어 확인',i+1,v)
    if not re.search(re.escape(k[0])+r"(?: ‘[^’]*’)?(이다|가 정답)",D.KEY[i]['why']): print('!! 풀이의 정답 번호',i+1);bad+=1
    if k[0] in D.KEY[i]['trap']: print('!! 정답이 오답 함정에',i+1);bad+=1
for i,p in enumerate(b):
    y=max(x[3] for x in p.get_text('blocks'))
    if y>793: print('!! 넘침',i+1,y);bad+=1
    for f in p.get_fonts():
        if f[2]=='Type3': print('!! Type3',i+1)
print(len(b),'쪽,',len(T),'문항,','문제 없음' if not bad else f'문제 {bad}건')
