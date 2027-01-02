"""합본(목적·실용문·… 이 한 파일에 든 PDF)에서 유형별 과제를 모두 만든다: 생성 -> PDF -> 대조 -> 저장. 윈도우 전용.
사용법: python merged.py <합본 PDF 폴더> [유형 ...]   결과: <폴더>/과제용 A안/<유형>/<연도>년 <학년> <유형> 과제.pdf
HWP 합본은 먼저 hwp2pdf.ps1 로 바꾼다. 장문독해는 따로 된 파일이라 build3.py 로 만든다."""
import collections, glob, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
E = open(os.path.join(HERE, 'extra.py'), encoding='utf-8').read()
exec(E[E.index('def segments('):E.index('for year, grade, name')])
NUM = {'목적': '18', '분위기': '19', '주장': '20', '의미 추론': '21', '요지': '22', '주제': '23', '제목': '24', '도표': '25', '내용일치': '26',
       '실용문': '27,28', '어법': '29', '어휘': '30', '빈칸 추론': '31,32,33,34', '무관한 문장': '35', '순서': '36,37', '삽입문장': '38,39', '요약문': '40'}
C = collections.Counter


def make(job):
    src, kind = job
    b = os.path.basename(src)
    year, grade = b[:4], re.search(r'고\d', b)[0]
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ONLY': NUM[kind], 'KIND': kind}
    if kind in ('도표', '실용문'):
        out = os.path.join(tempfile.gettempdir(), 'type-homework', f'{year}_{grade}_{kind}')
        cmd = ['build3.py', src]
    else:
        out = os.path.join(tempfile.gettempdir(), 'type-homework', f'{year}_{grade}_{kind.replace(" ", "")}')
        cmd = ['build.py', src, out + '.html', 'a']
    if os.path.exists(out + '.pdf'):
        os.remove(out + '.pdf')
    r = subprocess.run([sys.executable, os.path.join(HERE, cmd[0])] + cmd[1:], capture_output=True, text=True, encoding='utf-8', env=env)
    if cmd[0] == 'build.py' and not r.returncode:
        subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        os.path.join(HERE, '../../promo/render.ps1'), out + '.html', 'pdf'], capture_output=True, timeout=300)
    if not os.path.exists(out + '.pdf'):
        return job, 0, 0, ['실패 ' + (r.stderr or r.stdout).strip()[-400:]]
    a, keys = segments(src, NUM[kind])
    d, bad = pymupdf.open(out + '.pdf'), []
    t = ''.join(p.get_text() for p in d)
    for label, rx in (('영어', r'[A-Za-z]+'), ('한글', r'[가-힣]'), ('숫자', r'\d+'), ('선지 번호', r'[①-⑤]')):
        ca, cb = C(re.findall(rx, a)), C(re.findall(rx, t))
        miss = ca - cb
        if label == '한글':
            miss -= C('해석어휘와및어구' * 30)
        if label == '숫자':   # 1번부터 다시 매긴 문항 번호와 각주 번호
            miss -= C([str(n) for n in re.findall(r'(?m)^\s*(\d+)\.', a) for _ in range(3)] + re.findall(r'(\d+)\)\s*$', a, re.M) * 2)
        if miss:
            bad.append((label + ' 빠짐', dict(miss)))
        if label == '영어' and cb - ca:
            bad.append(('영어 더해짐', dict(cb - ca)))
    got = [k for _, k in sorted((int(n), k) for n, k in re.findall(r'(?<!\d)(\d+)\s*([①-⑤])\s*20\d\d년', t))]
    if got != keys:
        bad.append(('정답 불일치', keys, got))
    bad += [('잘림', i) for i, p in enumerate(d, 1) if f'{i} / {len(d)}' not in p.get_text()]
    dst = os.path.join(os.path.dirname(src), '과제용 A안', kind)
    os.makedirs(dst, exist_ok=True)
    shutil.copyfile(out + '.pdf', os.path.join(dst, f'{year}년 {grade} {kind} 과제.pdf'))
    return job, len(keys), len(d), bad


kinds = sys.argv[2:] or list(NUM)
jobs = [(f, k) for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.pdf'))) if ',' in f for k in kinds if k in os.path.basename(f).split('모음집')[1]]
total = C()
with ThreadPoolExecutor(8) as ex:
    for (f, k), n, pages, bad in ex.map(make, jobs):
        total[f] += n
        print(re.search(r'고\d', os.path.basename(f))[0], k, n, '문항', pages, '쪽', bad or '')
for f, n in total.items():
    m = len(re.findall(r'20\d\d_\d+월_고\d_[^\n_]+_\d+', ''.join(p.get_text() for p in pymupdf.open(f))))
    print('문항 합계', n, '/ 원본', m, '' if n == m or sys.argv[2:] else '★다름', os.path.basename(f)[:9])
