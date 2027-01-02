# 클리닉 30문항: python clinic.py week01 → week01/clinic.txt를 읽어 clinic.pdf(문제)와 clinickey.pdf(정답과 해설)를 만들고 검산한다
# 원고 문법은 hw.txt와 같고 @area 단원 | 문항 번호들 을 더 쓴다. 문항은 1~30번으로 이어 매긴다.
import re, sys, os, shutil, subprocess, tempfile, fitz
from make import load, tx, content, nb, HERE, A
from hw import lab, verify, AB
TYPES = {"bl", "pick", "ox", "fo", "jd", "wr", "para"}
JS = """document.fonts.ready.then(()=>{const mm=96/25.4,bad=[],$=(s,e=document)=>[...e.querySelectorAll(s)];
$('.flow').forEach(p=>{const box=p.querySelector('.items'),B=[...box.children],n=B.length,g=2*mm,h=B.map(b=>b.offsetHeight),R=p.querySelector('.rep').offsetHeight+g,W=p.querySelector('.who').offsetHeight+4*mm,H=box.clientHeight+R-g+W-4*mm;
 let best=null;for(let T=2;T<=8&&!best;T+=2){const memo={};const f=(i,t)=>{if(i==n)return t==0?[0,[]]:null;if(!t)return null;const key=i+','+t;if(key in memo)return memo[key];let r=null,s=-g;const lim=H-(t==T?W:0)-(t==1?R:0);
  for(let j=i;j<n;j++){s+=h[j]+g;if(s>lim)break;const q=f(j+1,t-1);if(q){const c=((lim-s)/mm)**2+q[0]+(j+1<n&&!B[j+1].querySelector('.th')?150:0);if(!r||c<r[0])r=[c,[j+1,...q[1]]]}}return memo[key]=r};best=f(0,T)}
 if(!best){bad.push('문항이 안 들어감');return}
 let i=0,last=p;best[1].forEach((e,k)=>{const q=k?p.cloneNode(true):p;if(k){last.after(q);last=q}q._b=B.slice(i,e);i=e});
 let q=p;best[1].forEach((_,k)=>{const it=q.querySelector('.items');it.innerHTML='';it.append(...q._b);if(k)q.querySelector('.who').remove();if(k<best[1].length-1)q.querySelector('.rep').remove();
  q.querySelector('.badge b').textContent=q._b[0].dataset.n+'–'+q._b.at(-1).dataset.n+'번';q=q.nextElementSibling})});
$('.key').forEach(p=>{const pool=p.querySelector('.pool'),B=[...pool.children];pool.remove();const blank=p.cloneNode(true);let q=p,c=$('.two>div',q),k=0;
 B.forEach(b=>{c[k].append(b);const over=()=>c[k].lastElementChild.getBoundingClientRect().bottom>q.querySelector('.two').getBoundingClientRect().bottom;
  if(over()){const mv=[b];while(mv[0].previousElementSibling&&mv[0].previousElementSibling.classList.contains('ah'))mv.unshift(mv[0].previousElementSibling);if(++k>1){const m=blank.cloneNode(true);q.after(m);q=m;c=$('.two>div',q);k=0}c[k].append(...mv);if(over())bad.push('정답 칸')}})});
$('.pg').forEach((p,i)=>{p.querySelector('.foot b').textContent=i+1;const lim=p.getBoundingClientRect().bottom-16*mm;
 $('.blk,.rep',p).forEach(e=>{if(e.getBoundingClientRect().bottom>lim+1||e.scrollWidth>e.clientWidth+2)bad.push((i+1)+'쪽 넘침')});
 const K=$('.blk',p);K.forEach((e,j)=>{if(j&&e.getBoundingClientRect().top<K[j-1].getBoundingClientRect().bottom-1)bad.push((i+1)+'쪽 겹침')})});
document.title+=bad.length?' OVERFLOW '+bad.join(' / '):' OK'})"""
CSS = """.items{justify-content:space-between}.items .th{margin:0 0 3mm}.blk{--x:0}.items>.blk:not(:first-child)>.th{margin-top:3.5mm}
.th .big{font-size:12.5pt}.items .t1 .hot{border:.8pt solid #a9a9a9}
.t1 .it{padding-top:2mm}.rep{margin-top:4mm;border-collapse:collapse;width:100%;font-size:8.8pt;flex:none}
.rep td,.rep th{border:.6pt solid #8d8d8d;padding:1.5mm 2.5mm;text-align:left;font-weight:500}.rep th{font-weight:700;white-space:nowrap}.rep td.s{width:30mm;text-align:right}
.rep .no{letter-spacing:.02em;word-spacing:1.4mm}.a{grid-template-columns:7mm 1fr}
.items .it .q{line-height:1.42}.t1 .ans{height:9.6mm;margin-top:1.2mm;padding-bottom:1.6mm}.t1 .ans+.ans{height:8.4mm}.t1 .it{padding-top:1.5mm}.t1 .ox{margin-bottom:-.9mm}
.items{padding-top:3mm}.items .th{padding-bottom:2mm;margin-bottom:2.4mm}.items>.blk:not(:first-child)>.th{margin-top:2.5mm}.bk{line-height:1.7}.pbox{padding:3.5mm 5mm;font-size:11.6pt;line-height:1.7}.fx2 span{height:8.5mm}.rep{margin-top:3mm}.rep td,.rep th{padding:1mm 2.5mm}"""
def item(i, t, x):
    y = t["type"]; hard = '<span class="hard">고난도</span>' if x["hard"] else ""; OX = '<span class="ox"><b>O</b><b>X</b></span>'
    if y == "bl": c = f'<div class="bk">{tx(x["s"])}</div>'
    elif y == "pick": c = '<div class="q en">' + re.sub(r"\[.+?\]", lambda m: f'<span class="pk">{m[0]}</span>', x["s"]) + hard + '</div><div class="why">근거<i></i></div>'
    elif y == "para": c = f'<div class="pbox">{lab(x["s"])}{hard}</div>' + '<div class="fx2"><span>기호<i></i></span><span>틀린 부분<i></i></span><span>고치기<i></i></span></div>' * 2
    elif y == "wr": c = content(i, x)
    else:
        k = x["s"].count("__") // 2; c = f'<div class="q en">{lab(x["s"]) if k > 1 else tx(x["s"])}{hard}</div>'
        if y == "ox": c += "".join(f'<div class="ans">{AB[j] + " " if k > 1 else ""}{t["cue"]}<i></i>{OX}고치기<i></i></div>' for j in range(k))
        elif y == "jd": c += f'<div class="ans">{OX}{t["cue"]}<i></i></div>'
        else: c += f'<div class="ans">{OX.replace("<b>X</b>", "")}틀린 부분<i></i>→ 고치기<i></i></div>'
    return f'<div class="it{" hot" if x["hard"] else ""}"><span class="tag">{i}</span><div>{c}</div></div>'
def browser():
    for p in ("/opt/pw-browsers/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", shutil.which("google-chrome"), shutil.which("chromium")):
        if p and os.path.isfile(p): return p
    raise SystemExit("크롬이나 엣지를 찾지 못했습니다")
def main(week):
    raw = (HERE / week / "clinic.txt").read_text(encoding="utf-8"); area = re.findall(r"^@area (.+?) \| (.+)$", raw, re.M)
    tmp = HERE / week / "_clinic.txt"; tmp.write_text(re.sub(r"^@area .+\n", "", raw, flags=re.M), encoding="utf-8")
    W, U = load(week, tmp.name); tmp.unlink(); T = U[0]["tests"]; verify(U)
    assert [len(t["items"]) for t in T] == [3, 5, 5, 5, 3, 2, 2, 4, 1], "유형별 문항 수가 다름"
    for x in T[4]["items"]: assert "→" not in x["a"] or "__" + re.search("✕ (.+?) →", x["a"])[1] + "__" in x["s"], x["a"]
    assert T[8]["items"][0]["s"].count("__") == 10 and T[8]["items"][0]["a"].count("→") == 2, "글 속에서 찾기 밑줄·정답 수"
    n = 0; L = K = ""; bl = 0
    for s, t in enumerate(T, 1):
        assert t["type"] in TYPES, t["type"]; y = t["type"]; K += f'<div class="ah">STEP {s} {t["kind"]}</div>'
        for j, x in enumerate(t["items"]):
            n += 1; assert x.get("a") and (y == "bl" or x.get("why")), n
            cond = f'<br><span class="cond">조건: {tx(t["cond"])}</span>' if t["cond"] else ""
            th = f'<div class="th"><span class="big">STEP {s}</span><p class="ask">{t["ask"]}{cond}</p></div>' if j == 0 else ""
            L += f'<div class="blk {"t1" if y in ("ox", "fo", "jd") else "t2" if y == "wr" else ""}" data-n="{n}">{th}{item(n, t, x)}</div>'
            if y == "bl":
                z = [q.strip() for q in x["a"].split(";;")]; a = " · ".join(f'<span class="acc">({bl + i})</span> {q}' for i, q in enumerate(z, 1)); bl += len(z); K += f'<div class="a"><span class="num">{n}</span><div style="font-weight:700">{a}</div></div>'; continue
            en = y == "wr"; why = re.sub(" (?=[ⓑⓒⓓⓔ])", "<br>", x["why"]); tr = f'<p>{x["tr"]}</p>' if x.get("tr") else ""
            K += f'<div class="a"><span class="num">{n}</span><div><span class="{"en" if en else ""}"{"" if en else " style=font-weight:700"}>{x["a"].replace(";;", "<br>")}</span><br>{why}{tr}</div></div>'
    nums = sorted(int(v) for _, r in area for v in r.split()); assert n == 30 and nums == list(range(1, 31)), (n, "문항 수나 @area 번호가 맞지 않음")
    rep = '<table class="rep"><tr><th>단원</th><th>문항 번호 (틀린 번호에 ○)</th><th>맞은 개수</th></tr>' + "".join(f'<tr><th>{a}</th><td class="no">{r}</td><td class="s">/ {len(r.split())}</td></tr>' for a, r in area) + "</table>"
    head = lambda h, b, z: f'<div class="head"><span class="unit">WEEK</span><span class="n">{int(W["n"]):02d}</span><h1>{h}</h1><div class="badge"><b>{b}</b><span>{z}</span></div></div>'
    foot = f'<div class="foot"><span>Secret 문법과 서술형{W["ed"] and " " + W["ed"]} · {W["n"]}주차 {W["topic"]} · 클리닉</span><b></b></div>'
    H = f'<section class="pg hw flow">{head("클리닉 30문항", "", W["topic"])}<div class="who"><span>이름<i></i></span><span>날짜<i></i></span><span>맞은 개수<i></i>/ 30</span></div><div class="items">{L}</div>{rep}{foot}</section>'
    K = f'<section class="pg hw key">{head("클리닉 정답과 해설", "해설", W["topic"])}<div class="two"><div></div><div></div></div><div class="pool">{nb(K)}</div>{foot}</section>'
    css = "".join((HERE / f).read_text(encoding="utf-8") for f in ("style.css", "print.css", "hw.css")).replace("url(A", f"url({A}") + CSS
    for f, name, b in (("clinic", "클리닉", H), ("clinickey", "클리닉 해설", K)):
        p = HERE / week / f"{f}.html"; o = p.with_suffix(".pdf"); o.unlink(missing_ok=True)
        p.write_text(f'<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>Secret 문법과 서술형 {W["ed"] and W["ed"] + " "}{W["n"]}주차 {name}</title><style>{css}</style><body>{b}<script>{JS}</script></body></html>', encoding="utf-8")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            subprocess.run([browser(), "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={d}", "--virtual-time-budget=10000", "--no-pdf-header-footer", f"--print-to-pdf={o}", p.resolve().as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        d = fitz.open(o); print(f, len(d), "쪽 |", d.metadata["title"])
if __name__ == "__main__": main(sys.argv[1])
