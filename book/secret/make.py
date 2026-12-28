# Secret 문법과 서술형(2주차부터): python make.py week02 → week02/secret.html (그다음 promo/render.ps1 <html> pdf)
# 원고는 week02/src.txt. 쓰는 법은 README.txt
import re, sys, pathlib
HERE = pathlib.Path(__file__).parent; A = "../../../promo/assets"
def load(week, name="src.txt"):
    U, W, u, t, it, p = [], {}, None, None, None, None
    for ln in (HERE / week / name).read_text(encoding="utf-8").splitlines():
        if not ln.strip(): continue
        c, r = ln[0], ln[1:].strip()
        if c == "@":
            k, _, r = ln[1:].partition(" "); r = r.strip()
            if k == "week": W["n"], W["topic"], W["ed"] = ([x.strip() for x in r.split("|")] + [""])[:3]
            elif k == "cover": W["cover"] = r
            elif k == "unit":
                a, b = [x.strip() for x in r.split("|")]
                u = dict(no=len(U) + 1, title=a, topic=b, points=[], boxes=[], tests=[], warm=[]); U.append(u); it = p = None
            elif k in ("lead", "src"): u[k] = r
            elif k in ("blanks", "warmans"): u[k] = [x.strip() for x in r.split(";;")]
            elif k == "warm": u["warm_ask"] = r; t = dict(items=u["warm"], type="warm"); p = None
            elif k == "key": p = dict(t=r, body=[]); u["points"].append(p); t = it = None
            elif k == "box":
                x = [y.strip() for y in r.split("|", 1)]; p = dict(b=x[0], t=x[1], body=[]); u["boxes"].append(p); t = it = None
            elif k == "test":
                x = [y.strip() for y in r.split("|")] + [""]; t = dict(kind=x[0], type=x[1], cue=x[2], ask=x[3], cond=x[4], items=[]); u["tests"].append(t); p = None
            else: raise SystemExit("모르는 명령 " + ln)
        elif t is not None:
            if c in "-!":
                it = dict(hard=c == "!", s=r, gl="", src=""); t["items"].append(it)
                m = re.search(r"\s\*\s(.+)$", it["s"])
                if m: it["gl"] = m[1]; it["s"] = it["s"][:m.start()]
                m = re.search(r"\s*\{([^{}|]*(?:응용|모의|수능|교과서|EBS))\}$", it["s"])
                if m: it["src"] = m[1]; it["s"] = it["s"][:m.start()]
            elif c in "w>=:%": it[{"w": "w", ">": "f", "=": "a", ":": "why", "%": "tr"}[c]] = r
            else: raise SystemExit("모르는 줄 " + ln)
        else: p["body"].append((c, r) if c in "^|~." else ("d", ln.strip()))
    return W, U
def ex(s):  # 예문: [[주어|S]] ((수식어)) {1|V} {>1}
    s = re.sub(r"\[\[(.+?)\|(.*?)\]\]", r'<span class="s1" data-l="\2">\1</span>', s)
    s = re.sub(r"\(\((.+?)\)\)", r'<span class="m">\1</span>', s)
    s = re.sub(r"\{>(\d+)\}", r'<span class="v a" data-l="">\1</span>', s)
    s = re.sub(r"\{(\d+)\|(.*?)\}", r'<span class="v" data-l="\2">\1</span>', s)
    return tx(s)
def tx(s):
    s = re.sub(r"(?<!_)___(?!_)", '<span class="fill"></span>', s)
    s = re.sub(r"__(.+?)__", r"<u>\1</u>", s); s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\{(\d+)\}", r'<span class="bl">\1</span>', s)
def wd(w):  # 어구 한 덩어리는 줄 중간에서 끊지 않는다
    return " ".join(f'<span class="c">{x}</span>' for x in re.sub(r" / (?![^\[]*\])", " /\n", tx(w)).split("\n"))
KO = lambda s: bool(re.search("[가-힣]", s))
gl = lambda g: f'<div class="g1"><span class="gl">* {g}</span></div>' if g else ""
nb = lambda s: s.replace(" → ", "\u00a0→\u00a0").replace('</span> ', '</span>\u00a0').replace("✕ ", "✕\u00a0").replace("ⓐ ", "ⓐ\u00a0").replace("ⓑ ", "ⓑ\u00a0").replace(" / ", "\u00a0/ ")  # 정답의 화살표·번호 앞뒤에서 줄이 안 바뀌게
def rows(f):
    return "".join('<div class="wr en">' + "".join("<i></i>" if x == "___" else f"<span>{x.strip()}</span>" if x.strip() else "" for x in re.split(r"(___)", r)) + "</div>" for r in f.split("|"))
def content(i, it):
    meta = (f'<span class="src">{it["src"]}</span>' if it["src"] else "") + ('<span class="hard">고난도</span>' if it["hard"] else "")
    q = tx(it["s"]); k = it["s"].count("__") // 2; ab = iter("ⓐⓑⓒ")
    if k > 1 and it.get("ox"): q = re.sub("<u>", lambda m: f'<span class="ab">{next(ab)}</span><u>', q)
    return f'<div class="{"ko" if KO(it["s"]) else "q en"}">{q}{meta}</div>' + (f'<div class="wd en">{wd(it["w"])}</div>' if it.get("w") else "") + (rows("→ " + it["f"]) if it.get("f") else "") + gl(it["gl"])
def main(week):
    W, U = load(week); ed = " " + W["ed"] if W["ed"] else ""
    wm = f'<img class="wm" src="{A}/leejae-logo-bubble-black.png">'
    def page(b, cls="", x=""): return f'<section class="pg {cls}" {x}>{wm}{b}<div class="foot"><span>Secret 문법과 서술형{ed} · {W["n"]}주차 {W["topic"]}</span><b></b></div></section>'
    def head(u, a, z): return f'<div class="head"><span class="unit">UNIT</span><span class="n">{u["no"]:02d}</span><h1>{u["title"]}</h1><div class="badge"><b>{a}</b><span>{z}</span></div></div>'
    def body(B):
        o = ""; tb = []
        def flush():
            nonlocal tb
            if not tb: return ""
            n = max(len(r) for r in tb); h = '<table class="r">'
            for r in tb:
                h += "<tr>" + "".join(f'<td{" class=key" if c.startswith("=") else ""}{f" colspan={n-len(r)+1}" if j == len(r)-1 and len(r) < n else ""}>{tx(c.lstrip("="))}</td>' for j, c in enumerate(r)) + "</tr>"
            tb = []; return h + "</table>"
        for c, r in B:
            if c == "|": tb.append([x.strip() for x in r.split("|")]); continue
            o += flush()
            o += {"d": lambda: f"<p>{tx(r)}</p>", "^": lambda: '<div class="chips">' + "".join(f"<span>{x.strip()}</span>" for x in r.split(";")) + "</div>", "~": lambda: f'<div class="ex en">{ex(r)}</div>', ".": lambda: f'<div class="eg">{tx(r)}</div>'}[c]()
        return o + flush()
    H = ""; T = ""
    for u in U:
        b = head(u, "개념", u["topic"]) + f'<p class="lead">{tx(u["lead"])}</p><div class="warm"><h2>먼저 풀어 보기 <small>{u["warm_ask"]}</small></h2>'
        for i, it in enumerate(u["warm"], 1):
            fix = "" if it.get("f") or "___" in it["s"] else '<div class="fix"><i></i>→<i></i></div>'
            b += f'<div class="i"><span class="tag">{i}</span><div>{content(i, it).replace("q en", "en")}{fix}</div></div>'
        b += '</div><div class="clue"><h2>답을 찾는 열쇠</h2>'
        for i, p in enumerate(u["points"], 1): b += f'<div class="pt"><span class="tag">{i}</span><div><h3>{tx(p["t"])}</h3>{body(p["body"])}</div></div>'
        b += '<div class="box">' + "".join(f'<div class="warn"><b>{p["b"]}</b><div><b>{tx(p["t"])}</b>{body(p["body"])}</div></div>' for p in u["boxes"]) + "</div></div>"
        H += page(b, "con", f'data-u="{u["no"]}"')
        b = head(u, "필기", u["topic"]) + '<div class="note">' + "".join(f'<div class="nb" style="flex:3"><h3><span class="tag">{i}</span>{re.sub(r"[{]>?[0-9]+[^{}]*[}]", "( &nbsp; &nbsp; )", re.sub("[*_]{2}", "", p["t"]))}</h3><div></div></div>' for i, p in enumerate(u["points"], 1))
        if u["boxes"]: b += f'<div class="nb" style="flex:1.5"><h3><span class="acc">{u["boxes"][0]["b"]}</span>{tx(u["boxes"][0]["t"])}</h3><div></div></div>'
        H += page(b + '<div class="nb x" style="flex:none;height:39mm"><h3>오늘 배운 문법으로 내 문장 쓰기</h3><div></div></div></div>')
        L = ""
        for n, t in enumerate(u["tests"], 1):
            for i, it in enumerate(t["items"], 1):
                it["ox"] = card = t["type"] != "wr"; bar = ""
                if card:
                    k = max(1, it["s"].count("__") // 2) if t["type"] == "ox" else 1
                    OX = '<span class="ox"><b>O</b><b>X</b></span>'
                    for j in range(k):
                        lab = ("ⓐⓑⓒ"[j] + " " if k > 1 else "") + t["cue"]
                        bar += {"ox": f'<div class="ans">{lab}<i></i>{OX}고치기<i></i></div>', "fx": f'<div class="ans">틀린 부분<i></i>→ 고치기<i></i></div>', "fo": f'<div class="ans">{OX.replace("<b>X</b>", "")}틀린 부분<i></i>→ 고치기<i></i></div>', "jd": f'<div class="ans">{OX}{lab}<i></i></div>'}[t["type"]]
                th = f'<div class="th" data-h="1"><span class="big">Test {n}</span><p class="ask">{"<span class=rl>실전</span>" if t["kind"].startswith("실전") else ""}{tx(t["ask"])}{f"""<br><span class="cond">조건: {tx(t["cond"])}</span>""" if t["cond"] else ""}</p></div>' if i == 1 else ""
                L += f'<div class="{"t1" if card else "t2"}" data-k="{t["kind"]}">{th}<div class="it{" hot" if it["hard"] else ""}"><span class="tag">{i}</span><div>{content(i, it)}{bar}</div></div></div>'
        H += page(head(u, "", u["topic"]) + f'<div class="items">{L}</div>', "tests", f'data-u="{u["no"]}"')
        num = lambda X: " · ".join(f'<span class="acc">{i}</span> {x}' for i, x in enumerate(X, 1))
        L = f'<div><div class="ah">개념</div><div class="a"><span></span><div><b class="v">빈칸</b> {num(u["blanks"])}<br><b class="v">먼저 풀어 보기</b> {num(u["warmans"])}</div></div></div>'
        for n, t in enumerate(u["tests"], 1):
            for i, it in enumerate(t["items"], 1):
                a = it["a"]; en = not KO(a) and t["type"] == "wr"
                L += f'<div>{f"""<div class="ah" data-t="{n}">Test {n} {t["kind"]}</div>""" if i == 1 else ""}<div class="a"><span class="num">{i}</span><div><span class="{"en" if en else ""}"{"" if en else " style=font-weight:700"}>{a}</span><br>{it.get("why", "")}{f"<p>{it["tr"]}</p>" if it.get("tr") else ""}</div></div></div>'
        L += '<div><p style="font-size:7.5pt;color:#66615b">문항 출처' + (f'(쎄듀)<br>{u["src"].replace(" | ", "<br>")}' if u.get("src") else ": RANK 77 고등 영어 서술형(쎄듀)") + "</p></div>"
        T += page(head(u, "정답", "해설") + f'<div class="two"><div></div><div></div></div><div class="pool">{nb(L)}</div>', "answers", f'data-u="{u["no"]}"')
    logo = f'<img src="{A}/leejae-logo-bubble-black.png" style="width:25mm;display:block">'
    cover = f'''<section class="pg cv"><div class="up"><div class="top"><span>GRAMMAR &amp; WRITING</span><span class="jua wk">{ed.strip()} {W["n"]}주차</span></div>
<div class="jua t1"><i>S</i>ecret</div><div class="jua t2">문법과 서술형</div><div class="ex en">{ex(W["cover"])}</div></div><div class="band jua">틀린 곳을 찾고, 바르게 쓴다.</div>
<div class="dn"><div class="toc">{"".join(f"<div><span>{u['no']:02d}</span>{u['title']}</div>" for u in U)}</div>{logo}</div></section>'''
    css = (HERE / "style.css").read_text(encoding="utf-8").replace("url(A", f"url({A}") + (".rl{background:var(--ink);color:#fff;border-radius:.8mm;padding:.3mm 1.8mm .5mm;margin-right:2mm;font-size:8.6pt}.answers .a{font-size:8.3pt;line-height:1.5;margin-bottom:2.1mm}.answers .ah{margin-bottom:2mm}" if ed else "")
    js = (HERE / "layout.js").read_text(encoding="utf-8")
    (HERE / week / "secret.html").write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형{ed} {W["n"]}주차</title><link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet"><style>{css}</style><body>{cover}{H}{T}<script>{js}</script></body></html>', encoding="utf-8")
if __name__ == "__main__": main(sys.argv[1])
