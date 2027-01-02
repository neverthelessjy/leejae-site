# 3일치 과제: python hw.py week01 → week01/hw.txt를 읽어 hw.pdf(문제)와 hwkey.pdf(정답과 해설)를 만들고 검산한다
import re, sys, pathlib, subprocess, fitz
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from make import load, tx, content, nb, HERE, A
JS = """document.fonts.ready.then(()=>{const mm=96/25.4,bad=[],$=(s,e=document)=>[...e.querySelectorAll(s)];
$('.key').forEach(p=>{const pool=p.querySelector('.pool'),B=[...pool.children];pool.remove();const blank=p.cloneNode(true);let q=p,c=$('.two>div',q),k=0;
 B.forEach(b=>{c[k].append(b);const over=()=>c[k].lastElementChild.getBoundingClientRect().bottom>q.querySelector('.two').getBoundingClientRect().bottom;
  if(over()){const mv=[b];while(mv[0].previousElementSibling&&mv[0].previousElementSibling.classList.contains('ah'))mv.unshift(mv[0].previousElementSibling);if(++k>1){const m=blank.cloneNode(true);q.after(m);q=m;c=$('.two>div',q);k=0}c[k].append(...mv);if(over())bad.push('정답 칸')}})});
$('.pg').forEach((p,i)=>{p.querySelector('.foot b').textContent=i+1;const lim=p.getBoundingClientRect().bottom-16*mm;
 $('.sec,.sec .it,.again,.qs,.fixs',p).forEach(e=>{const r=e.getBoundingClientRect();if(r.bottom>lim+1||e.scrollWidth>e.clientWidth+2)bad.push((i+1)+'쪽 '+e.className)});
 $('.li',p).forEach(l=>{const K=[...l.children];K.forEach((e,j)=>{if(j&&!l.classList.contains('k-be')&&e.getBoundingClientRect().top<K[j-1].getBoundingClientRect().bottom-1)bad.push((i+1)+'쪽 겹침')})})});
document.title+=bad.length?' OVERFLOW '+bad.join(' / '):' OK'})"""
AB = "ⓐⓑⓒⓓⓔ"
def lab(s):
    it = iter(AB); return re.sub("<u>", lambda m: f'<span class="ab">{next(it)}</span><u>', tx(s))
def mk(s):  # 기출 지문 표시 <ⓐ|밑줄>
    return tx(re.sub(r"<([①-⑳ⓐ-ⓩ])\|(.+?)>", r'<span class="mk">\1</span><u>\2</u>', s))
def exq(i, x):  # 내신 기출 한 문항: 출처·발문·지문(또는 문장)·선지·판단 줄
    b = f'<div class="qs"><div class="qh"><span class="big">{i}</span><div><span class="sc">{x["n"]}</span><p>{x["s"]}</p></div></div>'
    if x.get("p"): b += f'<div class="ps en">{mk(x["p"])}</div>'
    if x.get("w"): b += '<div class="st en">' + "".join("<div><span>{}</span><span>{}</span></div>".format(*(tx(z.strip()) for z in l.split("|", 1))) for l in x["w"]) + "</div>"
    if x.get("g"): b += '<div class="gls">* ' + " &nbsp; * ".join(x["g"].split(" / ")) + "</div>"
    if x.get("c"): b += '<div class="ch en">' + "".join(f"<span>{'①②③④⑤'[j]} {c}</span>" for j, c in enumerate(x["c"])) + "</div>"
    if x.get("k"): b += '<div class="rw two2">' + "".join(f'<div class="ans"><em>{c}</em><span class="ox"><b>O</b><b>X</b></span>고치기<i></i></div>' for c in x["k"]) + "</div>"
    if x.get("f"): b += '<div class="fw">' + "".join(f'<div class="ans"><em>{r.replace("___", "").strip()}</em>기호<i class="w1"></i>문장<i></i></div><div class="ans"><i></i></div>' for r in x["f"].split("|")) + "</div>"
    return b + "</div>"
def exam(n, t):  # 두 쪽: 1·2번 / 3번과 고친 문장 쓰기 칸
    I = [exq(i, x) for i, x in enumerate(t["items"], 1)]; assert len(I) == 3, "기출은 하루 3문항"
    th = f'<div class="th"><span class="big">STEP {n}</span><p class="ask">{t["ask"]}</p></div>'
    nb = f'<div class="nb fixs"><h3>고친 문장 쓰기 <small>{"1·2번" if t["items"][2].get("f") else "1~3번"}에서 틀린 부분이 든 문장을 골라, 바르게 고쳐 통째로 쓴다.</small></h3><div></div></div>'
    return [f'<div class="sec grow exs">{th}{I[0]}{I[1]}</div>', f'<div class="sec grow exs">{I[2]}{nb}</div>']
def sec(n, t):
    y = t["type"]; I = t["items"]; L = ""
    for i, x in enumerate(I, 1):
        hard = '<span class="hard">고난도</span>' if x["hard"] else ""
        if y == "bl": c = f'<div class="bk">{tx(x["s"])}</div>'
        elif y == "be": c = f'<div class="q en">{tx(x["s"])}</div>'
        elif y == "pick": c = '<div class="q en">' + re.sub(r"\[.+?\]", lambda m: f'<span class="pk">{m[0]}</span>', x["s"]) + hard + '</div><div class="why">근거<i></i></div>'
        elif y == "para":
            g = f'<div class="g1"><span class="gl">* {x["gl"]}</span></div>' if x["gl"] else ""
            L += f'<div class="pbox">{lab(x["s"])}</div>{g}<div>' + '<div class="fx2"><span>기호<i></i></span><span>틀린 부분<i></i></span><span>고치기<i></i></span></div>' * 2 + "</div>"; continue
        elif y == "wr": c = content(i, x)
        else:
            k = x["s"].count("__") // 2; OX = '<span class="ox"><b>O</b><b>X</b></span>'
            q = lab(x["s"]) if k > 1 else tx(x["s"]); c = f'<div class="q en">{q}{hard}</div>'
            if y == "ox": c += "".join(f'<div class="ans">{AB[j] + " " if k > 1 else ""}{t["cue"]}<i></i>{OX}고치기<i></i></div>' for j in range(k))
            else: c += f'<div class="ans">{OX.replace("<b>X</b>", "")}틀린 부분<i></i>→ 고치기<i></i></div>'
        L += f'<div class="it{" hot" if x["hard"] else ""}">' + ("" if len(I) == 1 else f'<span class="tag">{i}</span>') + f'<div{" style=grid-column:1/3" if len(I) == 1 else ""}>{c}</div></div>'
    cond = f'<br><span class="cond">조건: {tx(t["cond"])}</span>' if t["cond"] else ""
    grow = "" if y in ("bl", "be", "para") or len(I) == 1 else " grow"
    return f'<div class="sec {"t1" if y in ("ox", "fo") else "t2" if y == "wr" else ""}{grow}"><div class="th"><span class="big">STEP {n}</span><p class="ask">{t["ask"]}{cond}</p></div><div class="li k-{y}">{L}</div></div>'
def key(n, t):
    y = t["type"]; I = t["items"]; o = f'<div class="ah">STEP {n} {t["kind"]}</div>'
    if y in ("bl", "be"):
        X = [z for x in I for z in x["a"].split(";;")]
        return o + '<div class="a"><span></span><div>' + " · ".join(f'<span class="acc">{i}</span> {z.strip()}' for i, z in enumerate(X, 1)) + "</div></div>"
    for i, x in enumerate(I, 1):
        a = x["a"].replace(";;", "<br>"); en = y == "wr"
        why = re.sub(" (?=[ⓑⓒⓓⓔ])" if y != "ex" else " (?=[①-⑤ⓐ-ⓕ] )", "<br>", tx(x["why"])) + (f'<span class="s0">{x["n"]}</span>' if y == "ex" else "")
        o += f'<div class="a{" pa" if y in ("para", "ex") else ""}"><span class="num">{"" if len(I) == 1 else i}</span><div><span class="{"en" if en else ""}"{"" if en else " style=font-weight:700"}>{a}</span><br>{why}{f"<p>{x["tr"]}</p>" if x.get("tr") else ""}</div></div>'
    return o
def verify(U):
    W = lambda s: Counter(re.findall(r"[a-z0-9’'-]+", re.sub(r"\(.*?\)", "", s).replace("__", "").replace("**", "").lower()))
    for d, u in enumerate(U, 1):
        for t in u["tests"]:
            for i, x in enumerate(t["items"], 1):
                w = f'DAY{d} {t["kind"]} {i}'; assert x.get("a"), w; y = t["type"]
                if y == "pick": assert x["a"] in [z.strip() for z in re.search(r"\[(.+?)\]", x["s"])[1].split("/")], w
                if y == "ex": assert all(x.get(z) for z in ("n", "why", "tr")) and (x.get("p") or x.get("w")), w
                if y in ("ox", "fo", "para"):
                    for b in [z.strip() for z in re.findall(r"([^✕◯ⓐ-ⓔ;→]+?) → ", x["a"])]:
                        assert (f"__{b}__" if y != "fo" else f" {b} ") in f' {re.sub("[.,?]", " ", x["s"])} ', (w, b)
                    if y != "para": assert ("→" in x["a"]) != ("✕" not in x["a"] and "→" not in x["a"]), w
                if y == "wr":
                    a, b = W(x["a"]), W(x.get("w", "")); print(" ", w, "추가", *(a - b).elements(), "| 안 씀", *(b - a).elements())
def main(week):
    W, U = load(week, "hw.txt"); verify(U)
    head = lambda d, u, a: f'<div class="head"><span class="unit">DAY</span><span class="n">{d:02d}</span><h1>{u["title"]}</h1><div class="badge"><b>{a}</b><span>{u["topic"]}</span></div></div>'
    page = lambda b, c: f'<section class="pg hw {c}">{b}<div class="foot"><span>Secret 문법과 서술형{W["ed"] and " " + W["ed"]} · {W["n"]}주차 {W["topic"]} · 3일 과제</span><b></b></div></section>'
    H = K = ""
    for d, u in enumerate(U, 1):
        P = []
        for n, t in enumerate(u["tests"], 1):
            if t["type"] == "ex": P += [[t["kind"], h] for h in exam(n, t)]; continue
            s = sec(n, t); join = P and (t["type"] == "pick" or u["tests"][n - 2]["type"] == "para")
            if join: P[-1][1] += s
            else: P.append([t["kind"], s])
        for j, (k, s) in enumerate(P):
            who = '<div class="who"><span>이름<i></i></span><span>푼 날짜<i></i></span><span>걸린 시간<i></i></span></div>' if j == 0 else ""
            again = '<div class="nb again"><h3>틀린 문장 다시 쓰기</h3><div></div></div>' if j == len(P) - 1 else ""
            H += page(head(d, u, "과제") + who + s + again, "")
        K += f'<div class="ah day">DAY {d:02d} <span>{u["title"]}</span></div>' + nb("".join(key(n, t) for n, t in enumerate(u["tests"], 1)))
    K = page(f'<div class="head"><span class="unit">WEEK</span><span class="n">{int(W["n"]):02d}</span><h1>3일 과제 정답과 해설</h1><div class="badge"><b>해설</b><span>{W["topic"]}</span></div></div><div class="two"><div></div><div></div></div><div class="pool">{K}</div>', "key")
    css = "".join((HERE / f).read_text(encoding="utf-8") for f in ("style.css", "exam.css", "print.css", "hw.css")).replace("url(A", f"url({A}") + (".key .a{font-size:8.1pt;line-height:1.48;margin-bottom:1.7mm}.key .ah{margin-bottom:1.8mm}" if W["ed"] else "")
    def pdf(x):
        f, name, b = x; p = HERE / week / f"{f}.html"
        p.write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형 {W["ed"] and W["ed"] + " "}{W["n"]}주차 {name}</title><style>{css}</style><body>{b}<script>{JS}</script></body></html>', encoding="utf-8")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "../../promo/render.ps1"), str(p), "pdf"], check=True, stdout=subprocess.DEVNULL)
        d = fitz.open(p.with_suffix(".pdf")); return f, len(d), "쪽 |", d.metadata["title"]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(pdf, [("hw", "과제", H), ("hwkey", "과제 해설", K)]): print(*r)
if __name__ == "__main__": main(sys.argv[1])
