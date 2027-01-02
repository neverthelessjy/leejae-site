"""합본에만 있는 16문항의 과제 파일 4개. 사용법: python extra.py <원본폴더>   윈도우 전용(render.ps1 사용)."""
import collections, glob, os, re, shutil, subprocess, sys, tempfile
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
WORK = os.path.join(tempfile.gettempdir(), 'type-homework-extra')
os.makedirs(WORK, exist_ok=True)
# (연도, 학년, 합본 파일명에 든 글자, 원래 문항 번호, 유형)
JOBS = [('2023', '고1', '빈칸 추론, 어법', '29', '어법'), ('2023', '고1', '빈칸 추론, 어법', '30', '어휘'),
        ('2025', '고2', '목적, 실용문', '19', '분위기'), ('2025', '고2', '주제, 요지', '20', '주장')]


def segments(path, num):
    """생성 스크립트와 따로, 원본에서 해당 번호의 문제·해설 글자를 잘라 온다(왼쪽 단 -> 오른쪽 단)."""
    text = ''
    for p in pymupdf.open(path):
        mid = p.rect.width / 2
        for x0, x1 in ((0, mid), (mid, p.rect.width)):
            text += p.get_text(clip=pymupdf.Rect(x0, 80, x1, 770))
    parts = re.split(r'(20\d\d_\d+월_고\d_[^\n_]+_\d+(?:[-~]\d+)?)', text)
    first_a = re.search(r'(?m)^\s*\d+\)\s*[①-⑤]\s*$', parts[-1]).start()
    parts[-1], answers = parts[-1][:first_a], parts[-1][first_a:]
    title = r'(?m)^.*(?:20\d\d년 고\d|유형별 모음집).*$|^\s*정답\s*$'
    qs, keys, body = [], [], ''
    for i in range(1, len(parts), 2):
        if parts[i].rsplit('_', 1)[1] in num.split(','):
            qs.append(int(re.search(r'(?m)^\s*(\d+)\.', parts[i + 1])[1]))
            body += parts[i] + re.sub(title, '', parts[i + 1])
    chunks = re.split(r'(?m)^\s*(\d+)\)\s*([①-⑤])\s*$', re.sub(title, '', answers))
    ans = {int(chunks[i]): (chunks[i + 1], chunks[i + 2]) for i in range(1, len(chunks), 3)}
    text = body + ''.join(ans[n][1] for n in qs)
    heads = '|'.join(h.strip().replace(' ', r'\s*') for h in re.split('모음집', os.path.basename(path)[:-4])[1].lstrip(' _0123456789').split(','))
    text = re.sub(r'본 자료는[\s\S]*?금지하고\s*있습니다\.', '', re.sub(rf'(?m)^\s*(?:{heads})\s*$', '', text))
    return text, [ans[n][0] for n in qs]


for year, grade, name, num, kind in JOBS:
    src, = [f for f in glob.glob(os.path.join(SRC, f'{year}년_{grade}_*.pdf')) if name in f]
    out = os.path.join(WORK, f'{year}_{grade}_{kind}')
    if os.path.exists(out + '.pdf'):
        os.remove(out + '.pdf')
    subprocess.run([sys.executable, os.path.join(HERE, 'build.py'), src, out + '.html', 'a'], check=True,
                   env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ONLY': num, 'KIND': kind})
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    os.path.join(HERE, '../../promo/render.ps1'), out + '.html', 'pdf'], capture_output=True, timeout=300)
    a, keys = segments(src, num)
    d = pymupdf.open(out + '.pdf')
    b = ''.join(p.get_text() for p in d)
    C = collections.Counter
    for label, rx in (('영어', r'[A-Za-z]+'), ('한글', r'[가-힣]'), ('숫자', r'\d+'), ('선지 번호', r'[①-⑤]')):
        miss = C(re.findall(rx, a)) - C(re.findall(rx, b))
        if label == '한글':
            miss -= C('해석어휘와및어구' * 20)
        if miss:
            print('  빠짐', label, dict(miss))
    if extra := [e for e in re.findall(r'이그잼|저작권|무단|(?m:^(?:내용일치|요약문|어휘|의미 추론)$)', b) if e != kind]:
        print('  섞인 글', extra)
    got = [k for _, k in sorted((int(n), k) for n, k in re.findall(r'(?<!\d)(\d+)\s*([①-⑤])\s*20\d\d년', b))]
    print(year, grade, kind, '원본 문항', len(keys), '정답', ''.join(keys), '결과', ''.join(got), '' if got == keys else '★불일치')
    for i, p in enumerate(d, 1):
        if f'{i} / {len(d)}' not in p.get_text():
            print('  잘림', i)
    dst = os.path.join(SRC, '과제용 A안', kind)
    os.makedirs(dst, exist_ok=True)
    shutil.copyfile(out + '.pdf', os.path.join(dst, f'{year}년 {grade} {kind} 과제.pdf'))
