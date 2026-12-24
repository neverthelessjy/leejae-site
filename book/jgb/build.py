# 정공법 통합본 전체 조판. python build.py -> book.html -> promo/render.ps1 book/jgb/book.html pdf
# 문항·정답(data.py, q.txt, a1~a7.txt), 개념(concept.py)은 드라이브 제작파일에 있다.
import re,os,math
from PIL import ImageFont
import cover
from sample import eq,CH,qt,out as S
from concept import C
from data import load,answers
H=os.path.dirname(os.path.abspath(__file__));Q,A=load(),answers()
C[2][2]=re.sub(r'<div class="(rh|fo)">.*?</div>|</?section[^>]*>','',S[6])
QUO=[('If you don’t know the guy on the other side of the world, love him anyway because he’s just like you. He has the same dreams, the same hopes and fears. It’s one world, pal. We’re all neighbors.','Frank Sinatra'),
('He who rejects change is the architect of decay. The only human institution which rejects progress is the cemetery.','Harold Wilson'),('If there is effort, there is always accomplishment.','Jigoro Kano'),
('Because things are the way they are, things will not stay the way they are.','Bertolt Brecht'),('어떤 대스타도 모두 시작은 아마추어였다.',''),('포기하지 않는 사람만이 갈 수 있는 미래가 있다.',''),('꿈은 그냥 어쩌다 이루어지는 게 아니다.','')]
T=['문장<br>전체 보기','준동사','접속사<br>관계사<br>의문사','대명사','형용사<br>부사<br>비교','조동사<br>대동사<br>가정법','병렬<br>강조<br>도치']
TXT=['접속사가 하나 있으면 문장은 두 개, 동사도 두 개입니다. 문장이 길어 보여도 동사와 접속사의 수만 세면 빠진 동사와 남는 동사가 드러납니다.',
'준동사는 동사의 성질을 지녔지만 문장의 동사는 아닙니다. 준동사 자리라는 것을 확인했다면, 꾸밈을 받는 명사나 주어가 그 동작을 하는 쪽인지 당하는 쪽인지 따집니다.',
'앞에 선행사가 있는지, 뒤에 오는 문장이 완전한지 두 가지만 확인합니다. 이 두 가지로 that과 what, 관계대명사와 관계부사, 접속사와 전치사가 갈립니다.',
'대명사는 무엇을 받는지 찾으면 풀립니다. 받는 명사가 단수인지 복수인지, 주어와 목적어가 같은 대상인지 차례로 확인합니다.',
'보어 자리에는 형용사가, 동사를 꾸미는 자리에는 부사가 옵니다. 문장의 형식부터 파악하면 어느 자리인지 알 수 있습니다.',
'If절과 주절의 시제를 짝으로 맞춥니다. 조동사는 지금의 일인지 지난 일인지 먼저 가리고, 대동사는 앞에 나온 동사가 무엇인지 찾습니다.',
'and, or, but이나 비교로 이어지는 두 말은 형태가 같아야 합니다. 무엇과 무엇이 짝인지는 반드시 해석해서 찾습니다.']
TOP=[None,['to부정사, 동명사, 분사','to + R과 to + -ing','동사원형이 오는 자리','5형식 목적보어','능동과 수동','뜻이 달라지는 동사'],['명사절, 형용사절, 부사절','접속사와 전치사','that의 쓰임','관계대명사와 관계부사','that과 what','완전한 문장, 불완전한 문장'],['one과 it','단수와 복수','that과 those','재귀대명사','이어동사와 대명사','부정대명사'],['명사 수식과 보어','2형식, 5형식 동사','수동태 뒤의 형용사와 부사','수량 형용사','many와 much','비교'],['추측의 조동사','조동사 + have + p.p.','need, dare','대동사','가정법','I wish, as if, It is time'],['등위접속사와 상관접속사','비교 대상의 병렬','수 일치','강조 구문','도치']]
b='<s></s>';w='<s class="w"></s>';g='<span class="gap"></span>'
CK=[f'동사 {b} = 접속사 {b} + 1',f'문장의 동사 {w}{g}하는 쪽 {b} 당하는 쪽 {b}',f'선행사 있음 {b} 없음 {b}{g}뒤 문장 완전 {b} 불완전 {b}',f'받는 말 {w}{g}단수 {b} 복수 {b}',f'꾸미거나 설명하는 말 {w}{g}보어 자리 {b} 수식 {b}',f'근거가 되는 동사나 때 {w}',f'짝이 되는 말 {w}']
def F(n,s): return ImageFont.truetype(n,int(s*20))
NK=lambda x,s:F(f'{H}/../../promo/assets/fonts/NotoSansKR-{x}.ttf',s);CB=lambda s,x='':F(f'C:/Windows/Fonts/cambria{x or ".ttc"}',s)
def nl(t,f,mm):   # 낱말 단위로 줄을 바꿨을 때의 줄 수
    n,x=1,0;W=mm/25.4*72*20;sp=f.getlength(' ')
    for a in t.split():
        l=f.getlength(a)
        if x and x+sp+l>W: n+=1;x=l
        else: x+=(sp if x else 0)+l
    return n
f1,f2=CB(11.6),NK(500,8.6);f3=NK(700,8.6);f4=CB(9.8,'b.ttf');f5=CB(8.6,'b.ttf')
def qtx(c,n):
    t=Q[c][n];m=re.search(r'\s(\*(?:coel|get).*)$',t);return (t[:m.start()],m[1]) if m else (t,'')
def qh(c,n):
    a,s=qtx(c,n);return 2.8+9.7+nl(re.sub(r'[{}]','',a),f1,163)*7.05+(4.3 if s else 0)
def split(hs,cap):   # 가장 적은 쪽 수로, 가장 찬 쪽이 덜 차게 나눈다
    n=len(hs);ps=[0]
    for h in hs: ps.append(ps[-1]+h)
    best=[(0,0,[])]+[None]*n
    for j in range(1,n+1):
        for i in range(j):
            h=ps[j]-ps[i]
            if h<=cap and best[i]:
                k=(best[i][0]+1,best[i][1]+(cap-h)**2,best[i][2]+[(i+1,j)])
                if best[j] is None or k[:2]<best[j][:2]: best[j]=k
    return best[n][2]
out=[]
def pg(cls,body,head=None):
    n=len(out)+1
    h='' if head is None else '<div class="rh"><b>%s</b>%s<span>%s</span></div>'%head
    f='' if head is None else '<div class="fo"><b>%d</b><span>정공법 통합본</span></div>'%n
    out.append('<section class="pg %s %s">%s%s%s</section>'%(cls,'odd' if n%2 else '',h,body,f));return n
FULL={(1,0)}   # 필기 칸을 넣을 자리가 없는 개념 쪽
def wrong(): pg('in wn','<h2>오답 정리</h2><table class="tb"><tr><td style="width:22mm">문항 번호</td><td style="width:62mm">놓친 공식</td><td>다시 풀 때 볼 곳</td></tr>'+'<tr><td></td><td></td><td></td></tr>'*16+'</table>',('정리','다시 풀 문항','복습'))
def ah(a):
    r,x,t,v=a;return 4.94+(nl(r,f4,68)-1)*4.84+(nl(x,f2,83)+nl(t,f2,83)+(nl(v,f3,83) if v else 0))*4.43+.5*(3 if v else 2)+2.1
def ans(c):
    n=len(Q[c]);t=CH[c-1][0];p0=len(out)+1
    kh=sum(1.3+1.5+3.2+max(nl(A[c][k][0],f5,21) for k in range(r,min(r+7,n+1)))*4.1 for r in range(1,n+1,7))
    key='<h2>%d장 정답</h2><div class="key">'%c+''.join(f'<p><b>{i}</b>{A[c][i][0]}</p>' for i in range(1,n+1))+'</div>'
    cap=246;room=cap-8.5-2.5-4-kh;cols=[];cur=[];h=0;lim=room
    for i in range(1,n+1):
        x=ah(A[c][i])
        if h+x>lim-2:
            cols.append(cur);cur=[];h=0;lim=room if len(cols)<2 else cap
        r,e,k,v=A[c][i];h+=x
        cur.append(f'<div><h4>{i}<span>{r}</span></h4><p>{e}</p><p class="t">{k}</p>{"<p><b>"+v+"</b></p>" if v else ""}</div>')
    cols.append(cur)
    if len(cols)%2: cols.append([])
    for j in range(0,len(cols),2):
        pg('in',(key if j==0 else '')+'<div class="cols">'+''.join('<div class="an">'+''.join(z)+'</div>' for z in cols[j:j+2])+'</div>',(c,t,'정답과 해설'))
    return p0
def make(P):
    out.clear();N={}
    out.append(cover.rook().replace('class="pg r"','class="pg rk"'))
    leg='<div class="op" style="position:static"><div class="leg" style="margin-top:3mm;border:0;padding:0"><div><p><span class="d"><u>The color</u></span><br>주어</p><p><span class="d"><v>changes</v></span><br>정동사</p><p><span class="d"><j>standing</j></span><br>준동사</p><p><span class="d"><c>when</c></span><br>접속사</p><p><span class="d"><m>(with the light)</m></span><br>전치사 + 명사</p></div></div></div>'
    st=[('공식 하나로 시작한다','장마다 풀이 공식이 하나 있습니다. 장 표지의 공식을 먼저 외우고 개념을 읽습니다.'),('문장에 표시한다','문항을 풀 때는 눈으로만 읽지 말고 다섯 가지를 표시합니다.'+leg),('점검 칸을 채운다','문항 아래에 공식을 확인하는 칸이 있습니다. 답을 고르기 전에 이 칸부터 채우면 답의 근거가 남습니다. 그 문항에 필요 없는 칸은 비워 둡니다.'),('틀린 근거를 고친다','정답과 해설은 책 뒤에 있습니다. 해설에는 정답의 근거와 해석, 낱말이 있습니다. 답이 맞았더라도 점검 칸에 쓴 근거가 해설과 다르면 틀린 문항으로 봅니다.'),('다시 푼다','틀린 문항은 오답 정리 쪽에 옮겨 적고, 놓친 공식을 확인한 뒤 다시 풉니다.')]
    pg('in use','<h2>이 책을 쓰는 법</h2>'+''.join(f'<div class="st"><i>{i}</i><div><h3>{a}</h3><p>{z}</p></div></div>' for i,(a,z) in enumerate(st,1)),('안내','이 책을 쓰는 법','정공법'))
    pg('in toc','<h2>차례</h2>'+''.join(f'<div class="r"><div class="n">{i}</div><div><h3>{t}</h3>{eq(f)}</div><div class="c"><b>{P.get(i,0)}</b>쪽</div></div>' for i,(t,f,n) in enumerate(CH,1))+f'<div class="r" style="height:19mm"><div></div><h3>정답과 해설</h3><div class="c"><b>{P.get("a",0)}</b>쪽</div></div>',('차례','일곱 장, 일곱 공식','정공법'))
    for c in range(1,8):
        if len(out)%2: wrong()
        t,f,_=CH[c-1];q,who=QUO[c-1]
        low=S[2][S[2].index('<div class="leg">'):S[2].index('</section>')-6] if c==1 else '<div class="leg"><p class="lab">이 장에서 배우는 것</p><div class="tp">'+''.join(f'<p>{x}</p>' for x in TOP[c-1])+'</div></div>'
        N[c]=pg('op',f'<div class="a"><div class="num">{c}</div><p class="quo"{"" if who else " style=\"font-family:NK;font-style:normal;font-weight:500;width:66mm\""}>{q}{"<small>"+who+"</small>" if who else ""}</p><h1>{T[c-1]}</h1></div><div class="b"><p class="lab">이 장의 공식</p>{eq(f)}<p>{TXT[c-1]}</p>{low}</div>')
        for j,x in enumerate(C[c]):
            x=re.sub(r'<div class="note">.*?</div>','',x,flags=re.S)
            pg('in con'+(' tight' if (c,j)==(7,1) else ''),x+('' if (c,j) in FULL else '<div class="fill">필기'+'<i></i>'*22+'</div>'),(c,t,'개념'))
        n=len(Q[c])
        for a,z in split([qh(c,i) for i in range(1,n+1)],233.5):
            r=''
            for i in range(a,z+1):
                s,m=qtx(c,i);r+=f'<div class="q"><b>{i}</b><div class="body"><div class="s">{qt(s)}{"<small>"+m+"</small>" if m else ""}</div><div class="ck">{CK[c-1]}<em>답</em><s></s></div></div></div>'
            pg('in',f'<div class="hd2"><h2>공식으로 풀기</h2>{eq(f)}</div><div class="qs">{r}</div>',(c,t,f'{a}–{z}번 / {n}문항'))
    if len(out)%2: wrong()
    N['a']=len(out)+1
    for c in range(1,8): ans(c)
    if len(out)%2: wrong()
    return N
P=make({});P2=make(P);assert P==P2
css=re.sub(r'\.r(?=[ {])','.rk',cover.css)+open(H+'/book.css',encoding='utf-8').read()
open(H+'/book.html','w',encoding='utf-8').write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>정공법 통합본</title><link rel="stylesheet" href="style.css"><style>{css}</style><body>{"".join(out)}</body></html>')
print(len(out),'쪽',P)
