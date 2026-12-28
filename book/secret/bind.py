# 1~8주차 완성본을 한 권으로 묶는다: python bind.py  → bind/book.pdf (끝에 "문제 0"이 나와야 한다)
# 표지는 드라이브의 "Secret 문서 교재 표지 (앞뒤).pdf"를 그대로 쓰고, 내지는 weekNN/secret.html에서 단원 번호·쪽 번호·꼬리말만 바꾼다.
import re, json, pathlib, subprocess, html
from concurrent.futures import ThreadPoolExecutor
import pymupdf as fitz
H = pathlib.Path(__file__).parent.resolve(); O = H / "bind"; O.mkdir(exist_ok=True)
D = pathlib.Path.home() / "내 드라이브(neverthelessjy@gmail.com)/16.교재작업/Secret 문법과 서술형/Secret 문서 기본편"
cov = fitz.open(D / "Secret 문서 교재 표지 (앞뒤).pdf")
N = range(1, 9); BAD = []
def save(f, s):  # 내용이 그대로면 PDF를 다시 뽑지 않는다
    if f.exists() and f.with_suffix(".pdf").exists() and f.read_text(encoding="utf-8") == s: return
    f.write_text(s, encoding="utf-8"); render(f)
def render(f): subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(H / "../../promo/render.ps1"), str(f), "pdf"], check=True, stdout=subprocess.DEVNULL)

# 1) 주차별 쪽 구성 읽기와 쪽 번호 배정: 앞붙이 4쪽, 장마다 장 표지(홀수 쪽) + 본문 + 오답 정리
C, pn, off = [], 5, 0
for w in N:
    src = (H / f"week{w:02d}/secret.html").read_text(encoding="utf-8"); d = fitz.open(H / f"week{w:02d}/secret.pdf")
    topic = re.search(r"서술형 · \d주차 ([^<]+)</span>", src)[1]
    us = []; ans = []
    for i in range(1, len(d)):
        x = [s for s in d[i].get_text().split("\n") if s.strip()]
        no = int(x[1])
        if "정답" in x[3:5]: ans.append(i)
        elif no > len(us): us.append(dict(no=off + no, first=i))
    tt = re.findall(r'<span class="n">(\d\d)</span><h1>(.+?)</h1>', src); names = dict((int(a), b) for a, b in tt)
    for j, u in enumerate(us, 1): u["t"] = names[j]
    c = dict(w=w, topic=topic, src=src, off=off, us=us, ans=ans, body=len(d) - 1 - len(ans), open=pn); C.append(c)
    assert pn % 2 == 1 and c["body"] % 2 == 0 and len(ans) == len(us), w
    for u in us: u["p"] = pn + u["first"]
    pn += 1 + c["body"] + 1; off += len(us)
AO = pn; pn += 1
for c in C:
    c["ap"] = pn; pn += len(c["ans"])
LAST = pn if pn % 2 == 0 else pn + 1
print("정답", AO, "뒤표지", LAST)

# 2) 주차별 내지
def week(c):
    s = c["src"].replace(f'Secret 문법과 서술형 · {c["w"]}주차 ', f'Secret 문서 · {c["w"]}장 ')
    s = re.sub(r'<span class="n">(\d\d)</span>', lambda m: f'<span class="n">{int(m[1]) + c["off"]:02d}</span>', s)
    P = [0] + [c["open"] + i for i in range(1, c["body"] + 1)] + [c["ap"] + i for i in range(len(c["ans"]))]
    s = s.replace("</body>", f'<script>document.fonts.ready.then(()=>{{const P={json.dumps(P)};document.querySelectorAll(".pg").forEach((p,i)=>{{const b=p.querySelector(".foot b");if(b)b.textContent=P[i]}})}})</script></body>')
    f = O / f'w{c["w"]}.html'; save(f, s)

# 3) 앞붙이·장 표지·오답 정리·정답 표지
svg = cov[0].get_svg_image(text_as_path=True)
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
logo = f'<img class="logo" src="{A}/leejae-logo-bubble-black.png">'
# 표지 그림에서 끈과 단추(첫 그림자 선 ~ 세로선 앞)만 가져와 장 표지의 봉투에 얹는다
rows_ = svg[svg.index("</defs>"):].split("\n"); i0 = next(i for i, l in enumerate(rows_) if 'stroke="#071a12"' in l); i1 = next(i for i, l in enumerate(rows_) if "M190 0H191" in l)
STR = "".join(l for l in rows_[i0:i1] if l.startswith("<path"))
FOLD = f'<svg class="fold" viewBox="0 0 594.96 841.92" preserveAspectRatio="none"><path d="M0 570L37.5 611.25H558L595.5 570V842.25H0Z" fill="#17402f"/><path d="M0 570L37.5 611.25H558L595.5 570" fill="none" stroke="#0c261b" stroke-width="2.25"/>{STR}</svg>'
def fold(): return FOLD
def opener(j, no, title, rows):
    rows = rows.replace("′", '<span style="font-family:NK">′</span>')  # 나눔명조에 없는 글자
    return f'<section class="pg f">{fold()}<div class="ln"></div><div class="no">{no}<small>{j}</small></div><h1>{title}</h1><div class="ul"{"" if j else " style=top:70mm"}>{rows}</div>{logo}</section>'
foot = lambda t, n: f'<div class="foot"><span>Secret 문서 · {t}</span><b>{n}</b></div>'
P = []
P.append(f'''<section class="pg p"><h1>이 책을 쓰는 법</h1><p class="s">한 단원은 개념, 필기, Test 순서로 이어진다. 정답과 해설은 책 뒤에 모았다.</p>
<div class="steps"><div class="c"><div class="sh"></div><div><h3><i>1</i>개념</h3><p>‘먼저 풀어 보기’로 아는 것과 모르는 것을 가른다. 그다음 ‘답을 찾는 열쇠’의 빈칸을 채운다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>2</i>필기</h3><p>개념과 마주 보는 쪽이다. 수업 설명을 열쇠 번호에 맞춰 적고, 맨 아래에 내 문장을 쓴다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>3</i>Test</h3><p>어법, 문장 전환, 배열·조건 영작을 푼다. 틀린 곳을 고칠 때는 고친 말까지 적는다.</p></div></div>
<div class="c"><div class="sh"></div><div><h3><i>4</i>정답과 해설</h3><p>정답과 근거를 확인한다. 틀린 문항은 장 끝의 ‘오답 정리’에 옮겨 다시 쓴다.</p></div></div></div>
<div class="mk"><div><span class="hard">고난도</span><span>번호표가 빨간 문항이다. 다른 문항을 먼저 풀고 돌아와도 된다.</span></div>
<div><span class="src">모의 · 수능 · 교과서 · EBS</span><span>문항 끝의 작은 글씨는 그 문장의 출처다. ‘응용’은 원문을 조금 바꾼 문장이다.</span></div>
<div><b class="en" style="font-size:11.5pt"><u style="text-decoration:none;border-bottom:1.2pt solid #c8142f">be</u></b><span>영작 어구에서 빨간 밑줄이 있는 말은 필요하면 모양을 바꿔 쓴다.</span></div></div>{foot("이 책을 쓰는 법", 2)}</section>''')
sec = lambda c: f'<section><h2><span>{c["w"]}장</span><span>{c["topic"]}</span><b>{c["open"]}</b></h2>' + "".join(f'<div class="u"><i>{u["no"]:02d}</i><span>{u["t"]}</span><b>{u["p"]}</b></div>' for u in c["us"]) + "</section>"
P.append(f'<section class="pg p"><h1>차례</h1><div class="toc2"><div>{"".join(map(sec, C[:4]))}</div><div>{"".join(map(sec, C[4:]))}<section><h2><span>정답과 해설</span><b>{AO}</b></h2></section></div></div>{foot("차례", 3)}</section>')
P.append(f'<section class="pg p"><h1>학습 기록표</h1><table class="rec"><colgroup><col style="width:82mm"><col style="width:22mm"><col><col style="width:22mm"></colgroup><tr><th>단원</th><th>푼 날</th><th>틀린 문항</th><th>다시 푼 날</th></tr>' + "".join(f'<tr{" class=k" if j == 0 else ""}><td><i>{u["no"]:02d}</i>{u["t"]}</td><td></td><td></td><td></td></tr>' for c in C for j, u in enumerate(c["us"])) + f'</table>{foot("학습 기록표", 4)}</section>')
for c in C:
    P.append(opener("장", c["w"], c["topic"], "".join(f'<div><i>{u["no"]:02d}</i><span>{u["t"]}</span><b>{u["p"]}</b></div>' for u in c["us"])))
    row = '<div><div class="l">단원 <i></i><br>Test <i></i><br>번호 <i></i></div><div class="r2">틀린 까닭<u style="flex:.8"></u><span style="margin-top:2mm">바르게 다시 쓰기</span><u></u><u></u></div></div>'
    P.append(f'<section class="pg"><div class="head"><span class="unit" style="padding:0 3mm;display:flex;align-items:center;writing-mode:horizontal-tb;font-size:14pt;letter-spacing:0">{c["w"]}장</span><h1 style="padding-left:5mm">오답 정리</h1><div class="badge"><b>복습</b><span>{c["topic"]}</span></div></div><div class="wrg">{row * 5}</div>{foot(f"""{c["w"]}장 {c["topic"]}""", c["open"] + c["body"] + 1)}</section>')
P.append(opener("", "", "정답과 해설", "".join(f'<div><i>{c["w"]}장</i><span>{c["topic"]}</span><b>{c["ap"]}</b></div>' for c in C)))
PAGES = f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문서</title><link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet"><style>{css}</style><body>{"".join(P)}</body></html>'
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: f(), [lambda c=c: week(c) for c in C] + [lambda: save(O / "pages.html", PAGES)]))

# 4) 묶기
pg = fitz.open(O / "pages.pdf"); W = {c["w"]: fitz.open(O / f'w{c["w"]}.pdf') for c in C}
if len(pg) != 4 + 16: BAD.append(f"앞붙이 쪽수 {len(pg)}")
B = fitz.open(); add = lambda d, i: B.insert_pdf(d, from_page=i, to_page=i)
add(cov, 0)
for i in range(3): add(pg, i)
k = 3
for c in C:
    d = W[c["w"]]
    if len(d) != 1 + c["body"] + len(c["ans"]): BAD.append(f'{c["w"]}장 쪽수 {len(d)}')
    if "OVERFLOW" in d.metadata["title"]: BAD.append(d.metadata["title"])
    add(pg, k); B.insert_pdf(d, from_page=1, to_page=c["body"]); add(pg, k + 1); k += 2
add(pg, k)
for c in C: B.insert_pdf(W[c["w"]], from_page=1 + c["body"])
if len(B) % 2 == 0: B.new_page(width=cov[1].rect.width, height=cov[1].rect.height)
add(cov, 1)
# 쓰는 법의 견본 쪽
mm = 72 / 25.4; a = W[1]
boxes = sorted([x["rect"] for x in B[1].get_drawings() if abs(x["rect"].width - 44 * mm) < 2 and abs(x["rect"].height - 62.2 * mm) < 2], key=lambda r: (round(r.y0), r.x0))
uniq = [r for i, r in enumerate(boxes) if i == 0 or abs(r.x0 - boxes[i-1].x0) + abs(r.y0 - boxes[i-1].y0) > 5]
if len(uniq) != 4: BAD.append(f"견본 상자 {len(uniq)}")
for r, i in zip(uniq, (1, 2, 3, 17)): B[1].show_pdf_page(r, a, i)
# 차례 링크와 책갈피
goto = [(3, c["open"], str(c["open"])) for c in C] + [(3, u["p"], str(u["p"])) for c in C for u in c["us"]] + [(3, AO, str(AO))]
for p, to, t in goto:
    page = B[p - 1]; hit = [w for w in page.get_text("words") if w[4] == t and w[1] < 780 and min(abs(w[2] - 282), abs(w[2] - 544)) < 6]  # 두 단의 오른쪽 끝에 있는 쪽 번호만
    if len(hit) != 1: BAD.append(f"차례 링크 {t}: {len(hit)}"); continue
    x0, y0, x1, y1 = hit[0][:4]; page.insert_link(dict(kind=fitz.LINK_GOTO, page=to - 1) | {"from": fitz.Rect(x1 - 230, y0 - 2, x1, y1 + 2)})
toc = [[1, "차례", 3]]
for c in C: toc += [[1, f'{c["w"]}장 {c["topic"]}', c["open"]]] + [[2, f'{u["no"]:02d} {html.unescape(u["t"])}', u["p"]] for u in c["us"]]
B.set_toc(toc + [[1, "정답과 해설", AO]]); B.set_metadata(dict(title="Secret 문서 (문법과 서술형)", author="이재,영어"))
B.save(O / "book.pdf", garbage=4, deflate=True, use_objstms=1)

# 5) 검사: 내지 글자·자리가 주차 완성본과 같은지(단원 번호·꼬리말 제외), 쪽 번호가 실제 쪽과 같은지
B = fitz.open(O / "book.pdf")
if len(B) != LAST: BAD.append(f"전체 {len(B)}쪽, 예상 {LAST}")
def words(p, num): return sorted((w[4], round(w[0]), round(w[1])) for w in p.get_text("words") if w[1] < 795 and not (w[3] < 95 and w[0] < 110 and w[4].isdigit()))
n = 0
for c in C:
    d = fitz.open(D / f'Secret 문법과 서술형 {c["w"]}주차 완성.pdf')
    for i in range(1, len(d)):
        q = c["open"] + i if i <= c["body"] else c["ap"] + i - c["body"] - 1; n += 1
        x, y = words(d[i], 0), words(B[q - 1], 0)
        if [t[0] for t in x] != [t[0] for t in y] or any(abs(s[1] - t[1]) + abs(s[2] - t[2]) > 3 for s, t in zip(x, y)): BAD.append(f'{c["w"]}주차 {i+1}쪽 ≠ {q}쪽')
        if d[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples != B[q - 1].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples:
            e = sum(abs(s - t) > 40 for s, t in zip(d[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples, B[q - 1].get_pixmap(dpi=30, clip=fitz.Rect(0, 95, 595, 795)).samples))
            if e > 30: BAD.append(f"{q}쪽 모양 다름 {e}")
no_foot = {1, AO, LAST} | {c["open"] for c in C}
for i, p in enumerate(B, 1):
    f = [w[4] for w in p.get_text("words") if w[1] > 795 and w[0] > 500]
    if i not in no_foot and f != [str(i)]: BAD.append(f"{i}쪽 쪽 번호 {f}")
for c in C:
    for u in c["us"]:
        t = B[u["p"] - 1].get_text(); 
        if f'{u["no"]:02d}' not in t.split("\n")[:4] or "개념" not in t: BAD.append(f'단원 {u["no"]} 자리')
print(len(B), "쪽, 대조", n, "쪽 | 문제", len(BAD), *BAD[:20], sep="\n" if BAD else " ")
