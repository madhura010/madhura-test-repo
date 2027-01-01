(()=>{
const data=JSON.parse(document.getElementById('mm-data').textContent);
const TYPES={acquisition:{label:'Acquisition',color:'#c2410c',w:3.2,dash:''},licence:{label:'Licence or asset rights',color:'#1f4fd8',w:1.8,dash:''},collaboration:{label:'Collaboration',color:'#0f766e',w:1.8,dash:'5 4'},supply:{label:'Supply or manufacturing',color:'#64748b',w:1.5,dash:'1 3'},dispute:{label:'Dispute',color:'#b91c1c',w:1.8,dash:'2 3'}};
const PAL=['#1f4fd8','#c2410c','#0f766e','#7c3aed','#b45309','#be185d','#4d7c0f','#475569','#0369a1'];
const cats=[...new Set(data.companies.map(c=>c.category))],catColor=Object.fromEntries(cats.map((c,i)=>[c,PAL[i%PAL.length]]));
const NS='http://www.w3.org/2000/svg',el=(t,a={},p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.append(e);return e};
const byId=Object.fromEntries(data.companies.map(c=>[c.id,{...c,x:0,y:0,vx:0,vy:0,deg:0}]));
const edges=data.deals.map((d,i)=>({...d,i,s:byId[d.source],t:byId[d.target]}));
edges.forEach(e=>{e.s.deg++;e.t.deg++});
const nodes=Object.values(byId),on=new Set(Object.keys(TYPES));let focusCat=null,sel=null,started=false,svg,gE,gN,W=900,H=620,alpha=1,raf=0,drag=null;
const $=q=>document.querySelector(q);
const r=n=>6+2.2*Math.sqrt(n.deg);
function a(href,text){const x=document.createElement('a');x.href=href;x.textContent=text;x.target='_blank';x.rel='noopener';return x}
function visible(e){return on.has(e.type)}
function build(){
  const box=$('#mm-canvas');W=box.clientWidth||900;H=Math.max(520,Math.min(820,W*0.95));
  svg=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Network of companies in the LNP space; lines are acquisitions, licences, collaborations and disputes'});
  const defs=el('defs',{},svg);
  for(const k in TYPES){const m=el('marker',{id:'ar-'+k,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'},defs);el('path',{d:'M0 0L10 5L0 10z',fill:TYPES[k].color},m)}
  gE=el('g',{},svg);gN=el('g',{},svg);
  nodes.forEach((n,i)=>{const ang=i*2.399,rad=40+i*7;n.x=W/2+Math.cos(ang)*rad;n.y=H/2+Math.sin(ang)*rad});
  edges.forEach(e=>{
    e.el=el('line',{stroke:TYPES[e.type].color,'stroke-width':TYPES[e.type].w,'stroke-dasharray':TYPES[e.type].dash,'marker-end':e.type==='collaboration'?'':`url(#ar-${e.type})`,opacity:.75,style:'cursor:pointer'},gE);
    el('title',{},e.el).textContent=`${e.s.name} → ${e.t.name}: ${TYPES[e.type].label}, ${e.date||'date not read'}`;
    e.el.onclick=()=>showDeal(e);
  });
  nodes.forEach(n=>{
    n.g=el('g',{style:'cursor:grab',tabindex:0,role:'button','aria-label':n.name},gN);
    n.c=el('circle',{r:r(n),fill:catColor[n.category],stroke:'#fff','stroke-width':1.5,'stroke-dasharray':/^Acquired/.test(n.stage)?'3 2':''},n.g);
    if(/^Acquired/.test(n.stage)){n.c.setAttribute('fill-opacity','.55');n.c.setAttribute('stroke',catColor[n.category])}
    n.t=el('text',{y:-r(n)-4,'text-anchor':'middle','font-size':11,fill:'#1c2430',style:'paint-order:stroke;stroke:#fff;stroke-width:3px;pointer-events:none'},n.g);n.t.textContent=n.name;
    n.g.onpointerdown=ev=>{drag=n;n.moved=false;n.g.setPointerCapture(ev.pointerId);ev.preventDefault()};
    n.g.onpointermove=ev=>{if(drag!==n)return;const p=pt(ev);n.x=p.x;n.y=p.y;n.moved=true;alpha=Math.max(alpha,.3);tick()};
    n.g.onpointerup=()=>{drag=null;if(!n.moved)showCompany(n)};
    n.g.onkeydown=ev=>{if(ev.key==='Enter')showCompany(n)};
  });
  box.replaceChildren(svg);
  for(let i=0;i<400;i++){step();alpha=Math.max(alpha,.5)}alpha=.5;
  tick();
}
function pt(ev){const b=svg.getBoundingClientRect();return{x:(ev.clientX-b.left)*W/b.width,y:(ev.clientY-b.top)*H/b.height}}
function step(){
  const vis=edges.filter(visible);
  for(const n of nodes){n.vx*=.82;n.vy*=.82;n.vx+=(W/2-n.x)*.0025;n.vy+=(H/2-n.y)*.0035}
  for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++){
    const A=nodes[i],B=nodes[j];let dx=A.x-B.x,dy=A.y-B.y,d2=dx*dx+dy*dy+.01;const f=7000/d2,d=Math.sqrt(d2);dx/=d;dy/=d;
    if(d<340){A.vx+=dx*f;A.vy+=dy*f;B.vx-=dx*f;B.vy-=dy*f}
  }
  for(const e of vis){const dx=e.t.x-e.s.x,dy=e.t.y-e.s.y,d=Math.sqrt(dx*dx+dy*dy)||1,f=(d-120)*.01;
    e.s.vx+=dx/d*f;e.s.vy+=dy/d*f;e.t.vx-=dx/d*f;e.t.vy-=dy/d*f}
  for(const n of nodes){if(drag===n)continue;n.x=Math.max(30,Math.min(W-30,n.x+n.vx*alpha));n.y=Math.max(24,Math.min(H-14,n.y+n.vy*alpha))}
  alpha*=.985;
}
// What is selected: a company or a relationship; everything else fades.
function touches(e){return sel.kind==='deal'?sel.ref===e:e.s===sel.ref||e.t===sel.ref}
function relevant(n){
  if(sel.kind==='deal')return sel.ref.s===n||sel.ref.t===n;
  return sel.ref===n||edges.some(e=>visible(e)&&((e.s===sel.ref&&e.t===n)||(e.t===sel.ref&&e.s===n)))
}
function paint(){
  for(const e of edges){
    const dx=e.t.x-e.s.x,dy=e.t.y-e.s.y,d=Math.sqrt(dx*dx+dy*dy)||1,rt=r(e.t)+2;
    e.el.setAttribute('x1',e.s.x);e.el.setAttribute('y1',e.s.y);e.el.setAttribute('x2',e.t.x-dx/d*rt);e.el.setAttribute('y2',e.t.y-dy/d*rt);
    const hide=!visible(e),dim=(sel&&!touches(e))||(focusCat&&e.s.category!==focusCat&&e.t.category!==focusCat);
    e.el.style.display=hide?'none':'';e.el.setAttribute('opacity',dim?.08:.75);
  }
  for(const n of nodes){
    n.g.setAttribute('transform',`translate(${n.x},${n.y})`);
    const dim=(focusCat&&n.category!==focusCat)||(sel&&!relevant(n));
    n.g.setAttribute('opacity',dim?.18:1);
    n.t.style.display=(n.deg>=3||sel?.ref===n||!dim&&focusCat||W>700)?'':'none';
  }
}
function tick(){step();paint();cancelAnimationFrame(raf);if(alpha>.02)raf=requestAnimationFrame(tick)}
function row(label,val){const d=document.createElement('div');const b=document.createElement('b');b.textContent=label+' ';d.append(b,document.createTextNode(val));return d}
function links(list){const d=document.createElement('div');d.className='mm-links';for(const l of list){d.append(a(l.url,l.label),' ')}return d}
function dealCard(e,from){
  const c=document.createElement('div');c.className='mm-deal';
  const h=document.createElement('div');h.innerHTML='<span class="mm-pill" style="background:'+TYPES[e.type].color+'"></span>';
  h.append(document.createTextNode(`${e.s.name} → ${e.t.name}`));c.append(h);
  c.append(row(TYPES[e.type].label+',',e.date||'date not read'),row('What:',e.asset));
  if(e.value)c.append(row('Value:',e.value));if(e.note)c.append(row('Note:',e.note));c.append(links(e.linkList));return c}
function showCompany(n){
  sel={kind:'company',ref:n};paint();const p=$('#mm-panel');p.replaceChildren();
  const h=document.createElement('h3');h.textContent=n.name;p.append(h,row('Category:',n.category),row('Stage:',n.stage),row('Where:',n.hq),(()=>{const d=document.createElement('p');d.textContent=n.note;return d})(),links(n.linkList));
  const rel=edges.filter(e=>e.s===n||e.t===n);
  const h4=document.createElement('h4');h4.textContent=`Relationships (${rel.length})`;p.append(h4);
  rel.forEach(e=>p.append(dealCard(e)));
}
function showDeal(e){sel={kind:'deal',ref:e};paint();const p=$('#mm-panel');p.replaceChildren();const h=document.createElement('h3');h.textContent='Relationship';p.append(h,dealCard(e))}
function controls(){
  const f=$('#mm-filters');f.replaceChildren();
  for(const k in TYPES){const l=document.createElement('label');const i=document.createElement('input');i.type='checkbox';i.checked=true;
    i.onchange=()=>{i.checked?on.add(k):on.delete(k);alpha=.5;tick()};
    const s=document.createElement('span');s.className='mm-pill';s.style.background=TYPES[k].color;l.append(i,s,document.createTextNode(' '+TYPES[k].label));f.append(l)}
  const lg=$('#mm-legend');lg.replaceChildren();
  for(const c of cats){const b=document.createElement('button');b.type='button';b.className='mm-chip';b.innerHTML='<i style="background:'+catColor[c]+'"></i>';b.append(document.createTextNode(c));
    b.onclick=()=>{focusCat=focusCat===c?null:c;lg.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b&&focusCat?'true':'false'));paint()};lg.append(b)}
  const s=$('#mm-find');s.oninput=()=>{const q=s.value.trim().toLowerCase();const n=q&&nodes.find(x=>x.name.toLowerCase().includes(q));if(n)showCompany(n)};
}
const parse=t=>t.split(';').filter(Boolean).map(x=>{const[l,...u]=x.split('|');return{label:l,url:u.join('|')}});
nodes.forEach(n=>n.linkList=parse(n.links));
edges.forEach(e=>e.linkList=parse(e.links));
function fit(){
  const box=$('#mm-canvas'),w=box.clientWidth;if(!svg||!w||Math.abs(w-W)<8)return;
  const h=Math.max(520,Math.min(820,w*0.95)),sx=w/W,sy=h/H;W=w;H=h;
  nodes.forEach(n=>{n.x*=sx;n.y*=sy});svg.setAttribute('viewBox',`0 0 ${W} ${H}`);alpha=Math.max(alpha,.3);tick();
}
let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(fit,150)});
window.mmInit=()=>{if(started){fit();return}started=true;controls();build()};
})();
