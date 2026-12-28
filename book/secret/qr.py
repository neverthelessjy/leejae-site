"""QR 코드(3형, 오류 정정 M, 42바이트까지)를 SVG로 만든다. svg(글). python qr.py로 스스로 되읽어 검사한다."""
E_=[1]*512;L_=[0]*256;x=1
for i in range(255):
    E_[i]=x;L_[x]=i;x<<=1
    if x>255:x^=0x11d
for i in range(255,512):E_[i]=E_[i-255]
mul=lambda a,b:0 if not a or not b else E_[L_[a]+L_[b]]
def ecc(d,n):
    g=[1]
    for i in range(n):
        h=g+[0]
        for j,c in enumerate(g):h[j+1]^=mul(c,E_[i])
        g=h
    r=list(d)+[0]*n
    for i in range(len(d)):
        c=r[i]
        for j,q in enumerate(g):r[i+j]^=mul(q,c)
    return r[-n:]
N=29
MASK=[lambda r,c:(r+c)%2==0,lambda r,c:r%2==0,lambda r,c:c%3==0,lambda r,c:(r+c)%3==0,lambda r,c:(r//2+c//3)%2==0,lambda r,c:r*c%2+r*c%3==0,lambda r,c:(r*c%2+r*c%3)%2==0,lambda r,c:((r+c)%2+r*c%3)%2==0]
def fmt(m):          # 오류 정정 M = 00
    v=m;r=v<<10
    for i in range(14,9,-1):
        if r>>i&1:r^=0x537<<(i-10)
    return ((v<<10)|r)^0x5412
def base():
    M=[[None]*N for _ in range(N)]
    for a,b in((0,0),(0,N-7),(N-7,0)):
        for r in range(-1,8):
            for c in range(-1,8):
                if 0<=a+r<N and 0<=b+c<N:M[a+r][b+c]=int(max(abs(r-3),abs(c-3)) in(0,1,3))
    for r in range(-2,3):
        for c in range(-2,3):M[22+r][22+c]=int(max(abs(r),abs(c))!=1)
    for i in range(8,N-8):M[6][i]=M[i][6]=int(i%2==0)
    M[N-8][8]=1
    return M
F1=[(8,i) for i in(0,1,2,3,4,5,7,8)]+[(i,8) for i in(7,5,4,3,2,1,0)]
F2=[(N-1-i,8) for i in range(7)]+[(8,N-8+i) for i in range(8)]
def path(M):
    c=N-1;up=True;f=set(F1+F2)
    while c>0:
        if c==6:c-=1
        for r in(range(N-1,-1,-1) if up else range(N)):
            for k in(c,c-1):
                if M[r][k] is None and (r,k) not in f:yield r,k
        c-=2;up=not up
def pen(M):
    s=0
    for G in(M,list(zip(*M))):
        for w in G:
            t=''.join(map(str,w));i=0
            while i<N:
                j=i
                while j<N and t[j]==t[i]:j+=1
                if j-i>=5:s+=j-i-2
                i=j
            s+=40*sum(t[i:i+11] in('10111010000','00001011101') for i in range(N-10))
    s+=3*sum(M[r][c]==M[r+1][c]==M[r][c+1]==M[r+1][c+1] for r in range(N-1) for c in range(N-1))
    return s+10*int(abs(sum(map(sum,M))*100/N/N-50)//5)
def make(t):
    b=t.encode();assert len(b)<=42
    q='0100'+f'{len(b):08b}'+''.join(f'{v:08b}' for v in b);q+='0'*min(4,352-len(q));q+='0'*(-len(q)%8)
    d=[int(q[i:i+8],2) for i in range(0,len(q),8)];d+=[236,17]*22;d=d[:44]
    bits=''.join(f'{v:08b}' for v in d+ecc(d,26))+'0'*7;B=base();P=list(path(B));assert len(P)==len(bits),(len(P),len(bits));best=None
    for m,f in enumerate(MASK):
        M=[w[:] for w in B]
        for (r,c),v in zip(P,bits):M[r][c]=int(v)^f(r,c)
        for F in(F1,F2):
            for k,(r,c) in enumerate(F):M[r][c]=fmt(m)>>(14-k)&1
        s=pen(M)
        if best is None or s<best[0]:best=(s,M)
    return best[1]
def read(M):         # 되읽기: 형식 정보 → 마스크 → 오류 정정 확인 → 글
    v=[int(''.join(str(M[r][c]) for r,c in F),2) for F in(F1,F2)];assert v[0]==v[1]
    m=[k for k in range(8) if fmt(k)==v[0]][0];b=''.join(str(M[r][c]^MASK[m](r,c)) for r,c in path(base()))
    w=[int(b[i:i+8],2) for i in range(0,560,8)]
    for i in range(26):
        s=0
        for k in w:s=mul(s,E_[i])^k
        assert s==0
    n=int(b[4:12],2);return bytes(int(b[12+8*i:20+8*i],2) for i in range(n)).decode()
def svg(t):
    M=make(t);assert read(M)==t
    return f'<svg viewBox="-4 -4 {N+8} {N+8}" shape-rendering="crispEdges"><path fill="#fff" d="M-4-4h{N+8}v{N+8}h-{N+8}z"/><path fill="#111" d="'+''.join(f'M{c} {r}h1v1h-1z' for r in range(N) for c in range(N) if M[r][c])+'"/></svg>'
if __name__=='__main__':
    # 표준 문서의 알려진 값과 대조
    assert ecc([32,91,11,120,209,114,220,77,67,64,236,17,236,17,236,17],10)==[196,35,39,119,235,215,231,226,93,23]
    assert [f'{fmt(k):015b}' for k in range(8)]==['101010000010010','101000100100101','101111001111100','101101101001011','100010111111001','100000011001110','100111110010111','100101010100000']
    print('통과')
