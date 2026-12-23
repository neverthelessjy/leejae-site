# Secret 문법과 서술형: python build.py week01 → week01/secret.html (그다음 promo/render.ps1 <html> pdf)
import re, sys, pathlib
HERE = pathlib.Path(__file__).parent
W = HERE / sys.argv[1]; sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
from data import WEEK, TOPIC, UNITS
A = "../../../promo/assets"
CSS = """
@font-face{font-family:NK;font-weight:400;src:url(A/fonts/NotoSansKR-400.ttf)}
@font-face{font-family:NK;font-weight:500;src:url(A/fonts/NotoSansKR-500.ttf)}
@font-face{font-family:NK;font-weight:700;src:url(A/fonts/NotoSansKR-700.ttf)}
@font-face{font-family:NK;font-weight:900;src:url(A/fonts/NotoSansKR-900.ttf)}
@page{size:A4;margin:0}
:root{--acc:#8a1c2c;--ink:#1c1b19;--mute:#66615b;--line:#cfc9c1;--soft:#f7f4ee}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:NK,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;break-after:page;padding:15mm 18mm 20mm;display:flex;flex-direction:column}
.pg:last-child{break-after:auto}
.en{font-family:"Times New Roman",serif;word-break:normal}
.acc{color:var(--acc)}
.wm{position:absolute;left:50%;top:50%;width:62mm;transform:translate(-50%,-50%);opacity:.04}
.head{display:flex;align-items:flex-end;gap:4mm;padding-bottom:3mm;border-bottom:1.1mm solid var(--acc)}
.head .n{font:700 34pt/.8 "Times New Roman",serif;color:var(--acc)}
.head h1{font-size:19pt;font-weight:900;line-height:1.05;letter-spacing:-.02em}
.head .w{margin-left:auto;font-size:8.5pt;color:var(--mute);white-space:nowrap}
.foot{position:absolute;left:18mm;right:18mm;bottom:9mm;display:flex;justify-content:space-between;font-size:7.5pt;color:var(--mute)}
.foot b{color:var(--ink);font-size:9pt}
.lead{font-size:10pt;line-height:1.6;margin:4mm 0 4.5mm}
h2{font-size:12pt;font-weight:900;display:flex;align-items:baseline;gap:2.5mm}
h2 small{font-size:8.8pt;font-weight:500;color:var(--mute)}
.warm{background:var(--soft);padding:5mm 6mm 5.5mm;border-radius:1.5mm}
.warm .i{display:grid;grid-template-columns:6mm 1fr;margin-top:3mm;font-size:11.3pt;line-height:1.5}
.num{font:700 12pt/1.4 "Times New Roman",serif;color:var(--acc)}
.fix{display:flex;align-items:flex-end;gap:2mm;font:500 8.2pt NK;color:var(--mute);height:8.5mm}
.fix i{flex:0 0 42mm;border-bottom:.6pt solid #8f8980}
.gl{font:400 8pt NK;color:var(--mute);margin-left:auto}
.pts{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;padding-top:2mm}
.pt{display:grid;grid-template-columns:9mm 1fr}
.pt .k{width:6mm;height:6mm;border-radius:50%;background:var(--ink);color:#fff;font-size:9pt;font-weight:700;text-align:center;line-height:5.8mm}
.pt h3{font-size:12.5pt;font-weight:700;line-height:1.35}
.pt p{font-size:10pt;line-height:1.7;color:#3b3834;margin-top:1mm}
.ex{font-size:12.5pt;line-height:2.1;margin-top:1.5mm}
.ex .s1{font-weight:700;border-bottom:1.6pt solid var(--acc)}
.ex .m{color:#8c867e}
.bl{display:inline-block;min-width:27mm;height:6.4mm;border-bottom:.7pt solid var(--ink);vertical-align:baseline;font:700 7pt/6mm NK;color:var(--acc);text-align:left;background:#fbf1f1;padding-left:1mm}
table.r{border-collapse:collapse;margin-top:2.5mm;font-size:9.4pt;width:128mm}
.r td{border-top:.5pt solid var(--line);border-bottom:.5pt solid var(--line);padding:1.7mm 2.5mm}
.warn{border-top:.7pt solid var(--ink);border-bottom:.7pt solid var(--ink);padding:3.5mm 0;font-size:9.6pt;line-height:1.9;display:grid;grid-template-columns:15mm 1fr}
.warn>b{color:var(--acc);font-weight:900}
.ask{font-size:9.6pt;font-weight:500;line-height:1.6;margin-top:2.5mm}
.cond{display:inline-block;font-size:8.6pt;color:var(--mute);margin-top:.8mm}
.items{flex:1;display:flex;flex-direction:column;justify-content:space-between;padding-top:5mm}
.it{display:grid;grid-template-columns:8mm 1fr}
.it .q{font-size:12pt;line-height:1.55}
.it .q u{text-decoration:none;border-bottom:1.3pt solid var(--acc);font-weight:700}
.src{font:400 7.6pt NK;color:var(--mute);margin-left:1.5mm;white-space:nowrap}
.hard{font:700 7.6pt NK;color:var(--acc);white-space:nowrap;margin-left:1.5mm}
.ans{display:flex;align-items:flex-end;gap:2mm;font-size:8.4pt;color:var(--mute);height:9.5mm}
.ans i{flex:1;border-bottom:.6pt solid #8f8980}
.ox{font-size:12pt;letter-spacing:2.5mm;color:#8c867e;margin:0 2mm 0 5mm;line-height:1}
.ko{font-size:10pt;line-height:1.6;font-weight:500}
.wd{font-size:10.5pt;line-height:1.5;background:var(--soft);padding:1.6mm 3mm;margin-top:1.6mm;border-radius:1mm}
.wr{display:flex;align-items:flex-end;gap:1.5mm;font-size:12pt;line-height:1;min-height:9.6mm;padding-top:3mm}
.wr i{flex:1;border-bottom:.6pt solid #8f8980;height:5mm}
.ah{font-size:10.5pt;font-weight:900;border-bottom:.7pt solid var(--ink);padding-bottom:1.2mm;margin-bottom:2mm}
.cols{column-count:2;column-gap:9mm;column-fill:auto;height:232mm;margin-top:5mm}
.a{break-inside:avoid;display:grid;grid-template-columns:6mm 1fr;font-size:8.5pt;line-height:1.62;margin-bottom:2.6mm}
.a .num{font-size:10pt;line-height:1.35}
.a b.v{font-size:9pt}.a .en{font-size:10.2pt;line-height:1.4;font-weight:700}
.a p{color:#4b4742}
.gap{height:3mm}
.cv{background:#f6f1ec;padding:80px 84px 80px 150px;font-family:NK}
.cv .top{display:flex;justify-content:space-between;align-items:flex-end;font:700 14px "Times New Roman",serif;letter-spacing:.1em;padding-bottom:20px;border-bottom:2px solid var(--ink)}
.jua{font-family:Jua,sans-serif;font-weight:400}
.cv .top .jua{font-size:34px;line-height:1;color:var(--acc);letter-spacing:0}
.cv .mid{flex:1;display:flex;flex-direction:column;justify-content:center}
.cv .bot{display:flex;justify-content:space-between;align-items:flex-end}
.cv .bot .jua{font-size:30px;line-height:1.5}
""".replace("url(A", f"url({A}")
wm = f'<img class="wm" src="{A}/leejae-logo-bubble-black.png">'
def tx(s):
    s = re.sub(r"__(.+?)__", r"<u>\1</u>", s)
    s = re.sub(r"<(s1|m)>(.+?)</\1>", r'<span class="\1">\2</span>', s)
    return re.sub(r"\{(\d)\}", r'<span class="bl">\1</span>', s)
pn = 0
def page(body, u=None, name=""):
    global pn; pn += 1
    foot = f'<div class="foot"><span>Secret 문법과 서술형 · {WEEK}주차 {TOPIC}</span><b>{pn}</b></div>'
    return f'<section class="pg">{wm}{body}{foot}</section>'
def head(u, name): return f'<div class="head"><span class="n">{u["no"]:02d}</span><h1>{u["title"]}</h1><span class="w">{name}</span></div>'
gl = lambda g: f'<span class="gl">* {g}</span>' if g else ""
meta = lambda s, h: (f'<span class="src">{s}</span>' if s else "") + ('<span class="hard">고난도</span>' if h else "")
def concept(u):
    b = head(u, "개념") + f'<p class="lead">{u["lead"]}</p><div class="warm"><h2>먼저 풀어 보기 <small>{u["warm_ask"]}</small></h2>'
    for i, (s, g) in enumerate(u["warm"], 1):
        b += f'<div class="i"><span class="num">{i}</span><div><span class="en">{s}</span><div class="fix"><i></i>→<i></i>{gl(g)}</div></div></div>'
    b += '</div><div class="pts">'
    for i, p in enumerate(u["points"], 1):
        t = ""
        if "table" in p:
            t = '<table class="r">' + "".join("<tr>" + (f'<td rowspan="{len(p["table"])}">{r[0]}</td>' if r[0] else "") + "".join(f"<td>{tx(c)}</td>" for c in r[1:]) + "</tr>" for r in p["table"]) + "</table>"
        b += f'<div class="pt"><span class="k">{i}</span><div><h3>{p["t"]}</h3><p>{p["d"]}</p>{t}<div class="ex en">{tx(p["ex"])}</div></div></div>'
    w = u["warn"]
    return page(b + f'<div class="warn"><b>주의</b><div><b>{w[0]}</b>{tx(w[1])}<br><span class="en" style="font-size:11.5pt">{w[2]}</span></div></div></div>')
def test1(u):
    b = head(u, "Test 1 · 어법") + f'<p class="ask">{u["t1_ask"]}</p><div class="items">'
    for i, (s, src, g, h, *_ ) in enumerate(u["t1"], 1):
        b += f'<div class="it"><span class="num">{i}</span><div><div class="q en">{tx(s)}{meta(src,h)}</div><div class="ans">{u["cue"]}<i></i><span class="ox">◯✕</span>고치기<i></i></div>{"<div style=text-align:right>"+gl(g)+"</div>" if g else ""}</div></div>'
    return page(b + "</div>")
def test2(u):
    b = head(u, "Test 2 · 조건 영작") + f'<p class="ask">{u["t2_ask"]} <span class="cond">조건: {u["t2_cond"]}</span></p><div class="items">'
    for i, (k, w, f, src, g, h, *_ ) in enumerate(u["t2"], 1):
        rows = "".join('<div class="wr en">' + ("" if j else "→ ") + "".join("<i></i>" if x == "___" else f"<span>{x.strip()}</span>" if x.strip() else "" for x in re.split(r"(___)", r)) + "</div>" for j, r in enumerate(f.split("|")))
        b += f'<div class="it"><span class="num">{i}</span><div><div class="ko">{k}{meta(src,h)}</div><div class="wd en">{w}</div>{rows}{"<div style=text-align:right;margin-top:1mm>"+gl(g)+"</div>" if g else ""}</div></div>'
    return page(b + "</div>")
def answers(u):
    b = head(u, "정답과 해설") + '<div class="cols"><div class="ah">개념</div>'
    b += f'<div class="a"><span></span><div><b class="v">빈칸</b> ' + " · ".join(f'<span class="acc">{i}</span> {x}' for i, x in enumerate(u["blanks"], 1)) + "<br><b class=v>먼저 풀어 보기</b> " + " · ".join(f'<span class="acc">{i}</span> {x}' for i, x in enumerate(u["warm_ans"], 1)) + '</div></div><div class="gap"></div><div class="ah">Test 1 어법</div>'
    for i, t in enumerate(u["t1"], 1): b += f'<div class="a"><span class="num">{i}</span><div><b class="v">{t[4]}</b><br>{t[5]}<p>{t[6]}</p></div></div>'
    b += '<div class="gap"></div><div class="ah">Test 2 조건 영작</div>'
    for i, t in enumerate(u["t2"], 1): b += f'<div class="a"><span class="num">{i}</span><div><span class="en">{t[6]}</span><br>{t[7]}</div></div>'
    return page(b + '<p style="font-size:7.5pt;color:#66615b;margin-top:4mm">문항 출처: RANK 77 고등 영어 서술형(쎄듀)</p></div>')
logo = f'<img src="{A}/leejae-logo-bubble-black.png" style="width:78px;display:block">'
cover = f'''<section class="pg cv"><div class="top"><span>GRAMMAR &amp; WRITING</span><span class="jua">{WEEK}주차</span></div>
<div class="mid jua"><span class="acc" style="font-size:150px;line-height:1.05">Secret</span><span style="font-size:112px;line-height:1.2">문법과</span><span style="font-size:112px;line-height:1.2">서술형</span></div>
<div class="bot"><div class="jua">틀린 곳을 찾고,<br>바르게 쓴다.</div>{logo}</div></section>'''
html = "".join(concept(u) + test1(u) + test2(u) for u in UNITS) + "".join(answers(u) for u in UNITS)
(W / "secret.html").write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형 {WEEK}주차</title><link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet"><style>{CSS}</style><body>{cover}{html}</body></html>', encoding="utf-8")
