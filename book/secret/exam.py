# 실력편 기출 주차: python exam.py week-adv01 → exam.html·exam.pdf 생성 후 넘침·문항·출처 검사. 원고는 weekNN/data.py(저장소에 없음, 드라이브 제작파일에 있음)
import re, sys, pathlib, subprocess, importlib.util, html
HERE = pathlib.Path(__file__).parent; A = "../../../promo/assets"
from make import ex
wk = sys.argv[1]
spec = importlib.util.spec_from_file_location("data", HERE / wk / "data.py"); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
def tx(s):
    s = re.sub(r"<(\[\d\]|[①-⑳ⓐ-ⓩ])\|(.+?)>", r'<span class="mk">\1</span><u>\2</u>', s)
    s = re.sub(r"\[(\([A-Z]\))\|(.+?)\]", r'<span class="mk">\1</span><span class="bx">\2</span>', s)
    s = re.sub(r"_{4,}(?:(\([A-Z]\))_{4,})?", lambda m: f'<span class="hole">{m[1] or ""}</span>', s)
    s = re.sub(r"__(.+?)__", r"<u>\1</u>", s); s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
wm = f'<img class="wm" src="{A}/leejae-logo-bubble-black.png">'
page = lambda b, c="": f'<section class="pg {c}">{wm}{b}<div class="foot"><span>Secret 문법과 서술형 실력편 · {d.WEEK}주차 {d.TOPIC}</span><b></b></div></section>'
head = lambda n, t, a, z: f'<div class="head"><span class="unit">{"UNIT" if n else ""}</span><span class="n">{n}</span><h1>{t}</h1><div class="badge"><b>{a}</b><span>{z}</span></div></div>'
C = "①②③④⑤"; q = 0; H = ""; SRC = []; UQ = []
OX = '<span class="ox"><b>O</b><b>X</b></span>'
def rows(R):
    two = len(R) > 5
    return f'<div class="rw {"two2" if two else ""}">' + "".join(f'<div class="ans"><em>{x}</em>{OX}고치기<i></i>{"" if two else "이유<i class=w></i>"}</div>' for x in R) + "</div>"
def quest(x, u):
    global q; q += 1; UQ[-1].append(q); SRC.append((q, u["ex"], x["no"], x.get("pt", "")))
    b = f'<div class="qs"><div class="qh"><span class="big">{q}</span><div><span class="sc">{u["ex"]} {x["no"]}{" · " + x["pt"] if x.get("pt") else ""}</span><p>{x["q"]}</p></div></div>'
    if "sents" in x: b += '<div class="st en">' + "".join(f"<div><span>{C[i]}</span><span>{tx(s)}</span></div>" for i, s in enumerate(x["sents"])) + "</div>"
    if "ch" in x: b += f'<div class="ch en {"c1" if x.get("ch1") else ""}">' + "".join(f"<span>{C[i]} {s}</span>" for i, s in enumerate(x["ch"])) + "</div>"
    if "table" in x: b += '<table class="tb en">' + "".join("<tr><td>" + (C[i - 1] if i else "") + "</td>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for i, r in enumerate(x["table"])) + "</table>"
    if "fill" in x: b += "".join(f'<div class="fl en"><b>{a}</b>' + "".join(f"<span>{c}</span>" for c in l) + "</div>" for a, l in x["fill"])
    if x.get("one"): b += '<div class="rw"><div class="ans">틀린 부분<i></i>→ 고치기<i></i></div></div>'
    if "abc" in x: b += '<div class="rw">' + "".join(f'<div class="ans"><em>{a}</em>고른 말<i></i>이유<i class=w></i></div>' for a in x["abc"]) + "</div>"
    if "rows" in x: b += rows(x["rows"])
    return b + "</div>"
NB = '<div class="nb"><h3>필기</h3><div></div></div>'
for n, u in enumerate(d.U, 1):
    UQ.append([]); P = "".join(f"<p>{tx(l)}</p>" for l in u["parts"][0]["p"].split("\n")); Q = u["parts"][1:]
    if u["spread"]:
        note = f'<p class="nt">{u["note"]}</p>' if u.get("note") else ""
        H += page(head(f"{n:02d}", u["t"], "기출", "지문") + f'<div class="fit"><span class="sc">{u["ex"]} {u["rng"]}</span><div class="ps en">{P}</div></div>{note}', "read")
        H += page(head(f"{n:02d}", u["t"], "기출", "문항") + '<div class="qq">' + "".join(quest(x, u) for x in Q) + NB + "</div>", "ask1")
    else:
        a = quest(Q[0], u); i = a.index("</div></div>", a.index('class="qh"')) + 12
        a = a[:i] + f'<div class="ps en">{P}</div>' + a[i:]
        H += page(head(f"{n:02d}", u["t"], "기출", "어법") + '<div class="qq">' + a + "".join(quest(x, u) for x in Q[1:]) + NB + "</div>", "ask1")
assert q == len(d.A) and len(d.K) == len(d.V) == len(d.U)
b = head("", "기출이 물은 어법 포인트", "정리", d.TOPIC) + '<p class="lead">문제를 모두 푼 뒤에 본다. 예문은 기출 문장을 바르게 고친 것이다.</p><table class="sm1"><tr><td>포인트</td><td>확인할 것</td><td>기출 문장</td><td>문항</td></tr>'
b += "".join(f'<tr><td>{a}</td><td>{r}</td><td class="en">{tx(e)}</td><td>{m}</td></tr>' for a, r, e, m in d.SUM) + '</table><h2 class="so">문항 출처</h2><table class="sm1 s2"><tr><td>문항</td><td>시험</td><td>원본 번호</td><td>배점</td></tr>'
H += page(b + "".join(f"<tr><td>{a}</td><td>{e}</td><td>{m}</td><td>{p or '표시 없음'}</td></tr>" for a, e, m, p in SRC) + "</table>", "sum")
L = ""
for n, u in enumerate(d.U, 1):
    for j, k in enumerate(UQ[n - 1]):
        a, W = d.A[k - 1]; s = SRC[k - 1]
        L += "<div>" + (f'<div class="ah">{n:02d} {u["t"]}</div>' if j == 0 else "") + f'<div class="a"><span class="num">{k}</span><div><b class="v">{a}</b><span class="s0">{s[1]} {s[2]}</span>' + "".join(f'<div class="y">{tx(w)}</div>' for w in W) + "</div></div></div>"
    if n in d.X: L += f'<div><div class="a"><span></span><div class="xx">{d.X[n]}</div></div></div>'
    L += f'<div><div class="a"><span></span><div><b class="v">어휘</b> {d.V[n - 1].replace(" / ", " <i>/</i> ")}</div></div></div>'
    ks = []
    for l in d.K[n - 1].split("\n"):  # 긴 해석은 네 문장씩 나눠 단을 고르게 채운다
        z = re.split(r"(?<=다\.) (?=[^”’])", l); ks += [" ".join(z[i:i + 4]) for i in range(0, len(z), 4)]
    for j, l in enumerate(ks): L += f'<div><div class="a k"><span></span><p>{"<b class=v>해석</b> " if j == 0 else ""}{l}</p></div></div>'
L += f'<div><div class="a"><span></span><div>표지 빈칸: {d.COVERANS}</div></div></div>'
T = page(head("", "정답과 해설", "정답", "해설") + f'<div class="two"><div></div><div></div></div><div class="pool">{L}</div>', "answers")
cover = f'''<section class="pg cv"><div class="up"><div class="top"><span>GRAMMAR &amp; WRITING</span><span class="jua wk">실력편 {d.WEEK}주차</span></div>
<div class="jua t1"><i>S</i>ecret</div><div class="jua t2">문법과 서술형</div><div class="ex en">{ex(d.COVER)}</div></div><div class="band jua">학교 기출로 확인한다.</div>
<div class="dn"><div class="toc">{"".join(f"<div><span>{i:02d}</span>{u['t']}<small>{u['toc']}</small></div>" for i, u in enumerate(d.U, 1))}</div><img src="{A}/leejae-logo-bubble-black.png" style="width:25mm;display:block"></div></section>'''
css = (HERE / "style.css").read_text(encoding="utf-8").replace("url(A", f"url({A}") + (HERE / "exam.css").read_text(encoding="utf-8")
pre = """document.fonts.ready.then(()=>{const mm=96/25.4;let bad='';document.querySelectorAll('.fit').forEach(f=>{const p=f.querySelector('.ps');let z=17;p.style.fontSize=z+'px';
while(f.scrollHeight>f.clientHeight+1&&z>12){z-=.2;p.style.fontSize=z+'px'}let l=1.62;while(l<2.15){p.style.lineHeight=l+.03;if(f.scrollHeight>f.clientHeight+1){p.style.lineHeight=l;break}l+=.03}if(f.scrollHeight>f.clientHeight+1)bad+=' 지문';document.title+=' '+(z*.75).toFixed(1)+'pt'});
document.querySelectorAll('.ask1').forEach((p,i)=>{const n=p.querySelector('.nb'),h=n.offsetHeight/mm;if(p.querySelector('.qq').scrollHeight>p.querySelector('.qq').clientHeight+1)bad+=' 문항쪽'+(i+1);else if(h<16)n.remove()});
document.querySelectorAll('.sum').forEach(p=>{if(p.lastElementChild.previousElementSibling.getBoundingClientRect().bottom>p.getBoundingClientRect().bottom-16*mm)bad+=' 정리'});if(bad)document.title+=' 넘침'+bad});"""
out = HERE / wk / "exam.html"
out.write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형 실력편 {d.WEEK}주차</title><link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet"><style>{css}</style><body>{cover}{H}{T}<script>{pre}</script><script>{(HERE / "layout.js").read_text(encoding="utf-8")}</script></body></html>', encoding="utf-8")
subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "../../promo/render.ps1"), str(out), "pdf"], stdout=subprocess.DEVNULL, check=True)
import pymupdf
sys.stdout.reconfigure(encoding="utf-8")
o = pymupdf.open(out.with_suffix(".pdf")); N = lambda s: re.sub(r"[^A-Za-z0-9가-힣]", "", html.unescape(re.sub(r"<[^>|]*>", "", s)))
body = N("".join(p.get_text() for p in o)); miss = 0
for u in d.U:
    for x in u["parts"]:
        for s in x.get("p", "").split("\n") + [x.get("q", "")] + x.get("sents", []) + x.get("ch", []) + ([u["ex"] + x["no"]] if "no" in x else []):
            if N(s) not in body: miss += 1; print("PDF에 없음", s[:80])
print(len(o), "쪽 |", o.metadata["title"], "| 문항", q, "| 빠짐", miss)
