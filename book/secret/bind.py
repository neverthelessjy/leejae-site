# 1~8주차 완성본을 한 권으로 묶는다: python bind.py  → bind/book.pdf (끝에 "문제 0"이 나와야 한다)
# 실력편: python bind.py adv → bind-adv/book.pdf (week-adv01은 exam.html, 나머지는 secret.html). 표지는 기본편 봉투를 남색으로 바꾸고 "예비고1" 자리에 "실력편"을 넣는다.
# 표지는 드라이브의 "Secret 문서 교재 표지 (앞뒤).pdf"를 그대로 쓰고, 내지는 weekNN/secret.html에서 단원 번호·쪽 번호·꼬리말만 바꾼다.
import re, sys, json, pathlib, subprocess, html
from concurrent.futures import ThreadPoolExecutor
import pymupdf as fitz
ADV = "adv" in sys.argv; ED = "실력편" if ADV else "기본편"; NAME = "Secret 문서" + (" 실력편" if ADV else ""); SRC = "Secret 문법과 서술형" + (" 실력편" if ADV else "")
H = pathlib.Path(__file__).parent.resolve(); O = H / ("bind-adv" if ADV else "bind"); O.mkdir(exist_ok=True)
D = pathlib.Path.home() / "내 드라이브(neverthelessjy@gmail.com)/16.교재작업/Secret 문법과 서술형"
cov = fitz.open(D / "Secret 문서 기본편/Secret 문서 교재 표지 (앞뒤).pdf"); D = D / f"Secret 문서 {ED}"
NAVY = {"#1e5140": "#1f3f66", "#17402f": "#172f4e", "#0c261b": "#0b1a2e", "#071a12": "#060f1c"}
def hue(s):
    if ADV:
        for a, b in NAVY.items(): s = s.replace(a, b)
    return s
stem = lambda w: H / (f"week-adv{w:02d}/" + ("exam" if w == 1 else "secret") if ADV else f"week{w:02d}/secret")
N = range(1, 9); BAD = []
def save(f, s):  # 내용이 그대로면 PDF를 다시 뽑지 않는다
    if f.exists() and f.with_suffix(".pdf").exists() and f.read_text(encoding="utf-8") == s: return
    f.write_text(s, encoding="utf-8"); render(f)
def render(f): subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(H / "../../promo/render.ps1"), str(f), "pdf"], check=True, stdout=subprocess.DEVNULL)

# 1) 주차별 쪽 구성 읽기와 쪽 번호 배정: 앞붙이 4쪽, 장마다 장 표지(홀수 쪽) + 본문 + 오답 정리
C, pn, off = [], 5, 0
for w in N:
    src = stem(w).with_suffix(".html").read_text(encoding="utf-8"); d = fitz.open(stem(w).with_suffix(".pdf"))
    topic = re.search(r"서술형(?: 실력편)? · \d주차 ([^<]+)</span>", src)[1]
    us = []; ans = []
    for i in range(1, len(d)):
        x = [s for s in d[i].get_text().split("\n") if s.strip()]
        if "정답" in x[1:2] + x[3:5]: ans.append(i); continue
        if x[1] == "정리": continue  # 기출 주차의 어법 포인트 쪽
        no = int(x[1])
        if False: pass
        elif no > len(us): us.append(dict(no=off + no, first=i))
    tt = re.findall(r'<span class="n">(\d\d)</span><h1>(.+?)</h1>', src); names = dict((int(a), b) for a, b in tt)
    for j, u in enumerate(us, 1): u["t"] = names[j]
    c = dict(w=w, topic=topic, src=src, off=off, us=us, ans=ans, body=len(d) - 1 - len(ans), open=pn); c["wr"] = 1 + c["body"] % 2; C.append(c)  # 본문이 홀수 쪽이면 오답 정리를 두 쪽 넣어 다음 장도 홀수 쪽에서 시작한다
    assert pn % 2 == 1 and (ADV or c["body"] % 2 == 0 and len(ans) == len(us)), w
    for u in us: u["p"] = pn + u["first"]
    pn += 1 + c["body"] + c["wr"]; off += len(us)
AO = pn; pn = 2 if ADV else pn + 1  # 실력편 정답은 따로 나눠 주는 정답지(answer.pdf)이고 쪽 번호를 1부터 매긴다
for c in C:
    c["ap"] = pn; pn += len(c["ans"]) + (ADV and c["w"] == 1)  # 1장 정답 뒤에는 어법 포인트 표가 붙는다
LAST = pn if pn % 2 == 0 else pn + 1
if ADV: ANS = pn - 1; LAST = AO - 1; assert LAST % 2 == 0  # 실력편은 표지 네 면을 쪽 번호에 넣지 않고 본문(속표지가 1쪽) 앞뒤에 붙인다
print("정답", AO, "뒤표지", LAST)

# 2) 주차별 내지
def week(c):
    s = c["src"].replace(f'{SRC} · {c["w"]}주차 ', f'{NAME} · {c["w"]}장 ')
    s = re.sub(r'<div><div class="a"><span></span><div>표지 빈칸: .*?</div></div></div>', "", s)  # 주차 표지가 빠지므로 표지 빈칸의 답도 뺀다
    s = re.sub(r'<span class="n">(\d\d)</span>', lambda m: f'<span class="n">{int(m[1]) + c["off"]:02d}</span>', s)
    P = [0] + [c["open"] + i for i in range(1, c["body"] + 1)] + [c["ap"] + i for i in range(len(c["ans"]) + 1)]
    if ADV and c["w"] == 1:  # 어법 포인트 표: 책에는 고친 문장과 문항 번호를 비워 두고, 채운 표는 정답지에 싣는다
        m = re.search(r'<section class="pg sum">.*?</section>', s, re.S); full = m[0]; t0, t1 = full.split('<h2 class="so">')
        t0, k = re.subn(r'<td class="en">.*?</td><td>[^<]*</td></tr>', '<td></td><td></td></tr>', t0); assert k == 9, k
        t0 = t0.replace("문제를 모두 푼 뒤에 본다. 예문은 기출 문장을 바르게 고친 것이다.", "문제를 모두 푼 뒤에 쓴다. 고친 문장을 포인트마다 하나씩 옮겨 적고, 그 문항의 번호를 적는다.").replace("<td>기출 문장</td>", "<td>내가 고친 문장</td>").replace('class="sm1"', 'class="sm1 mine"')
        s = s.replace(full, t0 + '<h2 class="so">' + t1).replace("</body>", full + "</body>").replace("</style>", ".mine tr+tr td{height:11.8mm}.mine td:nth-child(3){width:78mm}</style>", 1)
    s = s.replace("</body>", f'<script>document.fonts.ready.then(()=>{{const P={json.dumps(P)};document.querySelectorAll(".pg").forEach((p,i)=>{{const b=p.querySelector(".foot b");if(b)b.textContent=P[i]}})}})</script></body>')
    f = O / f'w{c["w"]}.html'; save(f, s)

# 3) 앞붙이·장 표지·오답 정리·정답 표지
svg = hue(cov[0].get_svg_image(text_as_path=True))
A = "../../../promo/assets"
css = (H / "style.css").read_text(encoding="utf-8").replace("url(A", f"url({A}") + """
.mj{font-family:"Nanum Myeongjo",serif}
.f{--g:#1e5140;--d:#17402f;padding:0;background:#fff}
.f .ln{position:absolute;left:50.4mm;top:0;height:201mm;border-left:.3mm solid var(--g)}
.f .no{position:absolute;left:19mm;white-space:nowrap;top:36mm;font:800 74pt/1 "Nanum Myeongjo";color:var(--g)}
.f .no small{font-size:15pt;font-weight:700;margin-left:1.5mm}
.f h1{position:absolute;left:60mm;right:18mm;top:38.5mm;font:800 40pt/1.2 "Nanum Myeongjo";color:#141414;letter-spacing:-.02em}
.f .ul{position:absolute;left:60.7mm;right:19mm;top:84mm}
.f .ul div{display:grid;grid-template-columns:13mm 1fr 12mm;align-items:baseline;font:700 12.5pt/1.4 "Nanum Myeongjo";padding:3.1mm 0;border-bottom:.2mm solid #b9c6c0}
.f .ul i{font-style:normal;color:#c8142f}.f .ul b{text-align:right;font-weight:700;color:var(--g)}
.f svg.fold{position:absolute;left:0;top:0;width:210mm;height:297mm}
.f .logo{position:absolute;right:19mm;bottom:19mm;width:18.5mm}
.p{--g:#1e5140}
.p>h1{font:800 27pt/1.2 "Nanum Myeongjo";color:var(--g);margin-top:9mm}
.p>.s{font:700 11pt/1.7 "Nanum Myeongjo";color:#3f3f3f;margin:2.5mm 0 0}
.steps{display:grid;grid-template-columns:1fr 1fr;gap:11mm 8mm;margin-top:10mm}
.steps .c{display:grid;grid-template-columns:44mm 1fr;gap:4mm}
.steps .sh{width:44mm;height:62.2mm;border:.2mm solid #9db0a8}
.steps h3{font:800 14pt/1.3 "Nanum Myeongjo";color:var(--g);margin-bottom:1.5mm}.steps h3 i{font-style:normal;color:#c8142f;margin-right:1.5mm}
.steps p{font-size:9.6pt;line-height:1.7}
.mk{margin-top:10mm;border-top:.4mm solid var(--g)}
.mk div{display:grid;grid-template-columns:34mm 1fr;padding:3mm 0;border-bottom:.2mm solid #b9c6c0;font-size:9.8pt;line-height:1.6;align-items:center}
.mk .hard,.mk .src{margin:0;justify-self:start}
.toc2{margin-top:6mm;flex:1;display:grid;grid-template-columns:1fr 1fr;gap:0 11mm;grid-auto-flow:column;grid-template-rows:auto}
.toc2 section{margin-bottom:6.5mm}
.toc2 h2{display:flex;font:800 14pt/1.3 "Nanum Myeongjo";color:var(--g);border-bottom:.4mm solid var(--g);padding-bottom:1.6mm;gap:3mm}
.toc2 h2 b,.toc2 .u b{margin-left:auto;font-weight:700;color:var(--g)}
.toc2 .u{display:flex;gap:3mm;font-size:9.4pt;line-height:1.5;padding:1.35mm 0;border-bottom:.15mm solid #d5ddd9}
.toc2 .u i{font:700 10.5pt/1.35 "Times New Roman";color:#c8142f;width:5mm;flex:none}
table.rec{border-collapse:collapse;width:100%;margin-top:6mm;font-size:9pt;table-layout:fixed}
.rec th{background:var(--g);color:#fff;font-weight:700;padding:1.6mm 2mm;text-align:left}
.rec td{border-bottom:.2mm solid #b9c6c0;height:7.75mm;padding:0 2mm;line-height:1.25}
.rec td+td{border-left:.2mm solid #d5ddd9}.rec td i{font:700 10.5pt "Times New Roman";color:#c8142f;margin-right:2mm}
.rec tr.k td{border-top:.4mm solid var(--g)}
.wrg{flex:1;display:flex;flex-direction:column;gap:4mm;padding-top:5mm}
.wrg>div{flex:1;border:1pt solid var(--ink);border-radius:1.5mm;display:grid;grid-template-columns:34mm 1fr;overflow:hidden}
.wrg .l{background:var(--soft);border-right:1pt solid var(--ink);padding:3mm;font-size:8.8pt;font-weight:500;line-height:2.5}
.wrg .l i{display:inline-block;width:14mm;border-bottom:.6pt solid #8d8d8d;height:4mm}
.wrg .r2{padding:3mm 4mm;display:flex;flex-direction:column;font-size:8.6pt;color:var(--mute)}.wrg .r2 u{flex:1;text-decoration:none;border-bottom:.6pt solid #a5a5a5}
"""
if ADV: css += ".f h1{word-break:keep-all}.rec td{height:5.75mm;font-size:8.3pt}.rec{margin-top:4mm!important}.steps{gap:9mm 8mm}"
css = hue(css)
logo = f'<img class="logo" src="{A}/leejae-logo-bubble-black.png">'
# 표지 그림에서 끈과 단추(첫 그림자 선 ~ 세로선 앞)만 가져와 장 표지의 봉투에 얹는다
rows_ = svg[svg.index("</defs>"):].split("\n"); i0 = next(i for i, l in enumerate(rows_) if hue('stroke="#071a12"') in l); i1 = next(i for i, l in enumerate(rows_) if "M190 0H191" in l)
STR = "".join(l for l in rows_[i0:i1] if l.startswith("<path"))
FOLD = hue(f'<svg class="fold" viewBox="0 0 594.96 841.92" preserveAspectRatio="none"><path d="M0 570L37.5 611.25H558L595.5 570V842.25H0Z" fill="#17402f"/><path d="M0 570L37.5 611.25H558L595.5 570" fill="none" stroke="#0c261b" stroke-width="2.25"/>{STR}</svg>')
def fold(): return FOLD
def opener(j, no, title, rows, fold=fold):
    rows = rows.replace("′", '<span style="font-family:NK">′</span>')  # 나눔명조에 없는 글자
    return f'<section class="pg f">{fold()}<div class="ln"></div><div class="no">{no}<small>{j}</small></div><h1>{title}</h1><div class="ul"{"" if j else " style=top:70mm"}>{rows}</div>{logo}</section>'
foot = lambda t, n: f'<div class="foot"><span>{NAME} · {t}</span><b>{n}</b></div>'
P = []
HOW = """<section class="pg p"><h1>이 책을 쓰는 법</h1><p class="s">1장은 학교 기출, 2~5장은 문법, 6~8장은 글 읽고 쓰기이다. 정답지는 따로 나누어 준다.</p>
<div class="steps"><div class="c"><div class="sh"></div><div><h3><i>1</i>기출 (1장)</h3><p>학교 시험에 나온 글과 문항이다. 고칠 말과 까닭까지 적는다. 장 끝의 표에 고친 문장을 옮겨 적는다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>2</i>개념과 Test (2~5장)</h3><p>개념의 빈칸을 채우고, 마주 보는 필기 쪽에 수업 설명을 적는다. 그다음 Test와 실전 Test를 푼다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>3</i>서술형 (6~8장)</h3><p>글을 읽고 주제, 요지, 요약문을 쓴다. 조건을 먼저 읽고, 맨 아래 회색 줄에 글의 뼈대를 적는다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>4</i>오답 정리</h3><p>나누어 준 정답지로 채점한다. 틀린 문항은 장 끝의 이 쪽에 옮겨 까닭을 적고 바르게 다시 쓴다.</p></div></div></div>
<div class="mk"><div><span class="hard">고난도</span><span>번호표가 빨간 문항이다. 다른 문항을 먼저 풀고 돌아와도 된다.</span></div>
<div><b style="background:#141414;color:#fff;border-radius:.8mm;padding:.2mm 2mm;justify-self:start;font-size:8.6pt">실전</b><span>2~5장에서 앞의 Test를 푼 뒤에 푸는 문항이다.</span></div>
<div><b class="en" style="font-size:11.5pt"><u style="text-decoration:none;border-bottom:1.2pt solid #c8142f">be</u></b><span>2~5장의 영작 어구에서 빨간 밑줄이 있는 말은 필요하면 모양을 바꿔 쓴다.</span></div></div>""" + foot("이 책을 쓰는 법", 2) + "</section>"
if ADV: P.append(HOW)
else: P.append(f'''<section class="pg p"><h1>이 책을 쓰는 법</h1><p class="s">한 단원은 개념, 필기, Test 순서로 이어진다. 정답과 해설은 책 뒤에 모았다.</p>
<div class="steps"><div class="c"><div class="sh"></div><div><h3><i>1</i>개념</h3><p>‘먼저 풀어 보기’로 아는 것과 모르는 것을 가른다. 그다음 ‘답을 찾는 열쇠’의 빈칸을 채운다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>2</i>필기</h3><p>개념과 마주 보는 쪽이다. 수업 설명을 열쇠 번호에 맞춰 적고, 맨 아래에 내 문장을 쓴다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>3</i>Test</h3><p>어법, 문장 전환, 배열·조건 영작을 푼다. 틀린 곳을 고칠 때는 고친 말까지 적는다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>4</i>정답과 해설</h3><p>정답과 근거를 확인한다. 틀린 문항은 장 끝의 ‘오답 정리’에 옮겨 다시 쓴다.</p></div></div></div>
<div class="mk"><div><span class="hard">고난도</span><span>번호표가 빨간 문항이다. 다른 문항을 먼저 풀고 돌아와도 된다.</span></div>
<div><span class="src">모의 · 수능 · 교과서 · EBS</span><span>문항 끝의 작은 글씨는 그 문장의 출처다. ‘응용’은 원문을 조금 바꾼 문장이다.</span></div>
<div><b class="en" style="font-size:11.5pt"><u style="text-decoration:none;border-bottom:1.2pt solid #c8142f">be</u></b><span>영작 어구에서 빨간 밑줄이 있는 말은 필요하면 모양을 바꿔 쓴다.</span></div></div>{foot("이 책을 쓰는 법", 2)}</section>''')
sec = lambda c: f'<section><h2><span>{c["w"]}장</span><span>{c["topic"]}</span><b>{c["open"]}</b></h2>' + "".join(f'<div class="u"><i>{u["no"]:02d}</i><span>{u["t"]}</span><b>{u["p"]}</b></div>' for u in c["us"]) + "</section>"
P.append(f'<section class="pg p"><h1>차례</h1><div class="toc2"><div>{"".join(map(sec, C[:4]))}</div><div>{"".join(map(sec, C[4:]))}{"" if ADV else f"<section><h2><span>정답과 해설</span><b>{AO}</b></h2></section>"}</div></div>{foot("차례", 3)}</section>')
P.append(f'<section class="pg p"><h1>학습 기록표</h1><table class="rec"><colgroup><col style="width:82mm"><col style="width:22mm"><col><col style="width:22mm"></colgroup><tr><th>단원</th><th>푼 날</th><th>틀린 문항</th><th>다시 푼 날</th></tr>' + "".join(f'<tr{" class=k" if j == 0 else ""}><td><i>{u["no"]:02d}</i>{u["t"]}</td><td></td><td></td><td></td></tr>' for c in C for j, u in enumerate(c["us"])) + f'</table>{foot("학습 기록표", 4)}</section>')
for c in C:
    P.append(opener("장", c["w"], c["topic"], "".join(f'<div><i>{u["no"]:02d}</i><span>{u["t"]}</span><b>{u["p"]}</b></div>' for u in c["us"])))
    row = '<div><div class="l">단원 <i></i><br>Test <i></i><br>번호 <i></i></div><div class="r2">틀린 까닭<u style="flex:.8"></u><span style="margin-top:2mm">바르게 다시 쓰기</span><u></u><u></u></div></div>'
    if ADV and c["w"] in (1, 6, 7, 8): row = row.replace("Test <i></i><br>번호", "문항 <i></i><br>날짜")
    for z in range(c["wr"]): P.append(f'<section class="pg"><div class="head"><span class="unit" style="padding:0 3mm;display:flex;align-items:center;writing-mode:horizontal-tb;font-size:14pt;letter-spacing:0">{c["w"]}장</span><h1 style="padding-left:5mm">오답 정리</h1><div class="badge"><b>복습</b><span>{c["topic"]}</span></div></div><div class="wrg">{row * 5}</div>{foot(f"""{c["w"]}장 {c["topic"]}""", c["open"] + c["body"] + 1 + z)}</section>')
P.append(opener("", "", "정답과 해설", "".join(f'<div><i>{c["w"]}장</i><span>{c["topic"]}</span><b>{c["ap"]}</b></div>' for c in C), (lambda: "") if ADV else fold))  # 정답지 첫 쪽은 잉크를 아끼려고 봉투 그림을 뺀다
PAGES = f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>{NAME}</title><link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet"><style>{css}</style><body>{"".join(P)}</body></html>'
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: f(), [lambda c=c: week(c) for c in C] + [lambda: save(O / "pages.html", PAGES)]))

if ADV:  # 표지 네 면(앞, 앞 뒷면, 뒤 안쪽, 뒤)과 속표지. 앞면은 왼쪽 "예비고1"만 "실력편"으로 바꾼다
    import cover as K
    fit = lambda v: hue(v).replace("<svg ", '<svg style="position:absolute;left:0;top:0;width:210mm;height:297mm" ', 1)
    ed = lambda c: f'<div style="position:absolute;left:54pt;top:373.4pt;font:700 15pt/1 \'Nanum Myeongjo\';color:{c}">실력편</div>'
    f_, b_ = [fit(cov[i].get_svg_image(text_as_path=True)) for i in (0, 1)]
    f_, k = re.subn(r'<use data-text="[^"]*" xlink:href="[^"]*" transform="matrix\(15,0,0,-15,(?:54|68|82|96)[.\d]*,384.75\)"[^>]*/>', "", f_); assert k == 4, k
    e_ = f_.index("</defs>") + 7  # 속표지: 앞표지의 글자만 남색으로 흰 종이에 옮긴다
    t_ = f_[:e_] + "".join(re.findall(r'<use data-text="[^>]*/>', f_[e_:])).replace("#e6ebe8", "#1f3f66") + "</svg>"
    S = dict(front=f_ + ed("#e6ebe8"), inside=K.inside(C), about=K.about(), back=b_ + K.LABEL, title='<div style="position:absolute;left:50.4mm;top:0;height:297mm;border-left:.3mm solid #1f3f66"></div>' + t_ + ed("#1f3f66") + f'<img src="{A}/leejae-logo-bubble-black.png" style="position:absolute;right:19mm;bottom:19mm;width:18.5mm">')
    def one(k): save(O / f"c-{k}.html", f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>표지</title><link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet"><style>{css}{K.CSS}</style><body>' + (S[k] if "<section" in S[k] else f'<section class="pg" style="padding:0">{S[k]}</section>') + "</body></html>")
    with ThreadPoolExecutor(5) as ex: list(ex.map(one, S))
    CV = {k: fitz.open(O / f"c-{k}.pdf") for k in S}; assert all(len(d) == 1 for d in CV.values()), {k: len(d) for k, d in CV.items()}
    cov = CV["title"]
    r_ = CV["front"][0].rect; sp = fitz.open()  # 펼침 A3: 바깥면(뒤 + 앞), 안쪽 면(앞 뒷면 + 뒤 안쪽)
    for l, q in (("back", "front"), ("inside", "about")):
        p = sp.new_page(width=r_.width * 2, height=r_.height); p.show_pdf_page(r_, CV[l], 0); p.show_pdf_page(r_ + (r_.width, 0, r_.width, 0), CV[q], 0)
    sp.save(O / "spread.pdf", garbage=4, deflate=True)

# 4) 묶기
pg = fitz.open(O / "pages.pdf"); W = {c["w"]: fitz.open(O / f'w{c["w"]}.pdf') for c in C}
if len(pg) != 4 + 8 + sum(c["wr"] for c in C): BAD.append(f"앞붙이 쪽수 {len(pg)}")
B = fitz.open(); add = lambda d, i: B.insert_pdf(d, from_page=i, to_page=i)
add(cov, 0)
for i in range(3): add(pg, i)
k = 3
for c in C:
    d = W[c["w"]]
    if len(d) != 1 + c["body"] + len(c["ans"]) + (ADV and c["w"] == 1): BAD.append(f'{c["w"]}장 쪽수 {len(d)}')
    if "OVERFLOW" in d.metadata["title"]: BAD.append(d.metadata["title"])
    add(pg, k); B.insert_pdf(d, from_page=1, to_page=c["body"]); B.insert_pdf(pg, from_page=k + 1, to_page=k + c["wr"]); k += 1 + c["wr"]
Z = fitz.open() if ADV else B
Z.insert_pdf(pg, from_page=k, to_page=k)
for c in C: Z.insert_pdf(W[c["w"]], from_page=1 + c["body"])
if ADV:
    Z.set_toc([[1, "정답과 해설", 1]] + [[1, f'{c["w"]}장 {c["topic"]}', c["ap"]] for c in C]); Z.set_metadata(dict(title=f"{NAME} 정답과 해설", author="이재,영어"))
    Z.save(O / "answer.pdf", garbage=4, deflate=True, use_objstms=1)
if not ADV:
    if len(B) % 2 == 0: B.new_page(width=cov[1].rect.width, height=cov[1].rect.height)
    add(cov, 1)
# 쓰는 법의 견본 쪽
mm = 72 / 25.4; SM = [(W[1], 3), (W[2], 1), (W[6], 3), (pg, 4)] if ADV else [(W[1], i) for i in (1, 2, 3, 17)]
boxes = sorted([x["rect"] for x in B[1].get_drawings() if abs(x["rect"].width - 44 * mm) < 2 and abs(x["rect"].height - 62.2 * mm) < 2], key=lambda r: (round(r.y0), r.x0))
uniq = [r for i, r in enumerate(boxes) if i == 0 or abs(r.x0 - boxes[i-1].x0) + abs(r.y0 - boxes[i-1].y0) > 5]
if len(uniq) != 4: BAD.append(f"견본 상자 {len(uniq)}")
for r, (a, i) in zip(uniq, SM): B[1].show_pdf_page(r, a, i)
# 차례 링크와 책갈피
goto = [(3, c["open"], str(c["open"])) for c in C] + [(3, u["p"], str(u["p"])) for c in C for u in c["us"]] + ([] if ADV else [(3, AO, str(AO))])
for p, to, t in goto:
    page = B[p - 1]; hit = [w for w in page.get_text("words") if w[4] == t and w[1] < 780 and min(abs(w[2] - 282), abs(w[2] - 544)) < 6]  # 두 단의 오른쪽 끝에 있는 쪽 번호만
    if len(hit) != 1: BAD.append(f"차례 링크 {t}: {len(hit)}"); continue
    x0, y0, x1, y1 = hit[0][:4]; page.insert_link(dict(kind=fitz.LINK_GOTO, page=to - 1) | {"from": fitz.Rect(x1 - 230, y0 - 2, x1, y1 + 2)})
toc = [[1, "차례", 3]]
for c in C: toc += [[1, f'{c["w"]}장 {c["topic"]}', c["open"]]] + [[2, f'{u["no"]:02d} {html.unescape(u["t"])}', u["p"]] for u in c["us"]]
B.set_toc(toc + ([] if ADV else [[1, "정답과 해설", AO]])); B.set_metadata(dict(title=f"{NAME} (문법과 서술형)", author="이재,영어"))
if ADV:  # 표지 한 장이 끝나고 다음 장부터 본문이 시작된다
    for i, k in enumerate(("front", "inside")): B.insert_pdf(CV[k], start_at=i)
    for k in ("about", "back"): B.insert_pdf(CV[k])
    B.set_page_labels([dict(startpage=0, prefix="표지 ", style="D", firstpagenum=1), dict(startpage=2, prefix="", style="D", firstpagenum=1), dict(startpage=2 + LAST, prefix="표지 ", style="D", firstpagenum=3)])
B.save(O / "book.pdf", garbage=4, deflate=True, use_objstms=1)

# 5) 검사: 내지 글자·자리가 주차 완성본과 같은지(단원 번호·꼬리말 제외), 쪽 번호가 실제 쪽과 같은지
B = fitz.open(O / "book.pdf")
if ADV:
    if len(B) != LAST + 4 or len(B) % 2: BAD.append(f"표지까지 {len(B)}쪽")
    for p, to, t in goto:
        if not any(l.get("page") == to + 1 for l in B[p + 1].get_links()): BAD.append(f"차례 링크 {t} 자리")
    for l, t, p in B.get_toc():
        if p < 3 or p > LAST + 2: BAD.append(f"책갈피 {t} {p}")
    B.select(range(2, LAST + 2))
if len(B) != LAST: BAD.append(f"전체 {len(B)}쪽, 예상 {LAST}")
Z = fitz.open(O / "answer.pdf") if ADV else B
if ADV and len(Z) != ANS: BAD.append(f"정답지 {len(Z)}쪽, 예상 {ANS}")
def words(p, num): return sorted((w[4], round(w[0]), round(w[1])) for w in p.get_text("words") if w[1] < 795 and not (w[3] < 95 and w[0] < 110 and w[4].isdigit()))
n = 0
for c in C:
    d = fitz.open(D / f'{SRC} {c["w"]}주차 완성.pdf')
    for i in range(1, len(d)):
        q = c["open"] + i if i <= c["body"] else c["ap"] + i - c["body"] - 1; n += 1
        T = B if i <= c["body"] else Z
        if ADV and c["w"] == 1 and i == c["body"]: T, q = Z, c["ap"] + len(c["ans"])  # 채운 어법 포인트 표는 정답지에 있다
        x, y = words(d[i], 0), words(T[q - 1], 0)
        if ADV and c["w"] == 1 and i == len(d) - 1: x = [t for t in x if t[0] in {s[0] for s in y}]  # 뺀 "표지 빈칸" 줄
        if [t[0] for t in x] != [t[0] for t in y] or any(abs(s[1] - t[1]) + abs(s[2] - t[2]) > 3 for s, t in zip(x, y)): BAD.append(f'{c["w"]}주차 {i+1}쪽 ≠ {q}쪽')
        if d[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples != T[q - 1].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples:
            e = sum(abs(s - t) > 40 for s, t in zip(d[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples, T[q - 1].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples))
            if e > (150 if ADV and c["w"] == 1 and i == len(d) - 1 else 30): BAD.append(f"{q}쪽 모양 다름 {e}")
no_foot = {1, AO} - ({AO} if ADV else set()) | (set() if ADV else {LAST}) | ({pn} if not ADV and pn < LAST else set()) | {c["open"] for c in C}
for i, p in enumerate(B, 1):
    f = [w[4] for w in p.get_text("words") if w[1] > 795 and w[0] > 500]
    if i not in no_foot and f != [str(i)]: BAD.append(f"{i}쪽 쪽 번호 {f}")
if ADV:
    for i, p in enumerate(Z, 1):
        f = [w[4] for w in p.get_text("words") if w[1] > 795 and w[0] > 500]
        if i > 1 and f != [str(i)]: BAD.append(f"정답지 {i}쪽 쪽 번호 {f}")
    for i, p in enumerate(B, 1):  # 책에 정답이 남지 않았는지
        if re.search(r"정답\s*해설|정답과 해설", p.get_text()): BAD.append(f"{i}쪽에 정답 표시")
    print("정답지", len(Z), "쪽")
for c in C:
    for u in c["us"]:
        t = B[u["p"] - 1].get_text(); 
        if f'{u["no"]:02d}' not in t.split("\n")[:4] or not (ADV and c["w"] == 1) and "개념" not in t and "실전" not in t: BAD.append(f'단원 {u["no"]} 자리')
print(len(B), "쪽, 대조", n, "쪽 | 문제", len(BAD), *BAD[:20], sep="\n" if BAD else " ")
