"""유형별 과제 A안 3차(도표·실용문·장문독해): 생성 -> PDF -> 원본 조각 옮기기 -> 대조 -> 저장. 윈도우 전용.
사용법: python build3.py <원본폴더> [도표 실용문 장문독해]
- 도표 그림과 실용문 안내문은 원본 PDF 의 해당 영역을 벡터 그대로 옮긴다(목록·표·QR 모양 유지).
- 도표 지문·장문 지문·선지·해석은 다시 조판한다.
1·2차 결과가 바뀌지 않도록 build.py·batch.py 는 고치지 않고 그 안의 함수·스타일만 빌려 쓴다."""
import collections, glob, html, os, re, shutil, subprocess, sys, tempfile
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
B = read('build.py')
core = {'__file__': os.path.join(HERE, 'build.py'), 're': re, 'html': html, 'os': os, 'sys': sys, 'pymupdf': pymupdf, 'CIRC': '①②③④⑤'}
exec(B[B.index('def lines(doc):'):B.index('L = lines(')], core)
lines, plain, squeeze, para, flat, polish = (core[k] for k in ('lines', 'plain', 'squeeze', 'para', 'flat', 'polish'))
BASE_CSS = B[B.index("CSS = '''") + 9:B.index("'''.replace('A/'")]
exec(B[B.index('def voc(v):'):B.index('CSS_B = """')], core)
voc = core['voc']
declutter = core['declutter']
chk = {'pymupdf': pymupdf, 'collections': collections, 're': re}
BT = read('batch.py')
exec(BT[BT.index('def check('):BT.index('files = [f for f')], chk)
check = chk['check']

CIRC = '①②③④⑤'
SRC_RE = re.compile(r'^(20\d\d)_(\d+)월_(고\d)_(.+)_(\d+(?:[-~]\d+)?)$')
Q_RE = re.compile(r'^\s*(\d+)\.\s*(.+?)\s*\d+\)\s*(\[\d\s*점\])?$')
TITLE_RE = re.compile(r'^20\d\d년 고\d|유형별 모음집|^정답$')
A_RE = re.compile(r'^\s*(\d+)\)\s*([①-⑤])\s*$')
LEAD_RE = re.compile(r'다음 글을 읽고')
BULLET = re.compile(r'^\s*[•·◾◈◆※□■▪○◦●\-▶★☆✓]')


ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]   # 합본에서 뽑을 원래 문항 번호(25 또는 27,28)


def pick(L):
    """합본에서 ONLY 문항의 문제와 해설 줄만 남기고 1번부터 다시 매긴다."""
    first_a = next(i for i, t in enumerate(L) if A_RE.match(plain(t)))
    out, new, keep = [], {}, False
    for t in L[:first_a]:
        p = plain(t).strip()
        if TITLE_RE.search(p):
            continue
        if m := SRC_RE.match(p):
            keep = m[5] in ONLY
            fresh = keep
        elif keep and fresh and (m := re.match(r'^\s*(\d+)\.', p)):
            new[m[1]] = str(len(new) + 1)
            t, fresh = re.sub(r'^((?:<[^>]+>|[\x01-\x04\s])*)(?:<i>)?\d+(?:</i>)?\.?(?:</i>)?\.?', rf'\g<1>{new[m[1]]}.', t, count=1), False
        if keep:
            out.append(t)
    keep = False
    for t in L[first_a:]:
        if m := A_RE.match(plain(t)):
            if keep := m[1] in new:
                out.append(f'{new[m[1]]}) {m[2]}')
        elif keep:
            out.append(t)
    return out


def parse(path, kind):
    L = lines(pymupdf.open(path))
    if any('본 자료는' in t for t in L) or ONLY:
        L = declutter(L, path)
    if ONLY:
        L = pick(L)
    first_a = next(i for i, t in enumerate(L) if A_RE.match(plain(t)))
    last_q = next((i for i, t in enumerate(L[:first_a]) if re.match(r'^20\d\d년 고\d', plain(t).strip())), first_a)
    qs, groups, q, mode, g = [], [], None, None, None
    for t in L[:last_q]:
        p = plain(t).strip()
        if kind == '장문독해' and LEAD_RE.search(p):
            g = dict(lead=squeeze(p[p.index('다음'):]), body='', qs=[]); groups.append(g); q, mode = None, 'passage'
            continue
        if m := SRC_RE.match(p):
            q = dict(src=m.groups(), head='', ch=[], body='', note=''); qs.append(q); mode = 'ask'
            if kind == '장문독해':
                g['qs'].append(q)
        elif mode == 'passage':
            t = t.replace('\x03', '')
            if re.match(r'^\*+\s*[A-Za-z]', p):
                g['body'] += '\x04*' + t.replace('\x01', '') + '\x04'
            elif re.fullmatch(r'\([A-E]\)', p):
                g['body'] += '\x04' + p + '\x04'
            elif m := re.match(r'^(.*[.”’])\s+(\*+\s*[A-Za-z]+:\s*[가-힣].*)$', t, re.S):   # 지문 끝줄에 붙은 각주
                g['body'] += m[1] + '\x04*' + m[2].replace('\x01', '') + '\x04'
            elif p:
                g['body'] += t
        elif q is None:
            continue
        elif mode == 'ask':
            q['head'] += plain(t)
            if m := Q_RE.match(q['head'].strip()):
                q['n'], q['ask'] = int(m[1]), squeeze(m[2] + (' ' + m[3] if m[3] else '')); mode = 'body'
        elif kind == '도표':
            if '\x03' in t and mode == 'body':
                mode = 'text'
            t = t.replace('\x03', '')
            if mode == 'text' and p:
                if re.match(r'^\*+\s*[A-Za-z]', p) or q['note']:
                    q['note'] += t.replace('\x01', '')
                else:
                    q['body'] += t
        else:
            t = t.replace('\x03', '').replace('\x01', '')
            if p[:1] and p[0] in CIRC:
                mode = 'ch'
            if mode == 'ch' and p:
                for part in re.split(f'(?=[{CIRC}])', t):
                    x = plain(part).strip()
                    if x[:1] and x[0] in CIRC:
                        q['ch'].append(part.replace(x[0], '', 1))
                    elif x:
                        q['ch'][-1] += part

    ans, a, waiting = {}, None, []
    for t in L[first_a:]:
        p = plain(t).strip()
        t = t.replace('\x03', '')
        if m := A_RE.match(p):
            a = ans[int(m[1])] = dict(key=m[2], ko='', voc=''); mode = 'ko'
        elif re.match(r'\[어휘\s*[와및]\s*어구\]', p):
            mode = 'voc'
        elif TITLE_RE.search(p):
            continue
        else:
            # 목록 항목은 앞 줄이 꽉 차 있어도 줄을 바꾼다
            if kind == '실용문' and mode == 'ko' and BULLET.match(p) and not a['ko'].endswith('\x01'):
                a['ko'] += '\x05'
            a[mode] += t if mode == 'ko' else t.replace('\x01', '')

    if kind == '도표':   # 지시문이 지문 상자보다 넓어 줄 끝 표시를 믿을 수 없고, 지문은 원래 한 문단
        for q in qs:
            q['body'] = q['body'].replace('\x01', '')
    n_src = sum(bool(SRC_RE.match(plain(t).strip())) for t in L)
    assert len(qs) == n_src == len(ans), ('문항 수', len(qs), n_src, len(ans))
    for q in qs:
        assert q.get('ask') and q['n'] in ans, q
        assert len(q['ch']) == (0 if kind == '도표' else 5), ('선지 수', q['n'], q['ch'])
        assert kind != '도표' or q['body'], ('지문 없음', q['n'])
    if kind == '장문독해':
        assert sum(len(g['qs']) for g in groups) == len(qs) and all(len(g['qs']) in (2, 3) and g['body'] for g in groups), ('지문 묶음', [len(g['qs']) for g in groups])
    return qs, groups, ans


def regions(path, kind):
    """문항 순서대로 원본에서 옮길 영역 (쪽, Rect)."""
    doc, out = pymupdf.open(path), []
    for pno, page in enumerate(doc):
        if '정답 및 해설' in page.get_text():
            break
        mid = page.rect.width / 2
        rows = [(pymupdf.Rect(l['bbox']), ''.join(s['text'] for s in l['spans']).strip())
                for b in page.get_text('dict')['blocks'] for l in b.get('lines', [])]
        rows = [(r, t) for r, t in rows if t and 80 < r.y0 < 780]
        draws = [d['rect'] for d in page.get_drawings()]
        imgs = [r for r in (pymupdf.Rect(i['bbox']) for i in page.get_image_info()) if r.y0 < 770]   # 꼬리말 로고 제외
        for right in (False, True):
            col = sorted(((r, t) for r, t in rows if (r.x0 > mid) == right), key=lambda x: x[0].y0)
            tags = [r for r, t in col if SRC_RE.match(t)]
            for i, tag in enumerate(tags):
                if ONLY and next(SRC_RE.match(t)[5] for q, t in col if q == tag) not in ONLY:
                    continue
                end = tags[i + 1].y0 - 2 if i + 1 < len(tags) else 782
                inside = [(r, t) for r, t in col if tag.y1 - 1 < r.y0 < end]
                top = next(r.y1 for r, t in inside if '것은' in t) + 1
                if kind == '실용문':
                    bottom = next(r.y0 for r, t in inside if t[0] == '①' and r.y0 > top) - 1.5
                else:
                    pics = [r for r in imgs if (r.x0 > mid) == right and top - 8 < r.y0 < end]
                    low = max(r.y1 for r in pics)
                    bottom = min(r.y0 for r in draws if r.height < 2 and r.width > 180 and r.y0 > low - 8 and (r.x0 > mid) == right) - 1.5
                things = [r for r, t in inside] + draws + imgs
                things = [r for r in things if (r.x0 > mid) == right and r.y0 >= top - 3 and r.y1 <= bottom + 1.5]
                assert things, ('옮길 영역 없음', pno, tag)
                clip = pymupdf.Rect(min(r.x0 for r in things) - 1, min(r.y0 for r in things) - 1,
                                    max(r.x1 for r in things) + 1, max(r.y1 for r in things) + 1)
                if kind == '도표':   # 지문 상자의 윗변이 그림 아래에 남지 않게
                    clip.y1 = min(clip.y1, bottom)
                assert clip.height > 60 and clip.width > 150, ('영역이 너무 작음', pno, clip)
                out.append((pno, clip))
    return out


def transplant(src, pdf, regs):
    out, done = pymupdf.open(pdf), set()
    source = pymupdf.open(src)
    for page in out:
        for d in page.get_drawings():
            f = d.get('fill')
            if not f:
                continue
            rgb = [round(v * 255) for v in f]
            i = 250 - rgb[2]
            if rgb[:2] != [254, 254] or not 0 <= i < len(regs) or i in done:
                continue
            pno, clip = regs[i]
            tmp = pymupdf.open()
            tmp.insert_pdf(source, from_page=pno, to_page=pno)
            p = tmp[0]
            R = p.rect
            # 영역 밖 글자를 지워야 결과 PDF 에 다른 문항 글자가 남지 않는다
            for r in ((0, 0, R.width, clip.y0), (0, clip.y1, R.width, R.height), (0, clip.y0, clip.x0, clip.y1), (clip.x1, clip.y0, R.width, clip.y1)):
                p.add_redact_annot(pymupdf.Rect(r))
            p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
            page.show_pdf_page(d['rect'], tmp, 0, clip=clip)
            done.add(i)
    assert len(done) == len(regs), ('옮기지 못한 영역', sorted(set(range(len(regs))) - done))
    out.subset_fonts()
    out.save(pdf + '.t', garbage=4, deflate=True)
    out.close()
    os.replace(pdf + '.t', pdf)


# 해석 안의 표처럼 글자 순서가 섞여 뽑힌 곳: (뽑힌 글, 바로잡은 글)
FIX = {
    ('2026', '고1', '실용문'): [
        ('주차 공간구매 세부', '주차 공간<br>구매 세부'),
        ('<u>시간활동</u><br><u>오전 9시 - 오후 12시코딩 기초</u><br><u>오후 1시 - 오후 4시게임 디자인</u>', '(시간 / 활동)<br>• 오전 9시 - 오후 12시: 코딩 기초<br>• 오후 1시 - 오후 4시: 게임 디자인'),
    ],
    ('2026', '고3', '실용문'): [
        ('<u>연령종이 크기그림 재료</u><br>6~9세A3크레용<br>10~13세A2색연필<br>14~17세A2컬러 마커', '(연령 / 종이 크기 / 그림 재료)<br>• 6~9세 / A3 / 크레용<br>• 10~13세 / A2 / 색연필<br>• 14~17세 / A2 / 컬러 마커'),
        ('활동레이저 태그', '• 활동: 레이저 태그'),
        ('영화오후 7시', '• 영화: 오후 7시'),
        ('드론 쇼오후 9시', '• 드론 쇼: 오후 9시'),
        ('<u>수상 학급 수부상(학급 당)</u><br>1등상1개 학급200달러어치의 간식<br>2등상1개 학급150달러어치의 간식<br>3등상2개 학급100달러어치의 간식', '(수상 학급 수 / 부상(학급 당))<br>• 1등상: 1개 학급 / 200달러어치의 간식<br>• 2등상: 1개 학급 / 150달러어치의 간식<br>• 3등상: 2개 학급 / 100달러어치의 간식'),
        ('수업 시간표내용<br><u>1주 차호흡하고 발성하는 방법</u><br><u>2주 차대본 분석</u><br>3주 차애니메이션 더빙<br>4주 차영화 더빙', '(수업 시간표 / 내용)<br>• 1주 차: 호흡하고 발성하는 방법<br>• 2주 차: 대본 분석<br>• 3주 차: 애니메이션 더빙<br>• 4주 차: 영화 더빙'),
        ('집합 장소- 일정:', '집합 장소<br>- 일정:'),
        ('오전 10시- 집합', '오전 10시<br>- 집합'),
        ('북쪽 입구■ 프로그램 세부 내용- 제동', '북쪽 입구<br>■ 프로그램 세부 내용<br>- 제동'),
        ('<u>세부 사항</u><br><u>숫자 암기하기무작위 숫자들을 정확한 순서로</u><br>단어 암기하기무작위 단어들을 정확한 순서로<br>이름 암기하기얼굴 이미지와', '(세부 사항)<br>• 숫자 암기하기: 무작위 숫자들을 정확한 순서로<br>• 단어 암기하기: 무작위 단어들을 정확한 순서로<br>• 이름 암기하기: 얼굴 이미지와'),
    ],
    ('2022', '고3', '실용문'): [
        ('특별 공연티켓', '특별 공연<br>티켓'),
        ('구입 가능다른 관심', '구입 가능<br>다른 관심'),
        ('무료 얼굴 페인팅음악회에', '무료 얼굴 페인팅<br>음악회에'),
        ('8월 12일,8월 13일,8월 14일,금요일토요일일요일<br><i>The</i> <i>Midnight</i><br>오후 8시오후 2시<br><u><i>Salesmen</i></u><br><i>Shrink</i> <i>to</i> <i>Fit</i>오후 8시오후 2시<i>Casting</i> <i>the</i><br>오후 2시오후 8시<u><i>Villain</i> <i>Aside</i></u><br>', '• <i>The Midnight Salesmen</i>: 8월 12일(금요일) 오후 8시, 8월 13일(토요일) 오후 2시<br>• <i>Shrink to Fit</i>: 8월 13일(토요일) 오후 8시, 8월 14일(일요일) 오후 2시<br>• <i>Casting the Villain Aside</i>: 8월 12일(금요일) 오후 2시, 8월 14일(일요일) 오후 8시<br>'),
        ('학생 센터참가 방법', '학생 센터<br>참가 방법'),
        ('10:30여러분의', '10:30<br>여러분의'),
        ('실내 수영장추가정보', '실내 수영장<br>추가정보'),
    ],
    ('2025', '고1', '실용문'): [
        ('일러스트레이션상품1등상 수상자 수: 1상품 (수상자당): 50달러 기프트 카드2등상 수상자 수: 2상품 (수상자당): 30달러 기프트 카드3등상 수상자 수: 3상품 (수상자당): 10달러 기프트 카드', '일러스트레이션<br>상품<br>1등상 수상자 수: 1<br>상품 (수상자당): 50달러 기프트 카드<br>2등상 수상자 수: 2<br>상품 (수상자당): 30달러 기프트 카드<br>3등상 수상자 수: 3<br>상품 (수상자당): 10달러 기프트 카드'),
    ],
    ('2025', '고2', '실용문'): [
        ('오후 4시장소:', '오후 4시<br>장소:'),
        ('제작 스튜디오장면', '제작 스튜디오<br>장면'),
        ('식사하기보수:', '식사하기<br>보수:'),
        ('Forest에서등록:', 'Forest에서<br>등록:'),
        ('<u>부문상금</u><br><u>도시의 경관800달러</u><br><u>Manuha의 자연700달러</u><br><u>Manuha에서의 생활과 사람들700달러</u>', '• 도시의 경관: 800달러<br>• Manuha의 자연: 700달러<br>• Manuha에서의 생활과 사람들: 700달러'),
        ('2학년까지만언제:', '2학년까지만<br>언제:'),
        ('11월 8일일정', '11월 8일<br>일정'),
        ('주행 연습강사:', '주행 연습<br>강사:'),
        ('교사들등록', '교사들<br>등록'),
    ],
    ('2026', '고2', '실용문'): [
        ('3D 프린팅 소프트웨어 사용 오전 9시 – 오전 10시<br><u>방법 배우기</u><br>오전 10시 – 오전 11시자신만의 3D 작품 설계하기<br>자신이 디자인한 3D 작품 출오전 11시 – 오후 12시<br><u>력하기</u>',
         '• 오전 9시 – 오전 10시: 3D 프린팅 소프트웨어 사용 방법 배우기<br>• 오전 10시 – 오전 11시: 자신만의 3D 작품 설계하기<br>• 오전 11시 – 오후 12시: 자신이 디자인한 3D 작품 출력하기'),
        ('120달러워크숍', '120달러<br>워크숍'),
    ],
}

CSS3 = '''
.one{flex:1}
.ph{margin:0 auto 3mm}
.pr{display:grid;grid-template-columns:auto 1fr;gap:0 5mm}
.pr .ph{margin:0}
.pr .rt{display:flex;flex-direction:column;min-width:0}
.pr ol{margin-top:0;font-size:9.6pt}
.pr .box{justify-content:flex-start;gap:3mm;margin:3mm 0 1mm}
.pr .box h3,.pr h3{font-size:8.5pt;font-weight:700;color:var(--acc)}
.pr .box i{width:13mm;height:9mm;border:.35mm solid var(--acc)}
.lead{font-size:10pt;font-weight:700;padding:4mm 0 2.5mm;display:flex;gap:3mm}
.lead b{color:var(--acc);font-size:13pt;font-weight:900}
.passage{border-top:.35mm solid var(--acc);border-bottom:.35mm solid var(--acc);padding:3mm 0}
.passage p{font-size:11pt;line-height:1.5;text-align:justify;text-indent:1.2em}
.passage h4{font:700 11pt 'Times New Roman',serif;color:var(--acc);margin-top:1mm}
.tight .passage p{font-size:10.2pt;line-height:1.38}
.qs{display:grid;grid-template-columns:repeat(2,1fr);gap:0 6mm;padding-top:4mm}
.qs.c3{grid-template-columns:repeat(3,1fr);gap:0 5mm}
.qs .top{flex-wrap:wrap;gap:1mm 2mm;margin-bottom:0}
.qs .n{font-size:16pt}
.qs .ask{width:100%;font-size:9.5pt;order:3}
.qs .src{font-size:7.5pt}
.qs .ans{order:2;width:11mm;height:7mm;border:.35mm solid var(--acc);margin-left:auto;align-self:center}
.qs ol{margin-top:2mm;font-size:10pt}
.qs ol.row{display:flex;flex-wrap:wrap;gap:1mm 3.5mm}
.tight .qs ol{font-size:9.4pt}
.memo{flex:1;min-height:0;margin:4mm 0 1mm;overflow:hidden}
.memo h3{font-size:8.5pt;font-weight:700;color:var(--acc);line-height:7mm}
.long .s{break-inside:auto}
.long .s h2{break-after:avoid;margin-bottom:.5mm}
'''

JS = """<script>document.fonts.ready.then(()=>{
const over=p=>p.scrollHeight>p.clientHeight+1;
document.querySelectorAll('.pg.grp').forEach(p=>{
 if(!over(p))return;p.classList.add('tight');if(!over(p))return;p.classList.remove('tight');
 const n=p.cloneNode(false),run=p.querySelector('.run')||document.querySelector('.solpg .run').cloneNode(true);
 const h=run.cloneNode(true);h.querySelector('b').textContent=h.querySelector('b').textContent.replace(' 정답과 해석','');
 const m=p.querySelector('.memo'),f=p.querySelector('footer');
 n.append(h,p.querySelector('.qs'),m,f.cloneNode(true));p.after(n);
 p.insertBefore(m.cloneNode(true),f);if(over(p)){p.querySelector('.memo').remove();p.classList.add('tight');}});
document.querySelectorAll('.pg.one').forEach(p=>{if(over(p))p.classList.add('tight');
 for(let i=0;i<20&&over(p);i++)p.querySelectorAll('.ph').forEach(h=>{h.style.width=parseFloat(h.style.width)*.97+'pt';h.style.height=parseFloat(h.style.height)*.97+'pt'})});
let p=document.querySelector('.solpg'),sol=p.querySelector('.sol');
const items=[...sol.children];sol.replaceChildren();
for(const s of items){sol.append(s);if(over(p)&&sol.children.length>1){
 const n=p.cloneNode(true);n.querySelector('.keys')?.remove();n.querySelector('.sol').replaceChildren(s);
 n.querySelector('.sol').style.marginTop='5mm';p.after(n);p=n;sol=n.querySelector('.sol');}}
const all=document.querySelectorAll('.pg');
all.forEach((p,i)=>p.querySelector('footer span:last-child').textContent=(i+1)+' / '+all.length);
})</script>"""


def page_html(path, kind, out):
    qs, groups, ans = parse(path, kind)
    regs = [] if kind == '장문독해' else regions(path, kind)
    assert not regs or len(regs) == len(qs), ('영역 수', len(regs), len(qs))
    assets = os.path.relpath(os.path.join(HERE, '../../promo/assets'), os.path.dirname(out)).replace('\\', '/')
    year, grade = qs[0]['src'][0], qs[0]['src'][2]
    title = f'{year}년 {grade} 학력평가'
    src = lambda q: f'{q["src"][0]}년 {int(q["src"][1])}월 {q["src"][2]} · {q["src"][3]} {q["src"][4]}번'
    wr = '<div class="wr"></div>'
    head = f'''<header><img src="{assets}/leejae-logo-bubble-black.png"><h1><small>{title} 유형별 과제</small>{kind}</h1>
<div class="me"><div>이름</div><div>반</div><div>제출일</div><div>맞은 개수<b>/ {len(qs)}</b></div></div></header>'''
    run = f'<div class="run"><b>{kind}</b><span>{title} 유형별 과제</span></div>'
    foot = '<footer><span>이재, 영어</span><span></span></footer>'
    top = lambda q: f'<div class="top"><span class="n">{q["n"]}</span><span class="ask">{q["ask"]}</span><span class="src">{src(q)}</span></div>'

    def holder(i, maxw, maxh, maxk):
        c = regs[i][1]
        k = min(maxw / c.width, maxh / c.height, maxk)
        return f'<div class="ph" style="width:{c.width * k:.2f}pt;height:{c.height * k:.2f}pt;background:rgb(254,254,{250 - i})"></div>'

    ol = lambda q, cls='': f'<ol class="{cls}">' + ''.join(f'<li><span>{CIRC[i]}</span><span class="en">{flat(c)}</span></li>' for i, c in enumerate(q['ch'])) + '</ol>'
    H = ''
    if kind == '도표':
        for i, q in enumerate(qs):
            note = f'<p class="note">{flat(q["note"])}</p>' if q['note'] else ''
            H += f'''<div class="pg one">{head if not i else run}<section class="q">{top(q)}<div>{holder(i, 370, 310, 1.55)}<p class="en body">{para(q["body"])}</p>{note}</div>
<aside class="side"><div class="box"><h3>내 답</h3><i></i></div><h3>도표에서 확인한 근거</h3>{wr * 6}<div class="gap"></div><h3>몰랐던 단어와 뜻</h3>{wr * 9}</aside></section>{foot}</div>'''
    elif kind == '실용문':
        def item(i):
            q = qs[i]
            return f'''<section class="q">{top(q)}<div class="pr" style="grid-column:1/-1">{holder(i, 310, 318 * share(i), 1.4)}<div class="rt">{ol(q)}<div class="box"><h3>내 답</h3><i></i></div><h3>몰랐던 단어와 뜻</h3>{wr * 5}</div></div></section>'''
        def natural(i):
            c = regs[i][1]
            return c.height * min(310 / c.width, 1.25)

        def share(i):
            pair = [natural(j) for j in (i - i % 2, i - i % 2 + 1) if j < len(qs)]
            return max(1, min(1.3, 2 * natural(i) / sum(pair))) if len(pair) == 2 else 1.2
        for i in range(0, len(qs), 2):
            H += f'<div class="pg one">{head if not i else run}{"".join(item(j) for j in range(i, min(i + 2, len(qs))))}{foot}</div>'
    else:
        for k, g in enumerate(groups):
            body = ''
            for part in re.split('(\x04[^\x04]*\x04)', g['body']):
                if part.startswith('\x04*'):
                    body += f'<div class="note">{squeeze(part[2:-1].replace(chr(1), ""))}</div>'
                elif part.startswith('\x04'):
                    body += f'<h4>{part.strip(chr(4))}</h4>'
                elif part.strip('\x01 '):
                    body += ''.join(f'<p class="en">{x}</p>' for x in para(part).split('<br>'))
            cards = ''
            for q in g['qs']:
                short = all(len(plain(c).strip()) <= 14 for c in q['ch'])
                cards += f'<div><div class="top"><span class="n">{q["n"]}</span><span class="ask">{q["ask"]}</span><span class="src">{src(q)}</span><i class="ans"></i></div>{ol(q, "row" if short else "")}</div>'
            ns = f'{g["qs"][0]["n"]}~{g["qs"][-1]["n"]}'
            H += f'''<div class="pg grp">{head if not k else run}<div class="lead"><b>{ns}</b>{g["lead"]}</div><div class="passage">{body}</div>
<div class="qs c{len(g["qs"])}">{cards}</div><div class="memo"><h3>몰랐던 단어와 뜻</h3>{wr * 30}</div>{foot}</div>'''

    def ko(q):
        t = para(ans[q['n']]['ko']).replace('\x05', '<br>')
        return t.replace('[해석]', '', 1).replace('<br>[해설]', '[해설]').replace('[해설]', '<br><b>[해설]</b> ').strip()

    def entry(q):
        a = ans[q['n']]
        text = ko(q)
        text = re.sub(r'^(<br>)+', '', re.sub(r'(<br>\s*){2,}', '<br>', text))
        return f'<div class="s"><h2><b>{q["n"]}</b>{a["key"]}<small>{src(q)}</small></h2>{f"<p>{text}</p>" if text else ""}{voc(a["voc"])}</div>'

    keys = ''.join(f'<span><b>{q["n"]}</b>{ans[q["n"]]["key"]}</span>' for q in qs)
    H += f'<div class="pg solpg{" long" if groups else ""}"><div class="run"><b>{kind} 정답과 해석</b><span>{title} 유형별 과제</span></div><div class="keys">{keys}</div><div class="sol">{"".join(map(entry, qs))}</div>{foot}</div>'
    css = (BASE_CSS + CSS3).replace('A/', assets + '/')
    H = polish(H)
    if kind == '장문독해':   # 해설의 41. 42. 번호는 새 줄에서
        H = re.sub(r'(?<=[가-힣.])(?=4[1-5]\. )', '<br>', H)
    if kind == '실용문':   # 해석에서 줄 끝이 사라져 붙은 목록과 문장
        H = re.sub(r'(?<=[^\s>])([•·※]) ', r'<br>\1 ', H)
        H = re.sub(r'(?<=[다요]\.)(?=[가-힣])', '<br>', H)
    for old, new in FIX.get((year, grade, kind), []):
        assert H.count(old) == 1, ('고칠 글을 찾지 못함', old)
        H = H.replace(old, new)
    open(out, 'w', encoding='utf-8').write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{title} {kind} 과제</title><style>{css}</style><body>{H}{JS}</body></html>')
    return len(qs), regs, year, grade


if __name__ == '__main__':
    SRC = sys.argv[1]
    KINDS = sys.argv[2:] or ['도표', '실용문', '장문독해']
    WORK = os.path.join(tempfile.gettempdir(), 'type-homework')
    os.makedirs(WORK, exist_ok=True)
    count = collections.Counter()
    for f in [SRC] if ONLY else sorted(glob.glob(os.path.join(SRC, '*.pdf'))):   # ONLY 를 주면 합본 파일 하나, 결과는 WORK 에만
        kind = os.environ.get('KIND') or re.sub(r'^.*모음집 \d[_ ]*', '', os.path.splitext(os.path.basename(f))[0]).strip(' ,')
        if kind not in KINDS:
            continue
        b = os.path.basename(f)
        tag = f'{b[:4]}_{re.search(r"고.", b)[0]}_{kind}'
        out = os.path.join(WORK, tag)
        try:
            if os.path.exists(out + '.pdf'):
                os.remove(out + '.pdf')
            n, regs, year, grade = page_html(f, kind, out + '.html')
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(HERE, '../../promo/render.ps1'), out + '.html', 'pdf'], capture_output=True, timeout=300)
            assert os.path.exists(out + '.pdf'), 'PDF 생성 실패'
            if regs:
                transplant(f, out + '.pdf', regs)
        except Exception as e:
            print('실패', tag, repr(e)[:400])
            continue
        if ONLY:
            print(tag, n, '문항')
            continue
        bad = check(f, out + '.pdf', kind)
        print(tag, n, '문항', len(pymupdf.open(out + '.pdf')), '쪽', ('확인 필요 ' + str(bad)) if bad else '')
        dst = os.path.join(SRC, '과제용 A안', kind)
        os.makedirs(dst, exist_ok=True)
        shutil.copyfile(out + '.pdf', os.path.join(dst, f'{year}년 {grade} {kind} 과제.pdf'))
        count[kind] += 1
    print('저장', sum(count.values()), dict(count))
