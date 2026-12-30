// node build.js 2027-01 <저장 폴더> : 월별 json으로 게시물마다 카드 3장(문제·정답·저장 안내), 검수용 모음, 게시 문구를 만든다.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [month, out] = process.argv.slice(2);
const posts = JSON.parse(fs.readFileSync(path.join(__dirname, month + '.json'), 'utf8'));
const logo = 'file://' + path.join(__dirname, '../assets/leejae-logo-bubble-black.png');
const pick = (q, a) => q.replace(/\[(.+?) \/ (.+?)\]/, (_, x, y) => a
  ? `<b class="ans">${a}</b>` : `<span class="opt">[ ${x} / ${y} ]</span>`);
const cards = posts.map(p => {
  const m = p.q.match(/\[(.+?) \/ (.+?)\]/);
  if (!m || ![m[1], m[2]].includes(p.a)) throw new Error('정답이 선택지에 없음: ' + p.q);
  return `
<div class="card q"><div class="tag">${p.topic}</div><h2>알맞은 것을<br>고르세요</h2>
 <p class="en">${pick(p.q)}</p><p class="foot">정답과 이유는 다음 장에</p></div>
<div class="card d"><div class="tag">${p.topic} · 정답</div><p class="big">${p.a}</p>
 <p class="en s">${pick(p.q, p.a)}</p><p class="ko">${p.ko}</p><p class="why">${p.why}</p></div>
<div class="card c"><div class="tag">같이 비교하기</div><p class="en">${p.cmp}</p><p class="why">${p.cmpko}</p>
 <div class="end"><div><b>저장해 두고<br>시험 전에 다시 보세요</b><span>수업 상담은 프로필 링크에서</span></div><img src="${logo}"></div></div>`;
}).join('');
const html = `<!doctype html><html lang="ko"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Noto+Serif+KR:wght@800&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{display:grid;grid-template-columns:repeat(3,1080px);gap:40px;padding:40px;width:3400px;background:#777;font-family:'Noto Sans KR',sans-serif;word-break:keep-all;text-wrap:pretty}
.card{width:1080px;height:1350px;padding:96px 84px;background:#f4f1ea;color:#0d0f17;display:flex;flex-direction:column;overflow:hidden}
.d{background:#0d0f17;color:#f4f1ea}
.tag{font-size:38px;font-weight:700;color:#80591a}.d .tag{color:#c9a45c}
h2{font-family:'Noto Serif KR',serif;font-weight:800;font-size:88px;line-height:1.25;letter-spacing:-.02em;margin-top:28px}
.en{font-family:'Playfair Display',serif;font-weight:700;font-size:76px;line-height:1.42;margin:auto 0;font-variant-numeric:lining-nums}
.en b{color:#80591a}.opt{color:#80591a;white-space:nowrap}
.en.s{font-size:62px;margin:0}.d .en b{color:#c9a45c}
.big{font-family:'Playfair Display',serif;font-weight:700;font-size:170px;line-height:1.2;color:#c9a45c;margin:36px 0 48px}
.ko{font-size:36px;line-height:1.55;color:#c3c6cf;margin-top:24px}
.why{font-size:48px;line-height:1.6;font-weight:500;text-wrap:balance}.d .why{margin-top:auto;border-top:2px solid #c9a45c;padding-top:44px}
.foot{font-size:36px;font-weight:500;border-top:2px solid #0d0f17;padding-top:36px}
.c .why{margin-bottom:72px}
.end{border-top:2px solid #0d0f17;padding-top:56px;display:flex;justify-content:space-between;align-items:center}
.end b{display:block;font-size:46px;line-height:1.4}.end span{display:block;font-size:36px;margin-top:18px}.end img{height:210px}
</style></head><body>${cards}</body></html>`;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const tmp = path.join(out, 'cards.html'); fs.writeFileSync(tmp, html);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 3400, height: 1400 } });
  await p.goto('file://' + path.resolve(tmp), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(() => ({ fonts: [...new Set([...document.fonts].filter(f => f.status == 'loaded').map(f => f.family))],
    over: [...document.querySelectorAll('.card')].map((c, i) => c.scrollHeight > c.clientHeight || c.scrollWidth > c.clientWidth ? i + 1 : 0).filter(Boolean) })));
  const els = await p.$$('.card');
  for (let i = 0; i < els.length; i++) await els[i].screenshot({ path: path.join(out, `${posts[Math.floor(i / 3)].date} 퀴즈 ${i % 3 + 1}.png`) });
  await p.screenshot({ path: path.join(out, `${month} 검수용 모음.png`), fullPage: true });
  await b.close();
  fs.writeFileSync(path.join(out, `${month} 게시 문구.md`), `# ${month} 게시 문구 (영어 문장·해설 검수 필요)\n\n` + posts.map(x =>
    `## ${x.date} ${x.topic}\n\n${x.hook}\n\n답을 댓글로 남기고 다음 장에서 확인해 보세요.\n\n수업 상담은 프로필 링크에서\n\n#이재영어 #영어어법 #영문법 #고등영어 #내신영어 #대치동영어\n`).join('\n'));
})();
