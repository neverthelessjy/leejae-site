"""실력편 인쇄용 표지(책등 + 재단 여백 3mm + 재단선). 먼저 python bind.py adv로 표지 네 면(bind-adv/c-*.pdf)을 만들어 둔다.
python press.py [쪽수 206] [모조지 두께 .11] → bind-adv/press.pdf (1쪽 바깥면, 2쪽 안쪽 면)
책등 = 두께 × 쪽수 ÷ 2 + 0.5 (드라이브 '쎄네카 계산.xlsx'의 양면 공식. 모조 80g .09, 100g .11, 120g .14)"""
import re, sys, pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
import pymupdf as m
H_ = pathlib.Path(__file__).parent.resolve(); O = H_ / "bind-adv"; A = "../../../promo/assets"
n = int(sys.argv[1]) if len(sys.argv) > 1 else len(m.open(O / "book.pdf")) - 4; th = float(sys.argv[2]) if len(sys.argv) > 2 else .11
sp = round(th * n / 2 + .5, 1); B, S = 3, 8; W, H = 420 + sp, 297; k = 72 / 25.4; R = 210 + sp  # R: 오른쪽 면의 왼쪽 끝
print(f"{n}쪽, 두께 {th} → 책등 {sp}mm")
VB = tuple(float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', (O / "c-front.html").read_text(encoding="utf-8")).groups())  # 앞·뒤표지 그림은 594.96×841.92, 안쪽 면(cover.py의 PK)은 595.5×842.25 눈금으로 그려져 있다
class G:  # 주머니 입구의 높이와 사선(mm)
    def __init__(g, vw, vh): g.qx, g.qy = 210 / vw, 297 / vh; g.Y0, g.Y1, g.X = 570 * g.qy, 611.25 * g.qy, 37.5 * g.qx; g.sl = (g.Y1 - g.Y0) / g.X; g.xr = (vw - 558) * g.qx
F, I = G(*VB), G(595.5, 842.25); q = F.qx
TOP, PKT, INK = "#1f3f66", "#172f4e", "#0b1a2e"
def bg(pts):  # 주머니와 입구 선. pts는 재단 여백까지 이어지는 점들
    p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
    return f'<polygon points="{p} {pts[-1][0]:.3f},{H + B} {pts[0][0]:.3f},{H + B}" fill="{PKT}"/><polyline points="{p}" fill="none" stroke="{INK}" stroke-width="{2.25 * q:.3f}"/>'
fr = lambda g, x, l=0, r=0: [(x - l, g.Y0 - l * g.sl), (x + g.X, g.Y1), (x + 558 * g.qx, g.Y1), (x + 210 + r, g.Y1 - (g.xr + r) * g.sl)]
line = lambda x: f'<rect x="{x:.3f}" y="{-B}" width="{.75 * q:.3f}" height="{B + 2}" fill="#e6ebe8"/>'
half = 1.125 * q
out = bg([(-B, F.Y0 + half), (R + half / F.sl, F.Y0 + half)] + fr(F, R, 0, B)[1:]) + line(603 * .75 * q) + line(R + 190 * .75 * q)
inn = bg(fr(I, 0, B, .5)) + bg(fr(I, R, .5, B)) + f'<rect x="210" y="{-B - 2}" width="{sp}" height="{H + 2 * B + 4}" fill="#fff"/>'  # 안쪽 책등은 본드가 붙는 자리라 비워 둔다
SPINE = f'''<div class="sp"><span style="left:42mm"><i>Secret</i><b>문서</b></span><span style="left:{134 - 3}mm;font:700 11.5pt/1 'Nanum Myeongjo'">실력편</span></div><img src="{A}/leejae-logo-bubble-black.png" style="position:absolute;left:{B + 210 + (sp - 7.8) / 2}mm;bottom:{B + 19}mm;width:7.8mm">'''
def sheet(name, g, extra=""):
    f = O / f"press-{name}.html"
    f.write_text(f'''<!doctype html><html lang="ko"><meta charset="utf-8"><title>표지</title><link href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet"><style>@page{{size:{W + 2 * B}mm {H + 2 * B}mm;margin:0}}*{{margin:0;padding:0}}body{{width:{W + 2 * B}mm;height:{H + 2 * B}mm;position:relative;overflow:hidden;background:{TOP};-webkit-print-color-adjust:exact;print-color-adjust:exact}}svg{{overflow:visible;position:absolute;left:0;top:0;width:100%;height:100%}}
.sp{{position:absolute;left:{B + R}mm;top:{B}mm;width:297mm;height:{sp}mm;transform-origin:0 0;transform:rotate(90deg);color:#e6ebe8}}.sp span{{position:absolute;top:0;height:100%;display:flex;align-items:center;white-space:nowrap}}.sp i{{font:400 16pt/1 "Nanum Myeongjo";margin-right:2.6mm}}.sp b{{font:800 20pt/1 "Nanum Myeongjo"}}</style><body><svg viewBox="{-B} {-B} {W + 2 * B} {H + 2 * B}" preserveAspectRatio="none">{g}</svg>{extra}</body></html>''', encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(H_ / "../../promo/render.ps1"), str(f), "pdf"], check=True, stdout=subprocess.DEVNULL)
    return m.open(f.with_suffix(".pdf"))
with ThreadPoolExecutor(2) as ex: a, b = ex.map(lambda t: sheet(*t), [("out", out, SPINE), ("in", inn)])
o = B + S; d = m.open(); mm = lambda x0, y0, x1, y1: m.Rect(x0 * k, y0 * k, x1 * k, y1 * k)
for g, l, r in ((a, "back", "front"), (b, "inside", "about")):
    assert len(g) == 1 and abs(g[0].rect.width - (W + 2 * B) * k) < 1.5 and abs(g[0].rect.height - (H + 2 * B) * k) < 1.5, g[0].rect
    p = d.new_page(width=(W + 2 * o) * k, height=(H + 2 * o) * k)
    p.show_pdf_page(mm(S, S, S + W + 2 * B, S + H + 2 * B), g, 0, keep_proportion=False)
    for f, x in ((l, 0), (r, R)):  # 면의 가장자리 1mm는 밑그림에 맡겨 이음매가 비치지 않게 한다
        c = m.open(O / f"c-{f}.pdf"); z = c[0].rect; u, v = z.width / 210, z.height / 297
        p.show_pdf_page(mm(o + x + 1, o + 1, o + x + 209, o + H - 1), c, 0, keep_proportion=False, clip=m.Rect(u, v, z.width - u, z.height - v))
    for x in (o, o + 210, o + R, o + W):  # 재단선과 책등 접는 선
        for y0, y1 in ((1, S - 1.5), (H + 2 * o - S + 1.5, H + 2 * o - 1)): p.draw_line((x * k, y0 * k), (x * k, y1 * k), color=(0, 0, 0), width=.3)
    for y in (o, o + H):
        for x0, x1 in ((1, S - 1.5), (W + 2 * o - S + 1.5, W + 2 * o - 1)): p.draw_line((x0 * k, y * k), (x1 * k, y * k), color=(0, 0, 0), width=.3)
    p.set_bleedbox(mm(S, S, S + W + 2 * B, S + H + 2 * B)); p.set_trimbox(mm(o, o, o + W, o + H))
d.set_metadata(dict(title=f"Secret 문서 실력편 표지 인쇄용 (책등 {sp}mm)", author="이재,영어")); d.save(O / "press.pdf", garbage=4, deflate=True)
# 검사: 치수, 재단 여백 끝까지 색이 찼는지, 안쪽 책등이 비었는지
d = m.open(O / "press.pdf"); bad = []
for i, p in enumerate(d):
    t, bl = p.trimbox, p.bleedbox
    if abs(t.width / k - W) > .05 or abs(t.height / k - H) > .05 or abs(bl.width / k - W - 6) > .05: bad.append(f"치수 {t}")
    x = p.get_pixmap(dpi=200); z = 200 / 25.4; at = lambda a_, b_: x.pixel(int(a_ * z), int(b_ * z)); e = .25
    side = [(S + e, S + e + j * .5) for j in range(int((H + 5) * 2))] + [(S + W + 6 - e, S + e + j * .5) for j in range(int((H + 5) * 2))] + [(S + e + j * .5, yy) for j in range(int((W + 5) * 2)) for yy in (S + e, S + H + 6 - e)]
    w = [c for c in side if min(at(*c)) > 235 and not (i == 1 and o + 209.5 < c[0] < o + R + .5)]
    if w: bad.append(f"{i + 1}쪽 빈 여백 {len(w)}곳 {w[:3]}")
    if i == 1 and any(min(at(o + 210 + sp / 2, y)) < 250 for y in range(S + 1, S + H + 5)): bad.append("안쪽 책등에 색")
print("인쇄용 표지", [f"{p.trimbox.width / k:.1f}×{p.trimbox.height / k:.1f}mm" for p in d], "| 문제", len(bad), *bad)
