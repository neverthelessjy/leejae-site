"""원본과 결과 PDF의 글자를 대조한다. 사용법: python check.py <원본.pdf> <결과.pdf>"""
import re, sys, pymupdf
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
def words(p, cut):
    r = []
    for pg in pymupdf.open(p):
        t = ''.join(pg.get_text(clip=pymupdf.Rect(0, cut, pg.rect.width, 770 if cut else 900)))
        r.append(t)
    return ''.join(r)
a, b = words(sys.argv[1], 80), words(sys.argv[2], 0)
for name, rx in (('영어 단어', r"[A-Za-z]+"), ('한글 글자', r'[가-힣]'), ('선지 번호', r'[①-⑤]')):
    if name == '영어 단어':
        ca, cb = Counter(re.findall(rx, a)), Counter(re.findall(rx, b))
    else:
        ca, cb = Counter(re.findall(rx, a)), Counter(re.findall(rx, b))
    print(name, sum(ca.values()), sum(cb.values()), '빠짐:', dict(ca - cb), '더해짐:', dict(cb - ca))
