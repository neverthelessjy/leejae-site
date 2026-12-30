"""python render.py <저장 폴더> : half·prehigh 카드를 1080×1350 PNG로 뽑고 넘침을 검사한다(윈도우 Edge, pillow)."""
import sys, subprocess, tempfile, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
sys.stdout.reconfigure(encoding='utf8')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
here = Path(__file__).resolve().parent
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
NAME = {'half': '대치에스 Half Grammar 인스타', 'prehigh': '대치에스 예비고1 어법+독해 인스타'}
JS = """<script>addEventListener('load',()=>document.fonts.ready.then(()=>{let r=[];
document.querySelectorAll('.card').forEach(c=>{let R=c.getBoundingClientRect();
if(c.scrollHeight>1350)r.push(c.id+' 높이 '+c.scrollHeight);
c.querySelectorAll('*').forEach(e=>{if(e.closest('svg'))return;let q=e.getBoundingClientRect();if(q.right>R.right+1||q.left<R.left-1||q.bottom>R.bottom+1)r.push(c.id+' '+e.tagName+' '+e.className)})});
let f=[...document.fonts].filter(x=>x.status=='loaded').map(x=>x.family+x.weight+x.style);
document.body.dataset.check='넘침 '+JSON.stringify(r)+' 글꼴 '+f.join(',')}))</script>"""

def run(k):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        base = [EDGE, '--headless=new', '--disable-gpu', f'--user-data-dir={t}', '--virtual-time-budget=10000',
                '--hide-scrollbars', '--window-size=1080,6750']
        png = Path(t) / 's.png'
        subprocess.run(base + [f'--screenshot={png}', (here / f'{k}.html').as_uri()], capture_output=True, timeout=60)
        im = Image.open(png).convert('RGB')
        for i in range(5):
            im.crop((0, 1350*i, 1080, 1350*(i+1))).save(out / f'{NAME[k]} {i+1}.png', optimize=True)
        tmp = here / f'_{k}.html'
        tmp.write_text((here / f'{k}.html').read_text('utf8').replace('</body>', JS + '</body>'), 'utf8')
        try:
            d = subprocess.run(base + ['--dump-dom', tmp.as_uri()], capture_output=True, timeout=60).stdout.decode('utf8')
        finally:
            tmp.unlink()
        m = re.search(r'data-check="([^"]*)"', d)
        return k, im.size, m and m[1].replace('&quot;', '"')

def main():
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(run, NAME): print(*r)

if __name__ == '__main__': main()
