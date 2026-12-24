# 완성본 secret.html에 print.css를 덧씌워 출력용 print.html/pdf를 만들고 완성본과 대조한다: python print.py week01 [week02 ...]
import sys, pathlib, subprocess, fitz
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).parent
def ink(d):  # 종이를 덮는 잉크 비율(%)
    t = 0
    for p in d:
        x = p.get_pixmap(dpi=40, colorspace=fitz.csGRAY); t += 100 - sum(x.samples) / len(x.samples) / 2.55
    return t / len(d)
def run(wk):
    s = (H / wk / "secret.html").read_text(encoding="utf-8")
    assert s.count("</style>") == 1
    s = s.replace("</style>", (H / "print.css").read_text(encoding="utf-8") + "</style>").replace("</title>", " 출력용</title>")
    (H / wk / "print.html").write_text(s, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(H / "../../promo/render.ps1"), str(H / wk / "print.html"), "pdf"], check=True, stdout=subprocess.DEVNULL)
    a, b = fitz.open(H / wk / "secret.pdf"), fitz.open(H / wk / "print.pdf")
    # 쪽마다 낱말과 자리가 완성본과 같은지 본다
    W = lambda p: sorted((w[4], w[0], w[1]) for w in p.get_text("words"))
    bad = []
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b): bad.append(f"{i+1}쪽 없음"); continue
        x, y = W(a[i]), W(b[i])
        if [w[0] for w in x] != [w[0] for w in y]: bad.append(f"{i+1}쪽 글자 다름")
        else:
            # 같은 낱말이 여러 번 나오므로 가장 가까운 짝과의 거리를 잰다
            near = lambda P, Q: max((min(max(abs(p[1]-q[1]), abs(p[2]-q[2])) for q in Q if q[0] == p[0]) for p in P), default=0)
            m = max(near(x, y), near(y, x))
            if m > 6: bad.append(f"{i+1}쪽 자리 {m:.0f}pt")
    return (wk, len(b), "쪽 | 잉크", f"{ink(a):.1f}% → {ink(b):.1f}%", "|", b.metadata["title"].split("주차")[-1].strip(), "|", bad or "완성본과 일치")
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run, sys.argv[1:]): print(*r)
