# python sheet.py <저장 파일> <가로 화소> <쪽 ...>  쪽 미리보기 모음
import sys,os,pymupdf as fz
from PIL import Image
d=fz.open(os.path.dirname(os.path.abspath(__file__))+'/book.pdf');w=int(sys.argv[2]);N=[int(x) for x in sys.argv[3:]];c=min(4,len(N)) if w>250 else 10;h=int(w*1.4142)
m=Image.new('RGB',(c*(w+6),-(-len(N)//c)*(h+6)),'#777')
for k,n in enumerate(N):
    p=d[n-1].get_pixmap(matrix=fz.Matrix(w/595.28,w/595.28));m.paste(Image.frombytes('RGB',(p.width,p.height),p.samples),(k%c*(w+6),k//c*(h+6)))
m.save(sys.argv[1])
