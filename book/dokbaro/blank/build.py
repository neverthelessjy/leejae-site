# 빈칸추론 문제·해설 HTML 만들기: python build.py → blank.html (그다음 promo/render.ps1 로 PDF)
import re, pathlib
from data import UNITS

HERE = pathlib.Path(__file__).parent
CIRC = "①②③④⑤"
css = re.search(r"<style>(.*?)</style>", (HERE / "sample.html").read_text(encoding="utf-8"), re.S).group(1)
css += """
.review{border:1pt solid var(--ink);border-radius:2mm;padding:4mm}
.review h2{font-size:10pt;font-weight:900;margin-bottom:1.2mm}
.review h2 span{color:var(--acc)}
.review p{font-size:7.8pt;color:var(--mute);line-height:1.55;margin-bottom:3mm}
.review table{width:100%;border-collapse:collapse;font-size:7.8pt}
.review th{background:var(--soft);font-weight:700;padding:1.6mm 1mm;border-bottom:.8pt solid var(--ink)}
.review td{border-bottom:.5pt solid var(--line);height:11mm;text-align:center;font-family:Georgia,serif;font-weight:700}
.review .why{font-family:NK;font-weight:400;font-size:6.8pt;color:var(--mute);line-height:1.7}
.opts.short{display:grid;grid-template-columns:1fr 1fr;column-gap:2mm}
.acols{column-count:2;column-gap:8mm;column-fill:auto;height:250mm;column-rule:.5pt solid var(--line)}
.ab{break-inside:avoid;margin-bottom:5mm}
.ab .qh{margin-bottom:1.8mm}
.ab .key{margin-left:auto}
.ab .kor{font-size:7.9pt;line-height:1.68;color:#2e2b28;text-align:justify}
.ab .kor u{text-decoration:none;background:linear-gradient(transparent 55%,#fbd9cf 55%);font-weight:700}
.ab .vl{margin-top:1.8mm;font-size:7.5pt;line-height:1.7;color:#3a3734;border-top:.5pt dashed var(--line);padding-top:1.4mm}
.ab .vl b{font-family:"Times New Roman",serif;font-size:8.6pt;margin-right:.8mm}
.ab .vl i{font-style:normal;color:var(--line);margin:0 1mm}
.one .onebody{height:252mm;display:flex;flex-direction:column}
.one .q{margin:0}
.one .qn{font-size:22pt}
.one .src{font-size:8.4pt}
.one .timer{font-size:8.2pt}
.one .timer i{width:14mm}
.one .ask{font-size:10.5pt;margin:2mm 0 3.5mm}
.one .psg{font-size:11pt;line-height:1.6;padding:5mm 6mm;border-radius:2mm}
.one .blank.l{width:52mm}
.one .gloss{font-size:8pt;margin-top:1.8mm}
.one .opts{font-size:10.6pt;line-height:1.5;margin-top:3mm;padding-left:1mm}
.one .opts li{margin-bottom:.8mm}
.one .opts.short{grid-template-columns:repeat(5,auto);justify-content:start;column-gap:9mm}
.one .memo{font-size:9pt;margin-top:4mm}
.one .memo span.l{height:5mm}
.vbox{margin-top:5mm;background:var(--soft);border-radius:2mm;padding:3.5mm 5mm}
.vbox h5{font-size:9pt;font-weight:900;margin-bottom:2mm}
.vbox h5 span{color:var(--acc)}
.vbox ul{display:grid;grid-template-columns:1fr 1fr 1fr;column-gap:5mm;row-gap:1mm;list-style:none}
.vbox li{display:flex;flex-wrap:wrap;gap:0 1.6mm;font-size:7.8pt;align-items:baseline;border-bottom:.5pt dotted var(--line);padding-bottom:.8mm}
.vbox li b{font-family:"Times New Roman",serif;font-size:9.4pt}
.work{margin-top:auto;border-top:1.2pt solid var(--ink);padding-top:3mm}
.wl{display:flex;align-items:flex-end;gap:2mm;font-size:8.6pt;color:var(--mute);height:9.5mm}
.wl b{color:var(--acc);font-weight:900}
.wl span{flex:1;border-bottom:.6pt dashed var(--line);height:5mm}
.quick{display:flex;flex-wrap:wrap;gap:1.2mm 1.2mm;margin:-2mm 0 5mm;font-size:8pt}
.quick span{border:.6pt solid var(--line);border-radius:1mm;padding:.6mm 2mm}
.quick span b{color:var(--acc);margin-left:1mm}
.quick .u{border:none;font-weight:900;padding-left:0}
"""

def head(right):
    return f'''<div class="head"><div class="brand">[<b>독</b>]하게 [<b class="r">바</b>]른 수능[<b>독</b>]해</div><div class="where">{right}</div></div>'''

def foot(n, label="빈칸추론"):
    t = f"[독]하게 [바]른 수능[독]해 · {label}"
    return f'<div class="foot"><span class="no">{n}</span><span>{t}</span></div>' if n % 2 else f'<div class="foot"><span>{t}</span><span class="no">{n}</span></div>'

def q_html(i, q):
    psg = q["psg"].replace("____", '<span class="blank l"></span>')
    pt = ' <span class="pt">[3점]</span>' if q["pt"] else ""
    opts = "".join(f"<li>{CIRC[k]} {o}</li>" for k, o in enumerate(q["opts"]))
    gl = f'<div class="gloss">{q["gloss"]}</div>' if q["gloss"] else ""
    return f'''<div class="q"><div class="qh"><span class="qn">{i:02d}</span><span class="src">{q["src"]}</span><span class="timer">목표 2:30 · 걸린 시간<i></i></span></div>
<div class="ask">다음 빈칸에 들어갈 말로 가장 적절한 것은?{pt}</div>
<div class="psg" lang="en">{psg}</div>{gl}
<ul class="opts{' short' if q.get('short') else ''}">{opts}</ul>
<div class="memo">STEP 1 이 빈칸은<span class="l"></span>을 묻는다.</div></div>'''

def strategy(u):
    steps = "".join(f'<div class="step"><div class="n">{k+1}</div><div><h3>{h}</h3><p>{p}</p></div></div>' for k, (h, p) in enumerate(u["steps"]))
    traps = "".join(f"<li>{t}</li>" for t in u["traps"])
    return f'''<div class="unit"><span class="tag">UNIT {u["no"]}</span><h1>{u["title"]}</h1><p>{u["lead"]}</p></div>
<div class="steps"><h2>독하게 푸는 <span>3단계</span></h2>{steps}</div>
<div class="trap"><h2>바르게 읽지 않으면 걸리는 함정</h2><ul>{traps}</ul></div>'''

def review(u):
    rows = "".join(f'<tr><td>{k+1:02d}</td><td></td><td></td><td class="why">부정어 · 주체 · 상식 · 연결어 · 기타</td></tr>' for k in range(len(u["qs"])))
    return f'''<div class="review"><h2>독하게 <span>다시 보기</span></h2>
<p>채점한 뒤 바로 적는다. 틀린 문항은 근거 문장을 다시 찾아 밑줄 긋고, 왜 틀렸는지 하나에 동그라미 친다.</p>
<table><tr><th>번호</th><th>걸린 시간</th><th>근거 위치(줄)</th><th>틀린 이유</th></tr>{rows}</table></div>'''

pages, n = [], 0
def page(left, right, where, cls=""):
    global n
    n += 1
    pages.append(f'<section class="page {cls}">{head(where)}<div class="cols"><div class="col">{left}</div><div class="col">{right}</div></div>{foot(n)}</section>')

WORK = '''<div class="work">
<div class="wl"><b>STEP 2</b> 근거 문장 (뒤에서 같은 말을 한 부분)<span></span></div>
<div class="wl"><span class="full"></span></div>
<div class="wl"><b>STEP 3</b> 지운 선지와 이유<span></span></div>
<div class="wl"><span class="full"></span></div></div>'''

def vbox(q):
    li = ''.join(f'<li><b>{a}</b>{b}</li>' for a, b in q['voc'])
    return f'<div class="vbox"><h5>주요 <span>단어</span></h5><ul>{li}</ul></div>'

def one(body, where):
    global n
    n += 1
    pages.append(f'<section class="page one">{head(where)}<div class="onebody">{body}{WORK}</div>{foot(n)}</section>')

for u in UNITS:
    w = f'<strong>빈칸추론</strong>UNIT {u["no"]} · {u["where"]}'
    page(strategy(u), review(u), w)          # 단원 첫 쪽: 전략 + 다시 보기 표
    for k, q in enumerate(u["qs"]):          # 한 쪽에 지문 하나
        one(q_html(k + 1, q) + vbox(q), w)

# 정답과 해설
blocks = []
quick = ""
for u in UNITS:
    quick += f'<span class="u">UNIT {u["no"]}</span>' + "".join(f'<span>{k+1:02d}<b>{CIRC[q["ans"]-1]}</b></span>' for k, q in enumerate(u["qs"]))
    for k, q in enumerate(u["qs"]):
        vl = '<i>·</i>'.join(f"<b>{a}</b>{b}" for a, b in q["voc"])
        blocks.append(f'''<div class="ab"><div class="qh"><span class="qn">{k+1:02d}</span><span class="src">UNIT {u["no"]} · {q["src"]}</span><span class="key">정답 {CIRC[q["ans"]-1]}</span></div>
<div class="kor">{q["kor"]}</div><div class="vl">{vl}</div></div>''')

PER = [3, 3, 3, 3]
i, an = 0, 0
for c in PER:
    an += 1
    top = f'<div class="quick">{quick}</div>' if an == 1 else ""
    pages.append(f'<section class="page">{head("<strong>정답과 해설</strong>빈칸추론")}{top}<div class="acols">{"".join(blocks[i:i+c])}</div>{foot(an, "빈칸추론 정답과 해설")}</section>')
    i += c

html = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>[독]하게 [바]른 수능[독]해 · 빈칸추론</title><style>{css}</style></head><body>{"".join(pages)}</body></html>'''
(HERE / "blank.html").write_text(html, encoding="utf-8")
print("pages", len(pages))
