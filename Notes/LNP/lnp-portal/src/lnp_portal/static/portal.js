{
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],pages=$$('.page'),rail=$('#rail'),top=$('.top');
const toggle=o=>{rail.classList.toggle('open',o);$('.nav-toggle').setAttribute('aria-expanded',o)};
const slug=t=>t.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
// Give every sub-header an id, so the rail and other pages can link to it.
pages.forEach(p=>$$('#'+CSS.escape(p.id)+' h2').forEach(h=>{if(!h.id)h.id=p.id+'--'+slug(h.textContent)}));
const sizeRail=()=>document.documentElement.style.setProperty('--top',top.offsetHeight+'px');
let spy=[];
function subs(p){
  $$('.rail .subs').forEach(x=>x.remove());spy=[];
  const link=rail.querySelector('.rail-group:not([hidden]) a[href="#'+CSS.escape(p.id)+'"]');
  const heads=[...p.querySelectorAll('h2')];
  if(!link||!heads.length)return;
  const ul=document.createElement('ul');ul.className='subs';
  for(const h of heads){const li=document.createElement('li'),a=document.createElement('a');a.href='#'+h.id;a.textContent=h.textContent;li.append(a);ul.append(li);spy.push([h,a])}
  link.after(ul);link.scrollIntoView({block:'nearest'});mark();
}
function mark(){
  const atEnd=innerHeight+scrollY>=document.documentElement.scrollHeight-4;
  const pinned=atEnd&&spy.find(([h])=>'#'+h.id===decodeURIComponent(location.hash));
  let cur=null;for(const[h,a]of spy){if(h.getBoundingClientRect().top<top.offsetHeight+24)cur=a}
  if(pinned)cur=pinned[1];
  spy.forEach(([,a])=>a===cur?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
}
function go(){
  const el=document.getElementById(decodeURIComponent(location.hash.slice(1)))||pages[0],p=el.closest('.page')||pages[0],tab=p.dataset.tab;
  pages.forEach(x=>x.classList.toggle('on',x===p));
  $$('.tabs a').forEach(a=>a.dataset.tab===tab?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  $$('.rail-group').forEach(g=>g.hidden=g.dataset.tab!==tab);
  rail.querySelectorAll('a').forEach(a=>a.getAttribute('href')==='#'+p.id?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  document.title=(p===pages[0]?'':p.dataset.title+' — ')+'LNP system of intelligence';
  toggle(false);sizeRail();subs(p);
  if(p.id==='market-map'&&window.mmInit)window.mmInit();
  if(el===p)scrollTo(0,0);else el.scrollIntoView();
  mark();
}
$('.nav-toggle').onclick=()=>toggle(!rail.classList.contains('open'));
let tick=0;addEventListener('scroll',()=>{if(!tick)tick=requestAnimationFrame(()=>{tick=0;mark()})},{passive:true});
addEventListener('resize',sizeRail);
const words=p=>{const c=p.cloneNode(true);c.querySelectorAll('script').forEach(s=>s.remove());return c.textContent};
const index=pages.map(p=>({id:p.id,t:p.dataset.title,x:(p.dataset.title+' '+words(p)).toLowerCase()}));
const hits=$('.hits');
$('.search').oninput=e=>{
  const q=e.target.value.trim().toLowerCase();hits.replaceChildren();hits.hidden=q.length<2;if(q.length<2)return;
  const found=index.filter(r=>r.x.includes(q)).sort((a,b)=>b.t.toLowerCase().includes(q)-a.t.toLowerCase().includes(q));
  for(const r of found.slice(0,15)){const li=document.createElement('li'),a=document.createElement('a');a.href='#'+r.id;a.textContent=r.t;li.append(a);hits.append(li)}
  const li=document.createElement('li');li.className='muted';li.textContent=found.length?`${found.length} page(s) match`:'Nothing found. Try another word.';hits.append(li);
};
hits.onclick=()=>{hits.hidden=true};
addEventListener('hashchange',go);go();
}
