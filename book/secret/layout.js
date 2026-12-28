// 문항을 짝수 쪽에 나눠 담고(개념-필기 쪽이 늘 마주 보게), 정답을 단에 채우고, 화살표를 그린다. 넘치면 제목에 OVERFLOW를 남긴다.
document.fonts.ready.then(()=>{
const mm=96/25.4,bad=[],$=(s,e=document)=>[...e.querySelectorAll(s)];
$('.con').forEach(p=>{const c=p.querySelector('.clue'),lim=()=>p.getBoundingClientRect().bottom-17*mm;
 for(const k of['dense','dense2']){if(c.getBoundingClientRect().bottom<=lim()+1&&(k=='dense2'||c.clientHeight-[...c.children].reduce((a,x)=>a+x.offsetHeight,0)>18*mm))break;p.classList.add(k)}
 if(c.getBoundingClientRect().bottom>lim()+1)bad.push('개념'+p.dataset.u+':'+Math.round((c.getBoundingClientRect().bottom-lim())/mm)+'mm');
 $('.ex,.warm .wr,table.r',p).forEach(e=>{if(e.scrollWidth>e.clientWidth+2)bad.push('가로'+p.dataset.u+':'+e.textContent.slice(0,25))})});
$('.tests').forEach(p=>{const box=p.querySelector('.items'),B=[...box.children],H=box.clientHeight-4*mm,g=3.2*mm,h=B.map(b=>b.offsetHeight),n=B.length;
 let best=null;for(let T=2;T<=8&&!best;T+=2){const memo={};const f=(i,t)=>{if(i==n)return t==0?[0,[]]:null;if(t==0)return null;const key=i+','+t;if(key in memo)return memo[key];
  let r=null,s=-g;for(let j=i;j<n;j++){s+=h[j]+g;if(s>H)break;const q=f(j+1,t-1);if(q){const c=((H-s)/mm)**2+(B[i].querySelector('.th')?0:2500)+q[0];if(!r||c<r[0])r=[c,[j+1,...q[1]]]}}
  return memo[key]=r};best=f(0,T)}
 if(!best){bad.push('문항'+p.dataset.u);return}
 let i=0,last=p;best[1].forEach((e,k)=>{const q=k?p.cloneNode(true):p;if(k){last.after(q);last=q}q._b=B.slice(i,e);i=e});
 let q=p;for(let k=0;k<best[1].length;k++){const it=q.querySelector('.items');it.innerHTML='';q._b.forEach(b=>it.append(b));
  q.querySelector('.badge b').textContent=[...new Set(q._b.map(b=>b.dataset.k))].join(' · ');
  const sum=()=>q._b.reduce((a,b)=>a+b.offsetHeight,0),cards=q._b.map(b=>b.querySelector('.ans')).filter(Boolean);
  for(let r=0;r<2;r++){const free=H-sum()-g*(q._b.length-1);if(cards.length&&free>cards.length*13*mm)cards.forEach(a=>{let t=a.parentNode.querySelector('.tr');if(!t){t=document.createElement('div');t.className='tr';a.before(t)}t.insertAdjacentHTML('beforeend','<div class="ans">'+(r?'':'해석')+'<i></i></div>')})}
  const free=H-sum(),gap=free/Math.max(1,q._b.length-1);
  if(gap>17*mm){it.style.justifyContent='flex-start';it.style.gap=Math.min(12*mm,(free-34*mm)/q._b.length)+'px';const left=free-parseFloat(it.style.gap)*q._b.length;if(left>30*mm)it.insertAdjacentHTML('beforeend','<div class="nb again"><h3>틀린 문장 다시 쓰기</h3><div></div></div>')}
  q=q.nextElementSibling}});
$('.rdp').forEach(p=>{const q=p.querySelector('.rq'),P=$('.ps',p),n=p.querySelector('.nb'),over=()=>q.scrollHeight>q.clientHeight+1||(n&&n.offsetHeight<24*mm),set=(z,l)=>P.forEach(e=>{e.style.fontSize=z+'pt';e.style.lineHeight=l});
 let z=11.4,l=1.5;while(over()&&z>10){z-=.1;set(z,l)}while(over()&&l>1.36){l-=.02;set(z,l)}if(over())bad.push('지문'+p.dataset.u+':'+Math.round((q.scrollHeight-q.clientHeight)/mm)+'mm');
 while(!over()&&l<(n?1.66:1.72)){l+=.02;set(z,l);if(over()){l-=.02;set(z,l);break}}
 if(!n)q.style.justifyContent='space-between';p.dataset.z=z.toFixed(1)});
$('.answers').forEach(p=>{const pool=p.querySelector('.pool'),B=[...pool.children];pool.remove();let q=p,cols=$('.two>div',p),k=0,HH=p.querySelector('.two').clientHeight;const blank=p.cloneNode(true);
 const next=()=>{if(++k>1){const m=blank.cloneNode(true);q.after(m);q=m;cols=$('.two>div',q);k=0}};
 let starts=B.map((b,i)=>b.querySelector('.ah')?i:-1).filter(i=>i>=0);
 B.forEach((b,i)=>{cols[k].append(b);if(cols[k].scrollHeight>HH||[...cols[k].children].reduce((a,x)=>a+x.offsetHeight,0)>HH-2*mm){b.remove();next();cols[k].append(b)}
  else if(k==0&&b.querySelector('.ah')&&i>0&&starts.indexOf(i)==starts.length-1){const rest=B.slice(i);b.remove();cols[1].append(...rest);const hh=rest.reduce((a,x)=>a+x.offsetHeight,0);rest.forEach(x=>x.remove());if(hh<HH-4*mm)k=1;cols[k].append(b)}})});
$('.head h1').forEach(e=>{let z=parseFloat(getComputedStyle(e).fontSize);while(e.offsetHeight>z*1.75&&z>12)e.style.fontSize=--z+'px'});
$('.pg').forEach((p,i)=>{const b=p.querySelector('.foot b');if(b)b.textContent=i+1});
$('.con').forEach(p=>{const i=$('.pg').indexOf(p)+1;if(i%2)bad.push('짝수쪽 아님'+p.dataset.u)});
$('.ex').forEach(e=>{const o=e.getBoundingClientRect(),s=e.querySelector('.s1'),ms=$('.m,.a',e);if(!s||!ms.length)return;
 const r=s.getBoundingClientRect(),ko=/[가-힣]/.test(s.dataset.l);let d='';
 ms.forEach((m,i)=>{const q=m.getBoundingClientRect(),x=q.left+q.width/2-o.left,y0=q.bottom-o.top,b=r.bottom-o.top+((ko?5.2:3.4)+i*2.6)*mm,t=r.right-o.left-(2+i*3)*mm,y1=r.bottom-o.top+1*mm;
 d+=`M${x} ${y0}V${b}H${t}V${y1}M${t-3} ${y1+4}L${t} ${y1}L${t+3} ${y1+4}`});e.insertAdjacentHTML('beforeend','<svg><path d="'+d+'"/></svg>')});
document.title+=bad.length?' OVERFLOW '+bad.join(' / '):' OK'});
