"""유형별 과제 A안 일괄 제작: 생성 -> PDF -> 대조 -> 저장. 윈도우 전용(render.ps1 사용).
사용법: python batch.py <원본폴더> [유형 ...]     유형을 안 주면 1차분 8개 유형.
2차분: 빈칸추론 빈칸 어법 어휘 무관한문장 순서 삽입문장 요약문
결과: <원본폴더>/과제용 A안/<유형>/<연도>년 <학년> <유형> 과제.pdf (검사에 걸린 파일도 저장하고 목록으로 알린다)
합본(쉼표로 여러 유형)은 파일명이 유형과 맞지 않아 자동으로 빠진다."""
import collections, glob, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
KINDS = [k.replace(' ', '') for k in sys.argv[2:]] or ['주제', '제목', '요지', '주장', '목적', '분위기', '내용일치', '의미추론']
WORK = os.path.join(tempfile.gettempdir(), 'type-homework')
os.makedirs(WORK, exist_ok=True)


def meta(f):
    b = os.path.splitext(os.path.basename(f))[0]
    kind = re.sub(r'^.*모음집 \d[_ ]*', '', b).strip(' ,').replace(' ', '')
    return b[:4], re.search(r'고\d', b)[0], kind


def make(f):
    y, g, k = meta(f)
    out = os.path.join(WORK, f'{y}_{g}_{k}')
    if os.path.exists(out + '.pdf'):
        os.remove(out + '.pdf')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'build.py'), f, out + '.html', 'a'], capture_output=True,
                       text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    if r.returncode:
        return f, None, r.stderr.strip().split('\n')[-1][:200]
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    os.path.join(HERE, '../../promo/render.ps1'), out + '.html', 'pdf'], capture_output=True, timeout=300)
    if not os.path.exists(out + '.pdf'):
        return f, None, 'PDF 생성 실패'
    return f, out + '.pdf', ''


def check(src, out, kind):
    def text(p, top, bottom):
        return ''.join(pg.get_text(clip=pymupdf.Rect(0, top, pg.rect.width, bottom)) for pg in pymupdf.open(p))
    a, b, d, bad = text(src, 80, 770), text(out, 0, 900), pymupdf.open(out), []
    C = collections.Counter
    for name, rx in (('영어', r'[A-Za-z]+'), ('숫자', r'\d+'), ('한글', r'[가-힣]'), ('선지 번호', r'[①-⑤]')):
        ca, cb = C(re.findall(rx, a)), C(re.findall(rx, b))
        miss = ca - cb
        if name == '한글':   # 결과에서 일부러 뺀 제목·머리말
            miss -= C('해석어휘와및어구' * 20) + C(re.findall(rx, kind)) + C('모음집')
        if miss:
            bad.append((name + ' 빠짐', dict(miss)))
        if name == '영어' and cb - ca:
            bad.append(('영어 더해짐', dict(cb - ca)))
    for i, pg in enumerate(d, 1):    # 쪽 번호가 안 보이면 내용이 넘쳐 잘린 것
        if f'{i} / {len(d)}' not in pg.get_text():
            bad.append(('잘림', i))
    key = dict(re.findall(r'(?m)^\s*(\d+)\)\s*([①-⑤])', a))
    got = dict(re.findall(r'(?<!\d)(\d+)\s*([①-⑤])\s*20\d\d년', b))
    if key != got:
        bad.append(('정답 불일치', key, got))
    if not any('NotoSansKR' in f[3] for pg in d for f in pg.get_fonts()) or not any(pg.get_images() for pg in d):
        bad.append('글꼴 또는 로고 없음')
    return bad


files = [f for f in sorted(glob.glob(os.path.join(SRC, '*.pdf'))) if meta(f)[2] in KINDS]
count = collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for f, pdf, err in ex.map(make, files):
        y, g, k = meta(f)
        if not pdf:
            print('실패', y, g, k, err)
            continue
        k = {'의미추론': '의미 추론', '빈칸추론': '빈칸 추론', '빈칸': '빈칸 추론', '무관한문장': '무관한 문장'}.get(k, k)
        if bad := check(f, pdf, k):
            print('확인 필요', y, g, k, bad)
        dst = os.path.join(SRC, '과제용 A안', k)
        os.makedirs(dst, exist_ok=True)
        shutil.copyfile(pdf, os.path.join(dst, f'{y}년 {g} {k} 과제.pdf'))
        count[k] += 1
print(f'대상 {len(files)}개 / 저장 {sum(count.values())}개', dict(count))
