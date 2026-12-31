"""python build.py <저장 폴더> : 고3 독.바.독. 홍보물(카톡 1장 + 인스타 5장)을 대치에스(일)·이재,영어(월) 두 벌로 뽑고 넘침을 검사한다.
색과 글꼴은 독바독 교재 표지(라임 + 검정, Black Han Sans)에 맞췄다. 글꼴은 인터넷에서 불러온다."""
import sys, subprocess, tempfile, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.stdout.reconfigure(encoding='utf8')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
here = Path(__file__).resolve().parent
# 날짜(대치에스), 독해 유형, 고3 모의고사
C = [('12/20', '빈칸추론 1', '진단평가'), ('12/27', '빈칸추론 2', '20년 9월'), ('1/3', '함축의미추론', '20년 11월'),
     ('1/10', '단락순서', '21년 3월'), ('1/17', '문장삽입', '21년 6월'), ('1/24', '대의파악 1', '21년 7월'),
     ('1/31', '대의파악 2', '22년 6월'), ('2/14', '요약문완성', '22년 9월'), ('2/21', '어휘·어법', '23년 6월'),
     ('2/28', 'Final TEST', '23년 9월')]
LJ = '<img class="lj" src="../assets/leejae-logo-bubble-black.png">'
V = {
 'dcs': dict(name='대치에스 고3 독바독(일)', day='일', dayl='일요일', time='AM 10:00 – PM 1:00', date=True,
    where='대치에스학원 휘경캠퍼스', logos=LJ + '<span>×</span><img class="dcs" src="../../DCS.jpeg">',
    fact=('개강 · 종강', '12/20 – 2/28', '총 10회 · 2월 7일 휴강'), per='12월 20일 개강 · 2월 28일 종강<br>총 10회 (2월 7일 휴강)',
    band='12/20 – 2/28 · 총 10회', tel=[('대치에스학원', '02.2244.8878'), ('이재,영어', '010.3475.0519')]),
 'leejae': dict(name='이재,영어 고3 독바독(월)', day='월', dayl='월요일', time='PM 7:00 – 10:00', date=True, days='12/28 1/4 1/11 1/18 1/25 2/1 2/15 2/22'.split(),
    where='이재,영어', logos=LJ, fact=('개강 · 종강', '12/28 – 2/22', '총 8회 · 2월 8일 휴강'), per='12월 28일 개강 · 2월 22일 종강<br>총 8회 (2월 8일 휴강)',
    band='12/28 – 2/22 · 총 8회', tel=[('이재,영어', '010.3475.0519')]),
}
CSS = """@import url('https://fonts.googleapis.com/css2?family=Black+Han+Sans&display=swap');
""" + ''.join(f"@font-face{{font-family:NK;src:url(../assets/fonts/NotoSansKR-{w}.ttf);font-weight:{w}}}\n" for w in (500, 700, 900)) + """
:root{--l:#d2e23c;--k:#111;--m:#5b5f45;--r:#d5d8c4}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;font-family:NK,sans-serif;font-weight:500;word-break:keep-all;color:var(--k)}
.bh{font-family:'Black Han Sans';font-weight:400}
.card{width:1080px;height:1350px;position:relative;overflow:hidden;padding:88px 84px;display:flex;flex-direction:column;background:#fff}
.lime{background:var(--l)}.black{background:var(--k);color:#fff}.black em{color:var(--l)}em{font-style:normal}
.logos{display:flex;align-items:center;gap:24px}.lj{height:120px}.dcs{height:64px;border-radius:8px}.logos span{font-size:34px;opacity:.6}
h2{font-family:'Black Han Sans';font-weight:400;font-size:92px;line-height:1.16;letter-spacing:-.01em}
"""
INSTA = CSS + """
#c1{padding:0}
#c1 .who{position:absolute;left:84px;top:84px;font-size:38px;font-weight:700;line-height:1.5}
#c1 .g{position:absolute;font-family:'Black Han Sans';line-height:1;white-space:nowrap}
#c1 .big{font-size:410px;left:330px}#c1 .sm{font-size:112px}
#c1 .dot{position:absolute;width:58px;height:58px;border-radius:50%;background:var(--k);left:762px}
#c1 .foot{position:absolute;left:0;right:0;bottom:0;height:180px;background:#fff;padding:0 84px;display:flex;align-items:center;justify-content:space-between}
#c1 .foot .logos{gap:14px}#c1 .foot .lj{height:100px}#c1 .foot .dcs{height:50px}
#c1 .foot b{display:block;white-space:nowrap;font-size:41px;font-weight:900;letter-spacing:-.02em}#c1 .foot p{font-size:34px;font-weight:700;line-height:1.4}
#c2 .day{font-family:'Black Han Sans';font-size:470px;line-height:1;margin:44px 0 0 -14px;color:var(--l)}
#c2 .time{font-family:'Black Han Sans';font-size:92px;line-height:1.1;white-space:nowrap}
#c2 .per{margin-top:auto;border-top:4px solid #fff;padding-top:36px;font-size:46px;font-weight:700;line-height:1.5}
table{width:100%;border-collapse:collapse;margin-top:28px;flex:1}
th{text-align:left;font-size:30px;font-weight:700;color:var(--m);padding-bottom:10px;border-bottom:5px solid var(--k)}
td{border-bottom:2px solid var(--r);font-size:35px;color:var(--m);font-weight:700}
td.n{font-family:'Black Han Sans';font-weight:400;font-size:44px;color:var(--k);width:92px}td.d{width:150px}
td.t{font-size:46px;font-weight:900;color:var(--k);letter-spacing:-.02em}tr>:last-child{text-align:right}
tr:last-child td{background:var(--l);color:var(--k)}tr:last-child td.n{padding-left:14px}tr:last-child td:last-child{padding-right:14px}
#c3{padding:76px 84px}
.short tr:last-child td{background:none;color:var(--m)}.short tr:last-child td.n{padding-left:0;color:var(--k)}.short tr:last-child td.t{color:var(--k)}.short tr:last-child td:last-child{padding-right:0}
.st{flex:1;display:flex;flex-direction:column;margin-top:48px}
.st div{flex:1;border-top:4px solid var(--k);display:flex;align-items:center;gap:44px}
.st b{font-family:'Black Han Sans';font-weight:400;font-size:84px;width:220px;flex-shrink:0}
.st p{font-size:44px;font-weight:700;line-height:1.4}
.bk{margin-top:46px;font-size:37px;line-height:1.7}.bk b{display:inline-block;width:120px;font-weight:900}
.tel{margin-top:auto}.tel p{display:flex;justify-content:space-between;align-items:center;border-top:4px solid var(--k);padding:30px 0;font-size:42px;font-weight:700}
.tel b{font-family:'Black Han Sans';font-weight:400;font-size:74px}
.go{background:var(--k);color:#fff;font-size:40px;font-weight:700;text-align:center;padding:34px;margin-top:10px}
"""
KAKAO = CSS + """
.card{padding:0}
.hero{background:var(--l);padding:34px 60px 24px;position:relative}
.hero .bar{display:flex;justify-content:space-between;align-items:center}.lj{height:88px}.dcs{height:46px}.logos span{font-size:26px}.logos{gap:16px}
.bar p{text-align:right;font-size:26px;font-weight:700;line-height:1.4}
h1{font-family:'Black Han Sans';font-weight:400;font-size:226px;line-height:1;margin:14px 0 0 -8px;white-space:nowrap}
.hero .s{font-family:'Black Han Sans';font-size:46px;margin-top:-4px}
.hero .g3{position:absolute;right:60px;top:172px;background:var(--k);color:var(--l);font-family:'Black Han Sans';font-size:60px;line-height:1.16;padding:22px 26px 18px;text-align:center}
.facts{background:var(--k);color:#fff;display:grid;grid-template-columns:1fr 1.35fr .5fr;padding:18px 60px}
.facts dt{font-size:22px;font-weight:700;color:var(--l)}.facts dd{font-size:36px;font-weight:900;line-height:1.35;white-space:nowrap}
.facts small{display:block;font-size:21px;font-weight:500;color:#c9c9c0;min-height:30px}
main{flex:1;display:grid;grid-template-columns:1fr 318px;gap:40px;padding:20px 60px 0}
table{width:100%;height:100%;border-collapse:collapse}
th{text-align:left;font-size:21px;font-weight:700;color:var(--m);border-bottom:4px solid var(--k);padding-bottom:6px}
td{border-bottom:1px solid var(--r);font-size:24px;font-weight:700;color:var(--m)}
td.n{font-family:'Black Han Sans';font-weight:400;font-size:30px;color:var(--k);width:56px}td.d{width:92px}
td.t{font-size:31px;font-weight:900;color:var(--k);letter-spacing:-.02em}tr>:last-child{text-align:right}
aside{display:flex;flex-direction:column;justify-content:space-between}
aside h3{font-size:24px;font-weight:900;border-bottom:4px solid var(--k);padding-bottom:6px}
aside p{font-size:24px;font-weight:700;line-height:1.36;border-bottom:1px solid var(--r);padding:6px 0}
.foot{margin:18px 60px 0;padding:16px 0 32px;border-top:6px solid var(--k);display:flex;justify-content:space-between;align-items:flex-end}
.foot>p{white-space:nowrap;font-size:32px;font-weight:900}.foot>p small{display:block;font-size:22px;font-weight:700;color:var(--m)}
.ph{display:flex;gap:32px}.ph small{display:block;font-size:21px;font-weight:700;color:var(--m)}.ph b{font-family:'Black Han Sans';font-weight:400;font-size:43px;line-height:1.1}
"""
def table(v):
    d = v['date']; days = v.get('days') or [c[0] for c in C]
    return ('<table><tr><th>회차</th>' + ('<th>날짜</th>' if d else '') + '<th>독해 유형</th><th>고3 모의고사</th></tr>' +
      ''.join(f'<tr><td class="n">{i:02}</td>' + (f'<td class="d">{days[i-1]}</td>' if d else '') + f'<td class="t">{b}</td><td>{c}</td></tr>'
              for i, (a, b, c) in enumerate(C[:len(days)], 1)) + '</table>')

def page(css, body): return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'

def insta(v):
    k = 'short' if v.get('days') else ''  # 회차를 줄인 반은 마지막 줄(Final TEST) 강조를 뺀다
    tel = ''.join(f'<p>{a} <b>{b}</b></p>' for a, b in v['tel'])
    return page(INSTA, f"""
<div class="card lime" id="c1"><div class="who">2027 겨울방학<br>고3 수능</div>
<div class="g big" style="top:50px">독</div><div class="g sm" style="left:762px;top:64px">하게</div><i class="dot" style="top:340px"></i>
<div class="g big" style="top:408px">바</div><div class="g sm" style="left:762px;top:430px">르게</div><i class="dot" style="top:706px"></i>
<div class="g big" style="top:770px">독</div><div class="g sm" style="left:762px;top:784px">해</div><div class="g sm" style="left:108px;top:784px">수능</div>
<div class="foot"><p><b>{v['dayl']} {v['time']}</b>{v['band']}</p><div class="logos">{v['logos']}</div></div></div>
<div class="card black" id="c2"><h2>고3 겨울,<br><em>주 1회 3시간</em></h2><div class="day">{v['day']}</div><div class="time">{v['time']}</div>
<div class="per">{v['per']}<br>{v['where']} · 이재영 T.</div></div>
<div class="card {k}" id="c3"><h2>수능 독해 유형,<br>{'8회로 배웁니다' if k == 'short' else '10회로 끝까지'}</h2>{table(v)}</div>
<div class="card lime" id="c4"><h2>매주<br>빠짐없이 합니다</h2><div class="st">
<div><b>해석</b><p>해석쓰기 과제로<br>고난도 문장까지 문장분석</p></div><div><b>실전</b><p>매주 Mini TEST로<br>성취도 분석</p></div>
<div><b>단어</b><p>매 시간 단어 TEST</p></div><div><b>질문</b><p>반별 단톡방 · 개별 톡방<br>24시간 질의응답</p></div></div></div>
<div class="card" id="c5"><div class="logos">{v['logos']}</div><h2 style="margin-top:44px">정확한 해석,<br>적확한 독해</h2>
<div class="bk"><p><b>대상</b>고3</p><p><b>시간</b>{v['dayl']} {v['time']}</p><p><b>교재</b>독해 자체교재 · 해커스 보카 완성</p><p><b>이후</b>종강 후 3월 중간고사 내신대비</p></div>
<div class="tel">{tel}</div><div class="go">카카오톡 상담은 프로필 링크에서</div></div>""")

def kakao(v):
    a, b, c = v['fact']
    tel = ''.join(f'<div><small>{x}</small><b>{y}</b></div>' for x, y in reversed(v['tel']))
    return page(KAKAO, f"""<div class="card"><div class="hero"><div class="bar"><div class="logos">{v['logos']}</div><p>2027 겨울방학<br>{v['where']} · 이재영 T.</p></div>
<h1>독.바.독.</h1><p class="s">독하게 바르게 수능독해</p><div class="g3">고3<br>수능!</div></div>
<dl class="facts"><div><dt>{a}</dt><dd>{b}<small>{c}</small></dd></div><div><dt>수업 시간</dt><dd>{v['day']} {v['time']}<small>{v['dayl']} 주 1회</small></dd></div><div><dt>대상</dt><dd>고3</dd></div></dl>
<main>{table(v)}<aside><div><h3>수업 목표</h3><p>정확한 해석, 적확한 독해</p><p>고난도 문장까지 문장분석</p><p>논리적 글읽기로 문제풀이</p></div>
<div><h3>관리 프로그램</h3><p>매주 Mini TEST 성취도 분석</p><p>매주 해석쓰기 과제</p><p>매 시간 단어 TEST</p><p>톡방 24시간 질의응답</p></div>
<div><h3>교재</h3><p>독해 자체교재<br>해커스 보카 완성</p></div></aside></main>
<div class="foot"><p><small>종강 후 3월 중간고사 내신대비</small>상담 및 등록 문의</p><div class="ph">{tel}</div></div></div>""")

JS = """<script>addEventListener('load',()=>document.fonts.ready.then(()=>{let r=[];
document.querySelectorAll('.card').forEach(c=>{let R=c.getBoundingClientRect();if(c.scrollHeight>1350)r.push(c.id+' 높이 '+c.scrollHeight);
c.querySelectorAll('*').forEach(e=>{let q=e.getBoundingClientRect();if(q.right>R.right+1||q.left<R.left-1||q.bottom>R.bottom+1||e.scrollWidth>e.clientWidth+2&&e.clientWidth)r.push(c.id+' '+e.tagName+' '+e.className+' '+e.textContent.slice(0,12))})});
let f=[...new Set([...document.fonts].filter(x=>x.status=='loaded').map(x=>x.family+x.weight))];
document.body.dataset.check='넘침 '+JSON.stringify(r)+' 글꼴 '+f.join(',')}))</script>"""

def run(a):
    k, kind, out = a; v = V[k]; n = 5 if kind == 'insta' else 1; s = 1 if n == 5 else 2
    h = globals()[kind](v)
    f = here / f'{k}-{kind}.html'; f.write_text(h.replace('</body>', JS + '</body>'), 'utf8')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        base = [EDGE, '--headless=new', '--disable-gpu', f'--user-data-dir={t}', '--virtual-time-budget=10000', '--hide-scrollbars',
                f'--force-device-scale-factor={s}', f'--window-size=1080,{1350*n}']
        png = Path(t) / 's.png'
        subprocess.run(base + [f'--screenshot={png}', f.as_uri()], capture_output=True, timeout=60)
        im = Image.open(png).convert('RGB')
        if n == 1: im.save(out / f'2027 겨울 {v["name"]} 카톡용.png', optimize=True)
        else:
            for i in range(5): im.crop((0, 1350*i, 1080, 1350*(i+1))).save(out / f'{v["name"]} 인스타 {i+1}.png', optimize=True)
        d = subprocess.run(base + ['--dump-dom', f.as_uri()], capture_output=True, timeout=60).stdout.decode('utf8')
    f.unlink()
    m = re.search(r'data-check="([^"]*)"', d)
    return k, kind, im.size, m and m[1].replace('&quot;', '"')

if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(run, [(k, t, out) for k in V for t in ('insta', 'kakao')]): print(*r)
