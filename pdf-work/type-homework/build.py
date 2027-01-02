"""유형별 모음집 PDF -> 과제용 HTML. 사용법: python build.py <원본.pdf> <결과.html> [a|b]
a: 파랑 노트형(오른쪽 쓰기 칸), b: 검정+노랑 문제집형(줄 번호, OMR 답 칸)
원본 글자를 그대로 뽑아 다시 앉힌다(내용은 고치지 않음). 5지선다 유형 기준."""
import html, os, re, sys
import pymupdf

SRC, OUT = sys.argv[1], sys.argv[2]
STYLE = sys.argv[3] if len(sys.argv) > 3 else 'a'
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.relpath(os.path.join(HERE, '../../promo/assets'), os.path.dirname(os.path.abspath(OUT))).replace('\\', '/')
CIRC = '①②③④⑤'


def lines(doc):
    """왼쪽 단 -> 오른쪽 단 순서로 (글자, 기울임 표시 포함) 줄을 돌려준다."""
    out = []
    for page in doc:
        mid = page.rect.width / 2
        rows = []
        # 한글에서 만든 PDF는 기울임을 글꼴이 아니라 글자 행렬(Tm)로 표시한다
        raw = page.read_contents().decode('latin1')
        k = re.search(r'([\d.]+) [0.]+ [0.]+ -([\d.]+) [0.]+ [\d.]+ cm', raw)
        kx, ky = (float(k[1]), float(k[2])) if k else (1, 1)
        tms = [(float(m[2]) * kx, float(m[3]) * ky, abs(float(m[1])) > .1) for m in
               re.finditer(r'[-\d.]+ [-\d.]+ ([-\d.]+) [-\d.]+ ([-\d.]+) ([-\d.]+) Tm', raw)]

        # 밑줄은 글자가 아니라 가로선으로 그려져 있다(상자 테두리는 폭이 단 전체라 제외)
        unders = [d['rect'] for d in page.get_drawings() if d['rect'].height < 1.5 and 5 < d['rect'].width < 225]

        # 지문 상자: 왼쪽·오른쪽 세로선으로 범위를, 윗변 가로선으로 시작을 안다
        # (단이나 쪽을 넘어 이어지는 상자에는 윗변이 없다)
        strokes = [d['rect'] for d in page.get_drawings() if d['type'] == 's']   # 테두리 색은 파일마다 다르다
        boxes = {False: [], True: []}
        for r in sorted((r for r in strokes if r.width < 1 and 5 < r.height < 40), key=lambda r: r.y0):
            bx = boxes[r.x0 > mid]
            if bx and r.y0 - bx[-1][1] < 2:
                bx[-1][1] = max(bx[-1][1], r.y1)
            else:
                bx.append([r.y0, r.y1])

        def box(col, y):
            for i, (y0, y1) in enumerate(boxes[col]):
                if y0 < y < y1 and any(r.height < 1.5 and r.width > 150 and abs(r.y0 - y0) < 2 and (r.x0 > mid) == col for r in strokes):
                    return i

        def underlined(c):
            cx, by = (c['bbox'][0] + c['bbox'][2]) / 2, c['origin'][1]
            return any(.3 < u.y0 - by < 4 and u.x0 - .5 <= cx <= u.x1 + .5 for u in unders)

        def slanted(o):
            near = [t for t in tms if abs(t[1] - o[1]) < 1.5 and t[0] <= o[0] + .3]
            return bool(near) and max(near)[2]
        for b in page.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                x0, y0, x1, y1 = l['bbox']
                if y0 < 80 or y0 > 770:      # 머리글·쪽번호
                    continue
                t = ''
                l_right = x1
                prev = None
                for s in l['spans']:
                    for c in s['chars']:
                        if prev is not None and c['bbox'][0] - prev > 6:
                            t += '\x02'
                        prev = c['bbox'][2]
                        e = html.escape(c['c'], quote=False)
                        it = c['c'].strip() and (s['flags'] & 2 or slanted(c['origin']))
                        if c['c'] == '\xad':   # 원본에서 하이픈으로 보이는 글자
                            e = '-'
                        e = f'<i>{e}</i>' if it else e
                        t += f'<u>{e}</u>' if underlined(c) else e
                t = t.replace('</i><i>', '').replace('</u><u>', '').replace('</i><i>', '')
                rows.append((x0 > mid, round((y0 + y1) / 2), x0, t, l_right))
        rows.sort(key=lambda r: r[0])
        right = {c: max((r[4] for r in rows if r[0] == c), default=0) for c in (False, True)}

        def join(buf, col):
            buf = sorted(buf, key=lambda q: q[2])
            s = buf[0][3]
            for a, b in zip(buf, buf[1:]):
                s += ('\x02' if b[2] - a[4] > 6 else '') + b[3]
            # 오른쪽 끝까지 못 간 줄은 문단 끝
            return s + ('\x01' if max(q[4] for q in buf) < right[col] - 10 else '')
        for col in (False, True):            # 같은 높이의 조각은 한 줄로
            cur = sorted((r for r in rows if r[0] == col), key=lambda r: (r[1], r[2]))
            y, buf, last = None, [], None
            start = len(out)
            for r in cur:
                if y is None or r[1] - y > 4:
                    if buf: out.append(join(buf, col))
                    buf, y = [], r[1]
                buf.append(r)
            if buf: out.append(join(buf, col))
            # 새 상자가 시작하는 줄에 표시
            ys = []
            for r in cur:
                if not ys or r[1] - ys[-1] > 4:
                    ys.append(r[1])
            for i, yy in enumerate(ys):
                k = box(col, yy)
                if k is not None and k != last:
                    out[start + i] = '\x03' + out[start + i]
                last = k
    return out


plain = lambda s: re.sub(r'<[^>]+>|[\x01-\x04]', '', s)
squeeze = lambda s: re.sub(r'\s+', ' ', s.replace('\x02', '').replace('\x03', '')).strip()
def para(s):
    parts = s.strip().rstrip('\x01').split('\x01')
    out = parts[0]
    for x in parts[1:]:
        last = plain(out.split('\x01')[-1]).strip()
        # 문장 중간의 긴 줄은 문단 끝이 아니다(제목·서명 같은 짧은 줄, 선지 목록은 줄을 바꾼다)
        cut = len(last) < 45 or re.search(r'[.,?!:…”"’)\]]$', last) or re.match(r'\s*[①-⑤\[]', plain(x))
        out += ('\x01' if cut else '') + x
    return squeeze(out.replace('\x01', '<br>'))
flat = lambda s: squeeze(s.replace('\x01', ''))



def polish(h):
    """원본의 줄바꿈 자리에서 생긴 흠을 다듬는다(글자는 바꾸지 않음)."""
    h = re.sub(r'</u>(\s*)<u>', r'\1', h)                                # 줄이 바뀌며 끊긴 밑줄
    h = re.sub(r'(?<=[가-힣)])\s*(\*{2,3})\s*(?=[A-Za-z])', r' \1', h)     # 각주 사이 띄어쓰기
    h = re.sub(r'(?<=[다요]\.)\s*→', '<br>→', h)                          # 요약문 해석은 새 줄에서
    h = re.sub(r'(?:(?<=[가-힣])|(?<=[가-힣][.?!]))([②-⑤]) ', r'<br>\1 ', h)   # 해설 속 선지 풀이는 한 줄에 하나씩
    h = re.sub(r'(?<=다\.)① (?=[가-힣])', '<br>① ', h)
    h = re.sub(r'(?<=[다요]\.)(?=\([B-D]\) |진심을 담아)', '<br>', h)           # 붙어 있는 다음 문단·맺음말
    h = re.sub(r'_{3,}(?:\s+_{3,})+', lambda m: re.sub(r'\s', '', m[0]), h)   # 둘로 끊긴 빈칸
    return re.sub(r'_{20,}', lambda m: '<wbr>'.join(re.findall('_{1,4}', m[0])), h)   # 긴 빈칸 앞줄이 벌어지지 않게


def declutter(L, src):
    """합본에는 다음 유형의 제목과 저작권 안내문이 문항 뒤에 섞여 있다."""
    heads = {h.strip().replace(' ', '') for h in os.path.splitext(os.path.basename(src))[0].split('모음집', 1)[1].lstrip(' _0123456789').split(',')}
    kept, legal = [], False
    for t in L:
        p = re.sub(r'<[^>]+>|[\x01-\x04]', '', t).strip()
        legal = legal or p.startswith('본 자료는')
        if not legal and p.replace(' ', '') not in heads:
            kept.append(t)
        if legal and '금지하' in p + (kept[-1] if kept else '') or legal and p.endswith('있습니다.'):
            legal = not p.endswith('있습니다.')
    return kept


L = lines(pymupdf.open(SRC))
if os.environ.get('ONLY'):
    L = declutter(L, SRC)
SRC_RE = re.compile(r'^(20\d\d)_(\d+)월_(고\d)_(.+)_(\d+(?:[-~]\d+)?)$')
Q_RE = re.compile(r'^\s*(\d+)\.\s*(.+?)\s*\d+\)\s*(\[\d\s*점\])?$')
TITLE_RE = re.compile(r'^20\d\d년 고\d|유형별 모음집|^정답$')
A_RE = re.compile(r'^\s*(\d+)\)\s*([①-⑤])\s*$')
first_a = next(i for i, t in enumerate(L) if A_RE.match(plain(t)))
# 정답지 제목("2025년 고1 ... / 유형별 모음집 2 정답 / 유형")은 문제 쪽에 넣지 않는다
last_q = next((i for i, t in enumerate(L[:first_a]) if re.match(r'^20\d\d년 고\d', plain(t).strip())), first_a)

qs, q, mode = [], None, None
for t in L[:last_q]:
    p = plain(t).strip()
    if m := SRC_RE.match(p):
        q = dict(src=m.groups(), body='', given='', sum='', note='', ch=[], head='', cols=[], boxes=0); qs.append(q); mode = 'ask'
    elif q is None:
        continue
    elif mode == 'ask':                      # 지시문은 두세 줄로 나뉘기도 한다
        q['head'] += plain(t)
        if m := Q_RE.match(q['head'].strip()):
            q['n'], q['ask'] = int(m[1]), squeeze(m[2] + (' ' + m[3] if m[3] else '')); mode = 'body'
            ask = q['ask']
            q['type'] = ('given' if '주어진' in ask else 'sum' if '요약' in ask else
                         'none' if '밑줄 친 부분' in ask or '관계 없는' in ask else 'choice')
            if q['type'] == 'given' and '순서' in ask: q['type'] = 'order'
    else:
        if '\x03' in t:
            q['boxes'] += 1
            if mode == 'note': mode = 'body'
        t = t.replace('\x03', '')
        kind_ = q['type']
        if not p.replace('\uf000', '').strip():   # 요약문 화살표 줄
            continue
        if not q['body'] and re.match(r'^\[\d\s*점\]$', p):   # 배점이 지시문 다음 줄로 넘어간 경우
            q['ask'] += ' ' + p
            continue
        second = q['boxes'] >= 2
        if kind_ == 'sum' and re.match(r'^\(A\)\s*\(B\)', p):
            q['cols'] = re.findall(r'\([A-C]\)', p); mode = 'body'
        elif kind_ == 'choice' and re.match(r'^\(A\)\s*\(B\)\s*\(C\)$', p):
            q['cols'] = re.findall(r'\([A-C]\)', p)
        elif kind_ not in ('none', 'given') and ((p[:1] and p[0] in CIRC) or (mode == 'ch' and not p.startswith('정답'))):
            # 한 줄에 선지가 두 개 이상인 배열도 있다
            for part in re.split(f'(?=[{CIRC}])', t.replace('\x01', '')):
                x = plain(part).strip()
                if x[:1] and x[0] in CIRC:
                    q['ch'].append(part.replace(x[0], '', 1)); mode = 'ch'
                elif x:
                    q['ch'][-1] += part
        elif re.match(r'^\*+\s*[A-Za-z]', p):
            q['note'] += t.replace('\x01', ''); mode = 'note'
        elif mode == 'note':
            q['note'] += t.replace('\x01', '')
        elif kind_ == 'sum' and second:
            q['sum'] += t
        elif kind_ in ('given', 'order') and not second:
            q['given'] += t
        else:
            if kind_ == 'order' and re.match(r'^\([ABC]\)', p):
                t = '\x04' + t
            q['body'] += t
            q['rows_n'] = q.get('rows_n', 0) + 1

ans, a = {}, None
for t in L[first_a:]:
    p = plain(t).strip()
    if m := A_RE.match(p):
        a = ans[int(m[1])] = dict(key=m[2], ko='', voc=''); mode = 'ko'
    elif re.match(r'\[어휘\s*[와및]\s*어구\]', p):
        mode = 'voc'
    elif TITLE_RE.search(p):
        continue
    else:
        a[mode] += t if mode == 'ko' else t.replace('\x01', '')

n_src = sum(bool(SRC_RE.match(plain(t).strip())) for t in L)
assert len(qs) == n_src == len(ans), ('문항 수', len(qs), n_src, len(ans))
if only := os.environ.get('ONLY'):   # 합본에서 원래 문항 번호(29,30 등)만 뽑고 1번부터 다시 매긴다
    qs = [q for q in qs if q['src'][4] in only.split(',')]
    ans = {i: ans[q['n']] for i, q in enumerate(qs, 1)}
    for i, q in enumerate(qs, 1):
        q['n'] = i
for q in qs:
    q['given'] = q['given'].replace('\x01', '')   # 주어진 글은 한 문단
    # 양쪽 정렬이 아닌 지문은 줄마다 짧게 끝나므로 문단 표시를 믿지 않는다
    if q.get('rows_n', 0) >= 8 and q['body'].count('\x01') > q['rows_n'] * .4:
        print('줄 끝 무시:', q['n'], q['body'].count('\x01'), q['rows_n'], file=sys.stderr)
        q['body'] = q['body'].replace('\x01', '')
    everything = plain(q['given'] + q['body'] + q['sum'] + ''.join(q['ch']) + ans.get(q.get('n'), {}).get('ko', ''))
    assert not re.search(r'20\d\d년 고\d.*모음집|유형별 모음집', everything), ('정답지 제목이 섞임', q)
    t_ = q.get('type')
    assert q.get('ask') and q['body'] and q['n'] in ans, q
    assert len(q['ch']) == (0 if t_ in ('none', 'given') else 5), ('선지 수', q)
    if t_ in ('sum', 'given', 'order'):
        assert q['boxes'] == 2 and (q['sum'] if t_ == 'sum' else q['given']), ('상자 구분', q)
    if t_ == 'order':
        assert q['body'].count('\x04') == 3, ('(A)(B)(C) 구분', q)
    if t_ == 'sum' or q['cols']:
        q['rows'] = [[squeeze(x) for x in re.split(r'\x02|\s{2,}|…+|\.{3,}', c.replace('\x01', '')) if squeeze(x)] for c in q['ch']]
        assert q['cols'] and all(len(r) == len(q['cols']) for r in q['rows']), ('표 칸 나눔', q['cols'], q['ch'])
kind = re.sub(r'^.*모음집 \d[_ ]*', '', os.path.splitext(os.path.basename(SRC))[0]).strip(' ,')
kind = {'의미추론': '의미 추론', '빈칸': '빈칸 추론'}.get(kind, kind)
kind = os.environ.get('KIND') or kind
year, grade = qs[0]['src'][0], qs[0]['src'][2]

CSS = '''
@font-face{font-family:NK;font-weight:400;src:url(A/fonts/NotoSansKR-400.ttf)}
@font-face{font-family:NK;font-weight:500;src:url(A/fonts/NotoSansKR-500.ttf)}
@font-face{font-family:NK;font-weight:700;src:url(A/fonts/NotoSansKR-700.ttf)}
@font-face{font-family:NK;font-weight:900;src:url(A/fonts/NotoSansKR-900.ttf)}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#17202b;--acc:#1f4fa3;--soft:#edf2fa;--line:#b9c3d1;--sub:#5a6675}
body{font-family:NK,sans-serif;color:var(--ink);font-size:9pt;-webkit-print-color-adjust:exact;word-break:keep-all}
.pg{width:210mm;height:297mm;padding:11mm 13mm 9mm;display:flex;flex-direction:column;break-after:page;overflow:hidden}
.pg:last-child{break-after:auto}
header{display:flex;align-items:flex-end;gap:5mm;padding-bottom:3.5mm;border-bottom:.7mm solid var(--ink)}
header img{height:17mm}
h1{font-size:23pt;font-weight:900;line-height:1.1;letter-spacing:-.02em}
h1 small{display:block;font-size:9pt;font-weight:500;color:var(--sub);letter-spacing:0;margin-bottom:1.2mm}
.me{margin-left:auto;display:grid;grid-template-columns:36mm 36mm;gap:2.5mm 4mm;font-size:8.5pt;font-weight:500}
.me div{border-bottom:.25mm solid var(--ink);height:6.5mm;display:flex;align-items:flex-end;padding-bottom:.8mm}
.me b{margin-left:auto;font-weight:500}
.run{display:flex;justify-content:space-between;font-size:8.5pt;font-weight:500;color:var(--sub);padding-bottom:2mm;border-bottom:.7mm solid var(--ink)}
.run b{color:var(--ink);font-weight:700}
.q{flex:1;display:grid;grid-template-columns:1fr 47mm;gap:0 6mm;padding-top:5mm;align-content:start}
.q+.q{border-top:.25mm solid var(--line)}
.top{grid-column:1/-1;display:flex;align-items:baseline;gap:3mm;margin-bottom:2.5mm}
.n{font-size:19pt;font-weight:900;color:var(--acc);line-height:1}
.ask{font-size:10pt;font-weight:700}
.src{margin-left:auto;white-space:nowrap;font-size:8pt;color:var(--sub)}
.en{font-family:"Times New Roman",Times,serif;word-break:normal}
.body{font-size:11pt;line-height:1.55;text-align:justify}
u{text-underline-offset:2px}
.tight .body{font-size:10.2pt;line-height:1.42}
.given{border:.3mm solid var(--acc);padding:2mm 3mm;margin-bottom:2.5mm}
.abc{display:grid;grid-template-columns:7mm 1fr;margin-bottom:1.2mm}.abc b{font:700 10pt 'Times New Roman',serif;line-height:1.7}
.arrow{text-align:center;color:var(--acc);font-size:12pt;line-height:1.2;margin:1mm 0}
.ord{display:grid;grid-template-columns:repeat(3,1fr)}
.tb li{display:grid;grid-template-columns:5mm 34mm 34mm;gap:1.8mm}.tb.c3 li{grid-template-columns:5mm 32mm 32mm 32mm}
.tb .th span{color:var(--sub);font-size:9pt}.tight ol{font-size:9.8pt;line-height:1.3}
.note{font-size:8.5pt;color:var(--sub);text-align:right;margin-top:1mm}
ol{list-style:none;margin-top:3mm;font-size:10.5pt;line-height:1.4}
li{display:flex;gap:1.8mm;margin-bottom:.9mm}
li span:first-child{font-family:NK}
.side{background:var(--soft);padding:3.5mm;display:flex;flex-direction:column;align-self:stretch}
.side h3{font-size:8.5pt;font-weight:700;color:var(--acc)}
.box{display:flex;align-items:center;justify-content:space-between;margin-bottom:4mm}
.box i{width:13mm;height:9mm;background:#fff;border:.35mm solid var(--acc)}
.wr{height:7.2mm;border-bottom:.2mm solid var(--line)}
.side h3+.wr{height:6.5mm}
.gap{height:4mm}
footer{margin-top:auto;padding-top:2mm;display:flex;justify-content:space-between;font-size:8pt;color:var(--sub)}
.keys{display:flex;flex-wrap:wrap;gap:2mm 8mm;background:var(--soft);padding:3mm 4mm;margin:4mm 0 5mm;font-size:11pt;font-weight:700}
.keys span b{color:var(--acc);margin-right:2mm;font-weight:900}
.sol{columns:2;column-gap:8mm;column-rule:.2mm solid var(--line);column-fill:balance}
.s{break-inside:avoid;margin-bottom:6mm}
.s h2{font-size:12pt;font-weight:900;margin-bottom:1.5mm}.s h2 b{color:var(--acc);margin-right:2.5mm}
.s h2 small{font-size:8pt;font-weight:400;color:var(--sub);margin-left:2mm}
.s p{font-size:9pt;line-height:1.65}
.v{margin-top:2mm;padding-top:2mm;border-top:.2mm solid var(--line);font-size:8.5pt;line-height:1.6}
.v span{display:inline-block;margin-right:3mm}.v b{font-weight:700}
'''.replace('A/', ASSETS + '/')

title = f'{year}년 {grade} 학력평가'
src = lambda q: f'{q["src"][0]}년 {int(q["src"][1])}월 {q["src"][2]} · {q["src"][3]} {q["src"][4]}번'
wr = '<div class="wr"></div>'


def choices(q):
    if not q['ch']:
        return ''
    if q['cols']:
        cells = lambda r: ''.join(f'<span class="en">{x}</span>' for x in r)
        head = '<li class="th"><span></span>' + cells(q['cols']) + '</li>'
        rows = ''.join(f'<li><span>{CIRC[i]}</span>{cells(r)}</li>' for i, r in enumerate(q['rows']))
        return f'<ol class="tb c{len(q["cols"])}">{head}{rows}</ol>'
    ch = ''.join(f'<li><span>{CIRC[i]}</span><span class="en">{flat(c).replace(chr(2), "")}</span></li>' for i, c in enumerate(q['ch']))
    return f'<ol class="{"ord" if q["type"] == "order" else ""}">{ch}</ol>'


def passage(q):
    note = f'<p class="note">{flat(q["note"])}</p>' if q['note'] else ''
    if q['type'] == 'order':
        parts = [x for x in q['body'].split('\x04') if x.strip()]
        abc = ''.join(f'<div class="abc"><b>{plain(x).strip()[:3]}</b><p class="en body">{para(x).replace(plain(x).strip()[:3], "", 1).strip()}</p></div>' for x in parts)
        return f'<p class="en body given">{para(q["given"])}</p>{abc}{note}'
    if q['type'] == 'given':
        return f'<p class="en body given">{para(q["given"])}</p><p class="en body">{para(q["body"])}</p>{note}'
    if q['type'] == 'sum':
        return f'<p class="en body">{para(q["body"])}</p>{note}<div class="arrow">↓</div><p class="en body given">{para(q["sum"])}</p>'
    return f'<p class="en body">{para(q["body"])}</p>{note}'


def qhtml(q):
    return f'''<section class="q"><div class="top"><span class="n">{q["n"]}</span><span class="ask">{q["ask"]}</span><span class="src">{src(q)}</span></div>
<div>{passage(q)}{choices(q)}</div>
<aside class="side"><div class="box"><h3>내 답</h3><i></i></div><h3>글의 핵심을 우리말로</h3>{wr*3}<div class="gap"></div><h3>몰랐던 단어와 뜻</h3>{wr*5}</aside></section>'''


def voc(v):
    items = [squeeze(x) for x in v.split('•') if x.strip()]
    r = ''
    for x in items:
        m = re.match(r"^([A-Za-z~\-'’ .,()/]+?)\s+([가-힣(~].*)$", x)
        r += f'<span><b>{m[1]}</b> {m[2]}</span>' if m else f'<span>{x}</span>'
    return f'<div class="v">{r}</div>' if r else ''


CSS_B = """
:root{--ink:#111;--acc:#111;--soft:#f3f3f1;--line:#c9c9c4;--sub:#5c5c58;--hi:#ffd62e}
.pg{padding:0 13mm 8mm}
header.b{margin:0 -13mm;padding:7mm 13mm 6mm;background:#111;color:#fff;border:0;align-items:center;gap:6mm}
header.b h1{font-size:30pt;line-height:1}
header.b h1 small{color:var(--hi);font-size:9pt;font-weight:700;margin-bottom:2mm}
header.b img{height:17mm;margin-left:auto}
.info{display:flex;margin:0 -13mm;padding:0 13mm;background:var(--hi);font-size:8.5pt;font-weight:700;height:9mm;align-items:center}
.info span{flex:1}.info span:last-child{flex:none}
.run{margin:0 -13mm;padding:5mm 13mm 3mm;border:0;background:#111;color:#fff}
.run b{color:var(--hi)}
.q{display:block;padding-top:4.5mm}
.q+.q{border-top:.5mm solid var(--ink)}
.top{align-items:center;margin-bottom:2mm}
.n{background:var(--hi);color:var(--ink);font-size:14pt;min-width:9mm;height:9mm;display:grid;place-items:center}
.ask{font-size:10.5pt}
.psg{position:relative;padding-left:8mm}
.psg i.ln{position:absolute;left:0;width:5mm;font:500 7.5pt NK;color:var(--sub);text-align:right}
.en,.body{font-family:NK,sans-serif}
.body{font-size:10.1pt;line-height:6.1mm;text-align:left}
.low{display:grid;grid-template-columns:1fr 62mm;gap:5mm;margin:3mm 0 0 8mm}
ol{margin:0;font-size:9.6pt;line-height:1.5}
.w{border:.35mm solid var(--ink);padding:2.2mm 3mm 3mm}
.w h3{font-size:8pt;font-weight:700;margin-top:1.5mm}
.w .wr{height:6.6mm}
.omr{display:flex;justify-content:space-between;align-items:center;font-size:8pt;font-weight:700}
.omr span{display:flex;gap:1.6mm}
.omr em{font-style:normal;font-weight:500;width:4.6mm;height:6.4mm;border:.25mm solid var(--ink);border-radius:2.3mm;display:grid;place-items:center;font-size:7pt}
.keys{background:var(--hi);margin:5mm 0}
.keys span b,.s h2 b{color:var(--ink)}
.s h2 b{background:var(--hi);padding:0 2mm}
"""
JS_B = """<script>document.fonts.ready.then(()=>document.querySelectorAll('.psg').forEach(d=>{
const p=d.querySelector('.body'),h=parseFloat(getComputedStyle(p).lineHeight),n=Math.round(p.offsetHeight/h);
for(let i=5;i<=n;i+=5){const e=document.createElement('i');e.className='ln';e.textContent=i;e.style.top=(i-1)*h+'px';e.style.lineHeight=h+'px';d.append(e)}}))</script>"""


JS_FIT = """<script>document.fonts.ready.then(()=>{
const over=p=>p.scrollHeight>p.clientHeight+1;
document.querySelectorAll('.pg:not(.solpg)').forEach(p=>{
 const qs=p.querySelectorAll('.q'),f=p.querySelector('footer');
 if(over(p)&&qs.length>1){const n=p.cloneNode(false),r=document.querySelector('.run');
  const h=document.querySelector('.solpg .run').cloneNode(true);
  h.querySelector('b').textContent=h.querySelector('b').textContent.replace(' 정답과 해석','');
  n.append(h,qs[1],f.cloneNode(true));p.after(n);if(over(n))n.classList.add('tight');}
 if(over(p))p.classList.add('tight');});
let p=document.querySelector('.solpg'),sol=p.querySelector('.sol');
const items=[...sol.children];sol.replaceChildren();
for(const s of items){sol.append(s);if(over(p)&&sol.children.length>1){
 const n=p.cloneNode(true);n.querySelector('.keys')?.remove();n.querySelector('.sol').replaceChildren(s);
 n.querySelector('.sol').style.marginTop='5mm';p.after(n);p=n;sol=n.querySelector('.sol');}}
const all=document.querySelectorAll('.pg');
all.forEach((p,i)=>p.querySelector('footer span:last-child').textContent=(i+1)+' / '+all.length);
})</script>"""


def qhtml_b(q):
    ch = ''.join(f'<li><span>{CIRC[i]}</span><span class="en">{flat(c)}</span></li>' for i, c in enumerate(q['ch']))
    note = f'<p class="note">{flat(q["note"])}</p>' if q['note'] else ''
    omr = ''.join(f'<em>{i}</em>' for i in range(1, 6))
    return f'''<section class="q"><div class="top"><span class="n">{q["n"]}</span><span class="ask">{q["ask"]}</span><span class="src">{src(q)}</span></div>
<div class="psg"><p class="en body">{para(q["body"])}</p>{note}</div>
<div class="low"><ol>{ch}</ol><div class="w"><div class="omr">내 답<span>{omr}</span></div><h3>근거가 된 줄과 이유</h3>{wr*3}</div></div></section>'''


pages = [qs[i:i + 2] for i in range(0, len(qs), 2)]
foot = lambda i: f'<footer><span>이재, 영어</span><span>{i} / {len(pages) + 1}</span></footer>'
H = ''
if STYLE == 'b':
    CSS, qhtml = CSS + CSS_B, qhtml_b
for i, g in enumerate(pages, 1):
    head = f'''<header><img src="{ASSETS}/leejae-logo-bubble-black.png"><h1><small>{title} 유형별 과제</small>{kind}</h1>
<div class="me"><div>이름</div><div>반</div><div>제출일</div><div>맞은 개수<b>/ {len(qs)}</b></div></div></header>''' if i == 1 else f'<div class="run"><b>{kind}</b><span>{title} 유형별 과제</span></div>'
    if STYLE == 'b' and i == 1:
        head = f'''<header class="b"><h1><small>{title} 유형별 과제</small>{kind}</h1><img src="{ASSETS}/leejae-logo-bubble-white.png"></header>
<div class="info"><span>이름</span><span>반</span><span>제출일</span><span>맞은 개수 &emsp;&emsp;/ {len(qs)}</span></div>'''
    H += f'<div class="pg">{head}{"".join(map(qhtml, g))}{foot(i)}</div>'
keys = ''.join(f'<span><b>{q["n"]}</b>{ans[q["n"]]["key"]}</span>' for q in qs)
sol = ''.join(f'<div class="s"><h2><b>{q["n"]}</b>{ans[q["n"]]["key"]}<small>{src(q)}</small></h2><p>{para(ans[q["n"]]["ko"]).replace("[해석]", "", 1).replace("<br>[해설]", "[해설]").replace("[해설]", "<br><b>[해설]</b> ").strip()}</p>{voc(ans[q["n"]]["voc"])}</div>' for q in qs)
H += f'<div class="pg solpg"><div class="run"><b>{kind} 정답과 해석</b><span>{title} 유형별 과제</span></div><div class="keys">{keys}</div><div class="sol">{sol}</div>{foot(len(pages) + 1)}</div>'
open(OUT, 'w', encoding='utf-8').write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{title} {kind} 과제</title><style>{CSS}</style><body>{polish(H)}{JS_B if STYLE == "b" else ""}{JS_FIT}</body></html>')
print(len(qs), '문항', kind)
