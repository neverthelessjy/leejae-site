# Secret 문법과 서술형: python build.py week01 → week01/secret.html (그다음 promo/render.ps1 <html> pdf)
import re, sys, pathlib
HERE = pathlib.Path(__file__).parent
W = HERE / sys.argv[1]; sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
from data import WEEK, TOPIC, UNITS, CONTENTS, COVER_EX
A = "../../../promo/assets"
CSS = """
@font-face{font-family:NK;font-weight:400;src:url(A/fonts/NotoSansKR-400.ttf)}
@font-face{font-family:NK;font-weight:500;src:url(A/fonts/NotoSansKR-500.ttf)}
@font-face{font-family:NK;font-weight:700;src:url(A/fonts/NotoSansKR-700.ttf)}
@font-face{font-family:NK;font-weight:900;src:url(A/fonts/NotoSansKR-900.ttf)}
@page{size:A4;margin:0}
:root{--acc:#c8142f;--ink:#141414;--mute:#5f5f5f;--line:#c9c9c9;--soft:#f1f1f0}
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
.fix i{flex:0 0 42mm;border-bottom:.6pt solid #8d8d8d}
.gl{font:400 8pt NK;color:var(--mute);margin-left:auto}
.pts{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;padding-top:2mm}
.pt{display:grid;grid-template-columns:9mm 1fr}
.pt .k{width:6mm;height:6mm;border-radius:50%;background:var(--ink);color:#fff;font-size:9pt;font-weight:700;text-align:center;line-height:5.8mm}
.pt h3{font-size:12.5pt;font-weight:700;line-height:1.35}
.pt p{font-size:10pt;line-height:1.7;color:#3b3834;margin-top:1mm}
.ex{white-space:nowrap;font-size:11.8pt;line-height:2.1;margin-top:1.5mm}
.ex .s1{font-weight:700;border-bottom:1.6pt solid var(--acc)}
.ex .m{color:#7d7d7d}
.bl{display:inline-block;min-width:27mm;height:6.4mm;border-bottom:.7pt solid var(--ink);vertical-align:baseline;font:700 7pt/6mm NK;color:var(--acc);text-align:left;background:#f1f1f0;padding-left:1mm}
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
.ans i{flex:1;border-bottom:.6pt solid #8d8d8d}
.ox{font-size:12pt;letter-spacing:2.5mm;color:#7d7d7d;margin:0 2mm 0 5mm;line-height:1}
.ko{font-size:10pt;line-height:1.6;font-weight:500}
.wd{font-size:10.5pt;line-height:1.5;background:var(--soft);padding:1.6mm 3mm;margin-top:1.6mm;border-radius:1mm}
.wr{display:flex;align-items:flex-end;gap:1.5mm;font-size:12pt;line-height:1;min-height:9.6mm;padding-top:3mm}
.wr i{flex:1;border-bottom:.6pt solid #8d8d8d;height:5mm}
.ah{font-size:10.5pt;font-weight:900;border-bottom:.7pt solid var(--ink);padding-bottom:1.2mm;margin-bottom:2mm}
.cols{column-count:2;column-gap:9mm;column-fill:auto;height:232mm;margin-top:5mm}
.a{break-inside:avoid;display:grid;grid-template-columns:6mm 1fr;font-size:8.5pt;line-height:1.62;margin-bottom:2.6mm}
.a .num{font-size:10pt;line-height:1.35}
.a b.v{font-size:9pt}.a .en{font-size:10.2pt;line-height:1.4;font-weight:700}
.a p{color:#4b4742}
.gap{height:3mm}
.jua{font-family:Jua,sans-serif;font-weight:400}
.cv{padding:0;background:#f7f1ea}
.cv .up{background:var(--acc);color:#f7f1ea;height:186mm;padding:17mm 20mm 0;position:relative}
.cv .top{display:flex;justify-content:space-between;align-items:center;font:700 11pt "Times New Roman",serif;letter-spacing:.1em}
.cv .wk{background:#f7f1ea;color:var(--acc);font-size:21pt;line-height:1;padding:2.6mm 5mm 2.2mm;border-radius:2mm;letter-spacing:0}
.cv .t1{font-size:122pt;line-height:1;margin-top:21mm;margin-left:-1mm}
.cv .t2{font-size:47pt;line-height:1.2;margin-top:3mm}
.cv .ex{position:absolute;left:20mm;right:20mm;bottom:17mm;font-size:18pt;margin:0;padding-top:0;--c:#f7f1ea;white-space:nowrap}
.cv .ex .m{color:#a9a9a9}.cv .ex .v{background:#f7f1ea;border-color:#f7f1ea;min-width:33mm;height:9mm}
.cv .dn{flex:1;padding:12mm 20mm 17mm;display:flex;justify-content:space-between;align-items:flex-end}
.cv .toc{align-self:flex-start}
.cv .toc div{display:flex;align-items:baseline;gap:5mm;font-size:13pt;font-weight:700;line-height:2.05}
.cv .toc span{font:700 15pt "Times New Roman",serif;color:var(--acc);width:8mm}
.unit{writing-mode:vertical-rl;font-size:7.5pt;font-weight:900;letter-spacing:.16em;line-height:1;color:var(--acc);height:11.5mm}
.badge{margin-left:auto;display:flex;align-items:center;font-size:9pt;font-weight:700;white-space:nowrap}
.badge b{background:var(--acc);color:#fff;padding:1.3mm 3mm;border-radius:1.2mm 0 0 1.2mm}
.badge span{background:#f1f1f0;color:var(--acc);padding:1.3mm 3mm;border-radius:0 1.2mm 1.2mm 0}
.con .warm{background:#f1f1f0;border-top:1.6mm solid var(--acc);border-radius:0;padding:4.5mm 7mm 5mm}
.con h2{color:var(--acc);font-size:13pt}
.con h2 small{color:var(--ink)}
.tag{width:6.4mm;height:5.6mm;background:var(--acc);color:#fff;font:700 9.5pt/5.6mm NK;padding-left:1.6mm;clip-path:polygon(0 0,76% 0,100% 50%,76% 100%,0 100%)}
.con .warm .i{grid-template-columns:9mm 1fr}
.con .warm .tag{margin-top:.6mm}
.con .fix i{border-color:#8d8d8d}
.clue{flex:1;border:.7pt dashed #8d8d8d;border-top:0;border-radius:0 0 6mm 6mm;padding:5mm 7mm 6mm;display:flex;flex-direction:column;justify-content:space-between}
.pt .tag{margin-top:.8mm}
.pt h3{line-height:1.4}
.chips{display:flex;flex-wrap:wrap;gap:1.2mm;margin-top:1.8mm}
.chips span{border:.7pt solid #8d8d8d;color:var(--acc);border-radius:1mm;font-size:8.3pt;font-weight:500;line-height:1;padding:1.1mm 1.9mm 1.2mm}
.ex{position:relative;--c:var(--acc);padding-bottom:7mm;line-height:1.6;margin-top:3.5mm}
.ex .s1,.ex .v{position:relative}
.ex .v{display:inline-block;min-width:26mm;height:6.6mm;border-bottom:.7pt solid var(--ink);background:#f1f1f0;font:700 7pt/6mm NK;color:var(--acc);padding-left:1mm;vertical-align:-1mm}
.ex .s1{border-bottom-color:var(--c)}
.ex .s1::after,.ex .v::after{position:absolute;top:calc(100% + .8mm);font:700 8.5pt/1 "Times New Roman",NK,serif;color:var(--c)}
.ex .s1::after{content:attr(data-l);left:0}.ex .v::after{content:attr(data-l);left:50%}
.ex svg{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}
.ex path{fill:none;stroke:var(--c);stroke-width:.9pt}
.con table.r{width:134mm;margin-top:3mm}
.con .warn{border:0;background:var(--soft);border-radius:1.5mm;padding:3mm 5mm;grid-template-columns:17mm 1fr}
.con .warn>b{background:var(--acc);color:#fff;font-size:8.6pt;line-height:1;padding:1.5mm 2.6mm 1.6mm;border-radius:1mm;align-self:start;justify-self:start;margin-top:1.1mm}
/* 3차: 검정 + 빨강 */
.pg{padding-top:13mm}
.head{background:var(--ink);color:#fff;border:0;padding:0;align-items:stretch;height:17mm;border-radius:1.5mm;overflow:hidden;flex:none}
.head .unit{background:var(--acc);color:#fff;height:auto;padding:0 1mm 0 2.5mm;text-align:center;font-size:7pt}
.head .n{margin-left:-4.2mm;background:var(--acc);color:#fff;font-size:33pt;line-height:17.6mm;padding:0 4mm 0 2mm}
.head h1{align-self:center;padding-left:2mm;font-size:18pt}
.badge{align-self:center;margin-right:5mm;font-size:9.5pt}
.badge b{background:#fff;color:var(--ink)}
.badge span{background:var(--acc);color:#fff}
.con .warm{border-top-color:var(--ink)}
.con h2{color:var(--ink)}
.con .warm .tag{background:var(--ink)}
.clue{border:1pt solid var(--ink);border-top:0}
.clue h2,.warm h2{align-items:center}
.clue h2::before,.warm h2::before{content:"";width:2mm;height:5mm;background:var(--acc)}
.chips span{border-color:var(--ink);color:var(--ink)}
.con .r td.key{background:var(--ink);color:#fff;font-weight:700;white-space:nowrap}
.con .r td{line-height:1.55}
.r.sm td{font-family:"Times New Roman",NK,serif;font-size:11.5pt;text-align:center}.r.sm td.key{font:700 9.4pt NK}
.r.sm .bl{min-width:20mm}
.kl{display:block;font:400 9pt/1.6 NK}.kl b{color:var(--acc);margin-right:1mm}
.warm u,.wd u{text-decoration:none;border-bottom:1.2pt solid var(--acc);font-weight:700}
.t1 .ans+.ans{margin-top:0;height:9mm}
.tr{padding:1mm 0 2mm}.t1 .tr .ans{background:none;margin:0;padding:0;height:8.5mm;color:var(--mute)}
.ab{font:700 9pt NK;color:var(--acc);margin-right:.8mm}
.con table.r{width:100%}
.dense .lead{margin:3mm 0 3.5mm}
.dense .warm{padding:3mm 7mm 3.5mm}.dense .warm .i{margin-top:1.6mm;line-height:1.32}.dense .fix{height:6.4mm}
.dense .clue{padding:3.5mm 7mm 4mm}
.dense .pt p{font-size:9.4pt;line-height:1.45;margin-top:.4mm}
.dense .con table.r,.dense table.r{margin-top:1.4mm}.dense .r td{padding:.9mm 2.5mm}
.dense .ex{margin-top:2mm;padding-bottom:4.6mm;line-height:1.4;font-size:11.4pt}.dense .ex .v{height:5.8mm;line-height:5.2mm}
.dense .warn{padding:2mm 5mm;line-height:1.6}
.dense .bl{min-width:18mm;height:5.6mm;line-height:5.2mm}.dense .clue{gap:1.6mm}.dense .ex{padding-bottom:4mm}
.ex .v,.bl{background:#fff;border:.8pt solid var(--ink);border-radius:.8mm}
.con .warn{background:#fff;border:1.2pt solid var(--acc)}
/* 필기 쪽 */
.note{flex:1;display:flex;flex-direction:column;gap:4mm;padding-top:5mm}
.nb{border:1pt solid var(--ink);border-radius:1.5mm;overflow:hidden;display:flex;flex-direction:column;background:#fff}
.nb h3{display:flex;align-items:center;gap:2.5mm;font-size:10.5pt;font-weight:700;background:var(--soft);padding:1.7mm 3mm;border-bottom:1pt solid var(--ink)}
.nb div{flex:1;background-image:radial-gradient(circle,#b5b5b5 .22mm,transparent .26mm);background-size:5mm 5mm;background-position:2.5mm 2.5mm}
.nb.x h3{background:var(--ink);color:#fff}
.nb.x div{background-image:linear-gradient(transparent calc(100% - .2mm),#a5a5a5 0);background-size:100% 10mm;background-position:0 0;margin:0 4mm}
/* Test 쪽 */
.th{display:flex;align-items:center;gap:5mm;margin-top:4.5mm;border-bottom:1.2pt solid var(--ink);padding-bottom:3mm}
.th .big{flex:none;position:relative;background:var(--acc);color:#fff;border-radius:2mm;padding:1.8mm 4mm 2mm;font-size:15pt;font-weight:900;line-height:1;white-space:nowrap}
.th .big::after{content:"";position:absolute;left:5mm;bottom:-1.9mm;border:1.1mm solid transparent;border-top-color:var(--acc);border-left-color:var(--acc)}
.th .ask{margin:0;font-weight:700}
.items{padding-top:4mm}
.items .it{grid-template-columns:10mm 1fr}
.items .tag{margin-top:.5mm;background:var(--ink)}
.items .hot .tag{background:var(--acc)}
.t1 .it{border:.8pt solid #a9a9a9;border-radius:1.5mm;padding:2.4mm 4mm 0 3mm;overflow:hidden}
.t1 .hot{border:1.2pt solid var(--acc)}
.t1 .ans{background:var(--soft);margin:2mm -4mm 0 -13mm;padding:0 4mm 2mm 13mm;height:11mm;color:var(--ink);font-weight:500}
.t1 .g1{text-align:right;line-height:1.3;margin-top:.5mm}
.ox{display:flex;gap:2mm;letter-spacing:0;font-size:9pt;margin:0 3mm -.6mm 4mm}
.ox b{font-weight:700;width:6.4mm;height:6.4mm;border:.8pt solid var(--ink);border-radius:50%;background:#fff;color:var(--ink);text-align:center;line-height:5.7mm}
.hard{background:var(--acc);color:#fff;border-radius:.8mm;padding:.3mm 1.5mm}
.wd{border-left:1.2mm solid var(--ink);border-radius:0;padding:1.3mm 3mm}
.t2 .hot .wd{border-left-color:var(--acc)}
.wr{min-height:9.2mm}
/* 정답 쪽 */
.ah{background:var(--ink);color:#fff;border:0;padding:1.3mm 3mm 1.5mm;border-radius:1mm;margin-bottom:2.6mm}
/* 표지 */
.cv,.cv .ex{--c:var(--acc)}
.cv{background:#fff;padding:0}
.cv .up{background:var(--ink);color:#fff;height:182mm}
.cv .wk{background:var(--acc);color:#fff}
.cv .t1 i{font-style:normal;color:var(--acc)}
.cv .ex .s1{border-bottom-color:var(--acc)}
.cv .ex .v{background:#fff;border-color:#fff}
.cv .ex .s1::after,.cv .ex .v::after{color:#fff}
.cv .band{background:var(--acc);color:#fff;font-size:19pt;line-height:1;padding:5.2mm 20mm 4.8mm}
.wd .c{white-space:nowrap}
.wr span:only-child{line-height:1.4;text-wrap:pretty}
.warm h2 small{text-wrap:pretty}
.q,.ko,.wd,.a div,.a p,.a .en,.warm .i,.ask,.pt p,.lead{text-wrap:pretty}
""".replace("url(A", f"url({A}")
wm = f'<img class="wm" src="{A}/leejae-logo-bubble-black.png">'
def tx(s):
    s = re.sub(r"__(.+?)__", r"<u>\1</u>", s)
    # <s1:이름표> 처럼 쓰면 S/V 대신 그 이름표가 붙는다. <va>는 화살표가 출발하는 빈칸(이름표 없음)
    L = {"s1": "S", "v": "V"}
    s = re.sub(r"<(s1|m|va|v)(?::([^>]*))?>(.*?)</\1>", lambda m: f'<span class="{"v a" if m[1] == "va" else m[1]}" data-l="{m[2] or L.get(m[1], "")}">{m[3]}</span>', s)
    return re.sub(r"\{(\d+)\}", r'<span class="bl">\1</span>', s)
def wd(w):  # 어구 한 덩어리는 줄 중간에서 끊지 않는다
    return " ".join(f'<span class="c">{x}</span>' for x in re.sub(r" / (?![^\[]*\])", " /\n", tx(w)).split("\n"))
pn = 1  # 표지가 1쪽. 개념(왼쪽)과 필기(오른쪽)가 마주 보게 된다
def page(body, cls=""):
    global pn; pn += 1
    foot = f'<div class="foot"><span>Secret 문법과 서술형 · {WEEK}주차 {TOPIC}</span><b>{pn}</b></div>'
    return f'<section class="pg {cls}">{wm}{body}{foot}</section>'
def head(u, a, z): return f'<div class="head"><span class="unit">UNIT</span><span class="n">{u["no"]:02d}</span><h1>{u["title"]}</h1><div class="badge"><b>{a}</b><span>{z}</span></div></div>'
gl = lambda g: f'<span class="gl">* {g}</span>' if g else ""
meta = lambda s, h: (f'<span class="src">{s}</span>' if s else "") + ('<span class="hard">고난도</span>' if h else "")
def concept(u):
    b = head(u, "개념", TOPIC) + f'<p class="lead">{u["lead"]}</p><div class="warm"><h2>먼저 풀어 보기 <small>{u["warm_ask"]}</small></h2>'
    for i, (s, g) in enumerate(u["warm"], 1):
        b += f'<div class="i"><span class="tag">{i}</span><div><span class="en">{tx(s)}</span><div class="fix"><i></i>→<i></i>{gl(g)}</div></div></div>'
    b += '</div><div class="clue"><h2>답을 찾는 열쇠</h2>'
    for i, p in enumerate(u["points"], 1):
        t = ""; ch = "".join(f"<span>{c}</span>" for c in p.get("chips", []))
        if "table" in p:
            T = p["table"]; span = len(T) if len(T) > 1 and not T[1][0] else 1; key = span > 1 or p.get("sm") or "ex" not in p
            t = f'<table class="r{" sm" if p.get("sm") else ""}">' + "".join("<tr>" + "".join(f'<td class="key" rowspan="{span}">{tx(c)}</td>' if key and j == 0 else f"<td>{tx(c)}</td>" for j, c in enumerate(r) if c) + "</tr>" for r in T) + "</table>"
        ex = p.get("ex", []); ex = [ex] if isinstance(ex, str) else ex
        b += f'<div class="pt"><span class="tag">{i}</span><div><h3>{p["t"]}</h3><p>{p["d"]}</p>{f'<div class="chips">{ch}</div>' if ch else ""}{t}{"".join(f'<div class="ex en">{tx(e)}</div>' for e in ex)}</div></div>'
    w = u["warn"]
    return page(b + f'<div class="warn"><b>주의</b><div><b>{w[0]}</b>{tx(w[1])}{"" if "kl" in w[2] else "<br>"}<span class="en" style="font-size:11.5pt">{w[2]}</span></div></div></div>', "con dense" if len(u["warm"]) > 2 else "con")
def note(u):
    b = head(u, "필기", TOPIC) + '<div class="note">'
    for i, p in enumerate(u["points"], 1): b += f'<div class="nb" style="flex:3"><h3><span class="tag">{i}</span>{p["t"]}</h3><div></div></div>'
    b += f'<div class="nb" style="flex:1.5"><h3><span class="acc">주의</span>{u["warn"][0]}</h3><div></div></div>'
    return page(b + '<div class="nb x" style="flex:none;height:39mm"><h3>오늘 배운 문법으로 내 문장 쓰기</h3><div></div></div></div>')
def test1(u):
    b = head(u, "어법", TOPIC) + f'<div class="th"><span class="big">Test 1</span><p class="ask">{u["t1_ask"]}</p></div><div class="items t1">'
    nt = {4: 2}.get(len(u["t1"]), 0) if u.get("tr", 1) else 0
    for i, (s, src, g, h, *_ ) in enumerate(u["t1"], 1):
        k = s.count("__") // 2; ab = iter("ⓐⓑⓒ"); q = tx(s)
        if k > 1: q = re.sub("<u>", lambda m: f'<span class="ab">{next(ab)}</span><u>', q)
        row = "".join(f'<div class="ans">{"ⓐⓑⓒ"[j] + " " if k > 1 else ""}{u["cue"]}<i></i><span class="ox"><b>O</b><b>X</b></span>고치기<i></i></div>' for j in range(k))
        tr = '<div class="tr">' + "".join(f'<div class="ans">{"해석" if j == 0 else ""}<i></i></div>' for j in range(nt)) + "</div>" if nt else ""
        b += f'<div class="it{" hot" if h else ""}"><span class="tag">{i}</span><div><div class="q en">{q}{meta(src,h)}</div>{"<div class=g1>"+gl(g)+"</div>" if g else ""}{tr}{row}</div></div>'
    return page(b + "</div>")
def test2(u):
    b = head(u, "조건 영작", TOPIC) + f'<div class="th"><span class="big">Test 2</span><p class="ask">{u["t2_ask"]}<br><span class="cond">조건: {u["t2_cond"]}</span></p></div><div class="items t2">'
    for i, (k, w, f, src, g, h, *_ ) in enumerate(u["t2"], 1):
        rows = "".join('<div class="wr en">' + ("" if j else "→ ") + "".join("<i></i>" if x == "___" else f"<span>{x.strip()}</span>" if x.strip() else "" for x in re.split(r"(___)", r)) + "</div>" for j, r in enumerate(f.split("|")))
        b += f'<div class="it{" hot" if h else ""}"><span class="tag">{i}</span><div><div class="ko">{k}{meta(src,h)}</div><div class="wd en">{wd(w)}</div>{rows}{"<div style=text-align:right;margin-top:1mm>"+gl(g)+"</div>" if g else ""}</div></div>'
    return page(b + "</div>")
def answers(u):
    b = head(u, "정답", "해설") + '<div class="cols"><div class="ah">개념</div>'
    b += f'<div class="a"><span></span><div><b class="v">빈칸</b> ' + " · ".join(f'<span class="acc">{i}</span> {x}' for i, x in enumerate(u["blanks"], 1)) + "<br><b class=v>먼저 풀어 보기</b> " + " · ".join(f'<span class="acc">{i}</span> {x}' for i, x in enumerate(u["warm_ans"], 1)) + '</div></div><div class="gap"></div><div class="ah">Test 1 어법</div>'
    for i, t in enumerate(u["t1"], 1): b += f'<div class="a"><span class="num">{i}</span><div><b class="v">{t[4]}</b><br>{t[5]}<p>{t[6]}</p></div></div>'
    b += '<div class="ah" style="break-before:column">Test 2 조건 영작</div>'
    for i, t in enumerate(u["t2"], 1): b += f'<div class="a"><span class="num">{i}</span><div><span class="en">{t[6]}</span><br>{t[7]}</div></div>'
    b = b.replace(" → ", "\u00a0→\u00a0").replace("</span> ", "</span>\u00a0").replace("✕ ", "✕\u00a0").replace("ⓐ ", "ⓐ\u00a0").replace("ⓑ ", "ⓑ\u00a0").replace(" / ", "\u00a0/ ")
    return page(b + '<p style="font-size:7.5pt;color:#66615b;margin-top:4mm">문항 출처: RANK 77 고등 영어 서술형(쎄듀)</p></div>')
cover = f'''<section class="pg cv"><div class="up"><div class="top"><span>GRAMMAR &amp; WRITING</span><span class="jua wk">{WEEK}주차</span></div>
<div class="jua t1"><i>S</i>ecret</div><div class="jua t2">문법과 서술형</div><div class="ex en">{tx(COVER_EX)}</div></div><div class="band jua">틀린 곳을 찾고, 바르게 쓴다.</div>
<div class="dn"><div class="toc">{"".join(f"<div><span>{i:02d}</span>{t}</div>" for i, t in enumerate(CONTENTS, 1))}</div><img src="{A}/leejae-logo-bubble-black.png" style="width:25mm;display:block"></div></section>'''
# 수식어구에서 주어로 가는 화살표
JS = """<script>document.fonts.ready.then(()=>document.querySelectorAll('.ex').forEach(e=>{
const o=e.getBoundingClientRect(),s=e.querySelector('.s1'),ms=[...e.querySelectorAll('.m,.a')];if(!s||!ms.length)return;
const r=s.getBoundingClientRect(),mm=96/25.4;let d='';
ms.forEach((m,i)=>{const q=m.getBoundingClientRect(),x=q.left+q.width/2-o.left,y0=q.bottom-o.top,b=r.bottom-o.top+((e.querySelector('.a')?5.2:3.4)+i*2.6)*mm,
t=r.right-o.left-(2+i*3)*mm,y1=r.bottom-o.top+1*mm;d+=`M${x} ${y0}V${b}H${t}V${y1}M${t-3} ${y1+4}L${t} ${y1}L${t+3} ${y1+4}`});
e.insertAdjacentHTML('beforeend','<svg><path d="'+d+'"/></svg>')}))</script>"""
html = "".join(concept(u) + note(u) + test1(u) + test2(u) for u in UNITS) + "".join(answers(u) for u in UNITS)
(W / "secret.html").write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형 {WEEK}주차</title><link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet"><style>{CSS}</style><body>{cover}{html}{JS}</body></html>', encoding="utf-8")
