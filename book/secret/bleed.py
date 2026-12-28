"""실력편 내지 인쇄용(216×303mm, 사방 재단 여백 3mm). 먼저 python bind.py adv로 bind-adv/book.pdf를 만들어 둔다.
python bleed.py → bind-adv/inner.pdf. 표지 4면을 뺀 본문을 그대로 옮기고, 종이 끝에 닿는 색(장 표지의 주머니와 세로선, 속표지의 세로선)만 여백까지 잇는다."""
import pathlib, collections
import numpy as np, pymupdf as m
O = pathlib.Path(__file__).parent.resolve() / "bind-adv"; k = 72 / 25.4; b = 3 * k; W, H = 210 * k, 297 * k
a = m.open(O / "book.pdf"); N = len(a) - 4; d = m.open(); kinds = collections.Counter()
for i in range(N):
    s = a[i + 2]; w, h = s.rect.width, s.rect.height; assert abs(w - W) < 1 and abs(h - H) < 1
    p = d.new_page(width=W + 2 * b, height=H + 2 * b); p.show_pdf_page(m.Rect(b, b, b + w, b + h), a, i + 2)
    fill = lambda pts, c: p.draw_polyline([(x + b, y + b) for x, y in pts], color=None, fill=c, closePath=True, width=0)
    for v in s.get_drawings():
        r, c = v["rect"], v.get("fill")
        if c and min(c) > .99: continue
        if v["type"] == "f" and r.width < 2 and r.y0 < .5:                      # 세로선
            fill([(r.x0, -b), (r.x1, -b), (r.x1, 1), (r.x0, 1)], c); kinds["세로선 위"] += 1
            if r.y1 > h - .5: fill([(r.x0, h - 1), (r.x1, h - 1), (r.x1, H + b), (r.x0, H + b)], c); kinds["세로선 아래"] += 1
        elif v["type"] == "f" and r.x0 < .5 and r.x1 > w - .5 and r.y1 > h - .5:  # 주머니
            (x0, y0), (x1, y1) = v["items"][0][1:]; (x2, y2), (x3, y3) = v["items"][2][1:]
            L = lambda x: y0 + (y1 - y0) / (x1 - x0) * (x - x0); R = lambda x: y2 + (y3 - y2) / (x3 - x2) * (x - x2)
            fill([(-b, L(-b)), (1, L(1)), (1, h - 1), (w - 1, h - 1), (w - 1, R(w - 1)), (W + b, R(W + b)), (W + b, H + b), (-b, H + b)], c); kinds["주머니"] += 1
        elif v["type"] == "s" and r.x0 < .5 and r.x1 > w - .5:                    # 주머니 윗선
            for x, y, f in ((-b - 3, 3, L), (w - 3, W + b + 3, R)): p.draw_line((x + b, f(x) + b), (y + b, f(y) + b), color=v["color"], width=v["width"])
            kinds["주머니 선"] += 1
    p.set_bleedbox(p.rect); p.set_trimbox(m.Rect(b, b, b + W, b + H))
d.set_toc([[l, t, q - 2] for l, t, q in a.get_toc() if 3 <= q <= N + 2 and l == 1] or [])
d.set_metadata(dict(title="Secret 문서 실력편 내지 인쇄용", author="이재,영어")); d.save(O / "inner.pdf", garbage=4, deflate=True)
# 검사: 글자와 그림이 책과 같은지, 재단선에 닿은 색이 여백 끝까지 이어지는지, 재단선 가까이에 잘릴 내용이 없는지
d = m.open(O / "inner.pdf"); bad = []; near = []; words = 0; n = 20; Z = m.Matrix(n / b, n / b)
im = lambda t, **q: np.frombuffer((z := t.get_pixmap(matrix=Z, colorspace=m.csGRAY, **q)).samples, np.uint8).reshape(z.height, z.stride)[:, :z.width].astype(int)
for i, q in enumerate(d):
    s = a[i + 2]
    x, y = [[(v[4], v[0] - o, v[1] - o) for v in t.get_text("words")] for t, o in ((s, 0), (q, b))]; words += len(x)
    if len(x) != len(y) or any(u[0] != v[0] or abs(u[1] - v[1]) > .1 or abs(u[2] - v[2]) > .1 for u, v in zip(x, y)): bad.append(("글자", i + 1))
    A, B = im(s), im(q); C = B[n:, n:]; h_, w_ = min(A.shape[0], C.shape[0]) - 6, min(A.shape[1], C.shape[1]) - 6
    D = abs(A[6:h_, 6:w_] - C[6:h_, 6:w_])
    if (D > 90).mean() > .0005: bad.append(("그림", i + 1, round(float((D > 90).mean()), 5)))
    for nm, e, t in (("좌", B[:, 1], B[:, n + 2]), ("우", B[:, -2], B[:, -n - 3]), ("상", B[1], B[n + 2]), ("하", B[-2], B[-n - 3])):
        if abs(int((t < 200).sum()) - int((e < 200).sum())) > 45 or bool((t < 235).any()) != bool((e < 235).any()): bad.append((nm, i + 1, int((t < 200).sum()), int((e < 200).sum())))
    T = [v for v in y if v[1] < 5 * k or v[2] < 5 * k] + [v for v in q.get_text("words") if v[2] - b > W - 5 * k or v[3] - b > H - 5 * k]
    if T: near.append((i + 1, T[0]))
print(f"내지 {len(d)}쪽 {d[0].rect.width / k:.0f}×{d[0].rect.height / k:.0f}mm, 재단 {d[0].trimbox.width / k:.0f}×{d[0].trimbox.height / k:.0f}mm |", dict(kinds), f"| 낱말 {words} | 재단선 5mm 안 글자 {near} | 문제", len(bad), *bad[:20])
