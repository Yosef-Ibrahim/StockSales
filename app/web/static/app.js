const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ic=(d,n=20)=>`<svg width="${n}" height="${n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
const ARROW=ic('M5 12h14M13 6l6 6-6 6');
const LOGO='<svg class="av" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="url(#lg)"/><g fill="#0a1226"><rect class="lb" x="9" y="18" width="6" height="14" rx="2"/><rect class="lb" x="17" y="10" width="6" height="22" rx="2" style="animation-delay:-.8s"/><rect class="lb" x="25" y="14" width="6" height="18" rx="2" style="animation-delay:-1.6s"/></g></svg>';
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
/* background: live demand bars, a forecast line with a travelling dot, drifting dust */
const cv=$('#bg'),cx=cv.getContext('2d');let W,H,P=[];
function fit(){W=cv.width=innerWidth;H=cv.height=innerHeight;P=Array.from({length:Math.min(60,W/24|0)},()=>({x:Math.random()*W,y:Math.random()*H,r:Math.random()*1.6+.4,v:Math.random()*.25+.05}))}
function frame(ms){const t=ms/1000,N=44,bw=W/N,tops=[];cx.clearRect(0,0,W,H);
for(let i=0;i<N;i++){const h=H*(.17+.1*Math.sin(i*.45+t*.9)+.06*Math.sin(i*.17-t*.6)+.08*i/N),g=cx.createLinearGradient(0,H-h,0,H);g.addColorStop(0,'rgba(53,224,161,.6)');g.addColorStop(1,'rgba(53,224,161,0)');
cx.fillStyle=g;cx.beginPath();(cx.roundRect||cx.rect).call(cx,i*bw+bw*.15,H-h,bw*.7,h,6);cx.fill();tops.push([i*bw+bw/2,H-h-16])}
cx.strokeStyle='#ffc53d';cx.lineWidth=2.5;cx.shadowColor='#ffc53d';cx.shadowBlur=14;cx.beginPath();tops.forEach(([x,y],i)=>i?cx.lineTo(x,y):cx.moveTo(x,y));cx.stroke();
const k=((t*.07)%1)*(N-1),i=Math.floor(k),f=k-i,[x1,y1]=tops[i],[x2,y2]=tops[Math.min(i+1,N-1)];
cx.fillStyle='#fff';cx.shadowBlur=22;cx.beginPath();cx.arc(x1+(x2-x1)*f,y1+(y2-y1)*f,5.5,0,7);cx.fill();cx.shadowBlur=0;
cx.fillStyle='rgba(180,200,255,.5)';P.forEach(p=>{if(!RM)p.y-=p.v;if(p.y<0)p.y=H;cx.beginPath();cx.arc(p.x,p.y,p.r,0,7);cx.fill()});
if(!RM)requestAnimationFrame(frame)}
addEventListener('resize',()=>{fit();RM&&frame(0)});fit();requestAnimationFrame(frame);
/* tools */
const T=[['forecast','Demand forecast','M5 20v-7M12 20V5M19 20v-11','Predict daily unit sales for any store and product, up to 16 days ahead.'],
['promo','Promotion impact','M3 3h8l10 10-8 8L3 11zM8 8h.01','See how many extra units a promotion is expected to sell.'],
['procure','Procurement plan','M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10','Get the order quantity that avoids both stockouts and overstock.']];
$('.brand').innerHTML=LOGO.replace('"av"','"logo"')+'StockSense';
$('#tabs').innerHTML=T.map(([id,l])=>`<button class="tab" data-v="${id}">${l}</button>`).join('');
$('#cards').innerHTML=T.map(([id,l,d,x],i)=>`<button class="fc" data-v="${id}" style="animation-delay:${.5+i*.12}s"><div class="fi">${ic(d,22)}</div><b>${l}</b><span>${x}</span></button>`).join('');
document.addEventListener('click',e=>{const b=e.target.closest('[data-v]');if(b)location.hash='#'+b.dataset.v});
let ref={stores:[],families:[]};const built={};
const F={
forecast:{u:'/api/forecast',run:'Run forecast',f:[['store_nbr','Store','store'],['family','Product family','family'],['item_nbr','Item number (optional, overrides family)','item'],
 ['start_date','Start date','date','2017-08-16'],['horizon_days','Days to forecast','range',16],['on_promotion','Promotion planned in this period','switch']]},
promo:{u:'/api/promo-impact',run:'Estimate lift',f:[['family','Product family','family!'],['store_type','Store type','stype'],['start_date','Promotion start','date','2017-08-16'],['end_date','Promotion end','date','2017-08-31']]},
procure:{u:'/api/procurement',run:'Plan order',f:[['store_nbr','Store','store'],['item_nbr','Item number','item'],['order_date','Order date','date','2017-08-16'],['stock_on_hand','Stock on hand (units)','num',0],
 ['on_order','Already on order (units)','num',0],['lead_time_days','Lead time (days)','num',3],['review_period_days','Days between orders','num',7],['service_level','Service level','sl'],['on_promotion','Promotion planned','switch']]}};
function fld([k,l,t,v]){const r=t.endsWith('!');t=t.replace('!','');let h;
if(t=='store')h=`<select name="${k}" data-num>${ref.stores.map(s=>`<option value="${s.store_nbr}">Store ${s.store_nbr}, ${esc(s.city)} (type ${s.type})</option>`).join('')}</select>`;
else if(t=='family')h=`<select name="${k}">${r?'':'<option value="">Select a family</option>'}${ref.families.map(f=>`<option>${esc(f.family)}</option>`).join('')}</select>`;
else if(t=='stype')h=`<select name="${k}"><option value="">All store types</option>${[...'ABCDE'].map(x=>`<option>${x}</option>`).join('')}</select>`;
else if(t=='sl')h=`<select name="${k}" data-num>${[['0.9','90%'],['0.95','95%'],['0.975','97.5%'],['0.99','99%']].map(([a,b])=>`<option value="${a}"${a=='0.95'?' selected':''}>${b} chance of not running out</option>`).join('')}</select>`;
else if(t=='item')h=`<input name="${k}" type="number" min="1" placeholder="e.g. 103665"><span class="hint"></span>`;
else if(t=='range')h=`<input name="${k}" type="range" min="1" max="16" value="${v}"><output>${v}</output>`;
else if(t=='switch')return `<label class="sw"><input name="${k}" type="checkbox">${l}</label>`;
else h=`<input name="${k}" type="${t=='num'?'number':'date'}"${t=='num'?' min="0" step="any"':''} value="${v??''}">`;
return `<label class="f">${l}${h}</label>`}
const payload=id=>{const o={};$$(`#v-${id} [name]`).forEach(e=>{const v=e.type=='checkbox'?e.checked:e.value;if(v==='')return;o[e.name]=(e.type=='number'||e.type=='range'||e.hasAttribute('data-num'))?Number(v):v});return o};
const note=(c,t)=>`<div class="note ${c}">${t}</div>`;
const PH='<div class="ph"><div class="chart ghost">'+Array.from({length:16},(_,i)=>`<i style="--h:${25+55*Math.abs(Math.sin(i*.6))}%;animation-delay:${-i*.2}s"></i>`).join('')+'</div>Fill in the form and run it. Your result appears here.</div>';
function count(e){const n=+e.dataset.n,t0=performance.now(),dec=Number.isInteger(n)?0:1,s=t=>{const p=RM?1:Math.min((t-t0)/900,1);e.textContent=(n*(1-Math.pow(1-p,3))).toFixed(dec);if(p<1)requestAnimationFrame(s)};requestAnimationFrame(s)}
function out(d){const p=d.predictions;let h='';
if(Array.isArray(p)&&p.length){const m=Math.max(...p.map(x=>x.predicted_units))||1;h+=`<div class="chart">${p.map((x,i)=>`<i style="--h:${x.predicted_units/m*100}%;animation-delay:${i*45}ms" title="${esc(x.date)}: ${x.predicted_units}"></i>`).join('')}</div><div class="axis"><span>${esc(p[0].date)}</span><span>${esc(p[p.length-1].date)}</span></div>`}
return h+'<div class="tiles">'+Object.entries(d).filter(([k,v])=>typeof v!='object').map(([k,v],i)=>`<div class="tile" style="animation-delay:${i*70}ms"><small>${esc(k.replace(/_/g,' '))}</small><b${typeof v=='number'?` data-n="${v}"`:''}>${typeof v=='number'?0:esc(v)}</b></div>`).join('')+'</div>'}
async function run(id){const box=$('#res-'+id);box.innerHTML='<div class="skel"></div>';
const r=await fetch(F[id].u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload(id))}).catch(()=>null);
if(!r){box.innerHTML=note('ne','Could not reach the server.');return}
const d=await r.json().catch(()=>({})),x=d.detail;
if(r.ok){box.innerHTML=out(d);$$('#res-'+id+' [data-n]').forEach(count)}
else if(r.status==503)box.innerHTML=note('nb','This tool is not available yet. Your entries are fine, so please check back soon.');
else box.innerHTML=note('ne',Array.isArray(x)?x.map(e=>esc(e.msg.replace('Value error, ',''))+` (${esc(e.loc[e.loc.length-1])})`).join('<br>'):esc((x&&x.message)||x||'Something went wrong.'))}
function build(id){if(built[id])return;built[id]=1;const c=F[id],t=T.find(x=>x[0]==id);
$('#v-'+id).innerHTML=`<div class="wrap"><div class="head"><div class="fi">${ic(t[2],26)}</div><div><h2>${t[1]}</h2><p>${t[3]}</p></div></div>
<div class="card"><form>${c.f.map(fld).join('')}<button class="run" type="submit">${c.run}</button></form></div>
<div class="col"><div class="card"><h3>Result</h3><div id="res-${id}">${PH}</div></div></div></div>`;
const v=$('#v-'+id);
v.addEventListener('input',e=>{if(e.target.type=='range')e.target.nextElementSibling.value=e.target.value});
v.addEventListener('change',async e=>{if(e.target.name!='item_nbr')return;const h=e.target.parentNode.querySelector('.hint');if(!e.target.value){h.textContent='';return}
const r=await fetch('/api/items/'+e.target.value),i=r.ok?await r.json():null;h.textContent=i?`${i.family}${i.perishable?', perishable':''}`:'Unknown item number'});
v.querySelector('form').onsubmit=e=>{e.preventDefault();run(id)}}
const SUG={home:['What is StockSense?','What can I do with the tools?','How do I start a new chat?'],
forecast:['What do I enter to forecast demand?','What does promotion planned mean?','How many days can I forecast?'],
promo:['What does promotion lift mean?','What is store type?','How do I read the result?'],
procure:['What is service level?','What is lead time?','How is the order quantity calculated?']};
function sugg(id){$('#qs').innerHTML=SUG[id].map(q=>`<button class="pill" type="button">${q}</button>`).join('')}
addEventListener('hashchange',route);
function route(){const v=(location.hash||'#home').slice(1),id=v=='home'||F[v]?v:'home';document.body.className=id=='home'?'land':'app';
$$('.view').forEach(e=>e.classList.toggle('on',e.id=='v-'+id));$$('.tab').forEach(b=>b.classList.toggle('on',b.dataset.v==id));if(F[id])build(id);sugg(id)}
/* help chatbot */
const KEY='pq_chats',bottom=()=>$('#msgs').scrollTo({top:$('#msgs').scrollHeight,behavior:'smooth'});
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\n/g,'<br>');
const loadChats=()=>{try{return JSON.parse(localStorage.getItem(KEY))||[]}catch(e){return[]}};
const saveChats=l=>{try{localStorage.setItem(KEY,JSON.stringify(l.slice(0,40)))}catch(e){}};
let dur=0,hist=[],busy=false,cur=null;
function reveal(t){const parts=md(t).split(/(<[^>]+>)/),words=p=>(p.match(/\S+/g)||[]).length,total=parts.reduce((a,p)=>a+(p[0]=='<'?0:words(p)),0),step=Math.min(26,2600/Math.max(total,1));let n=0;dur=Math.round(total*step);
return parts.map(p=>p[0]=='<'?p:p.replace(/\S+/g,w=>`<span class="w" style="animation-delay:${Math.round(n++*step)}ms">${w}</span>`)).join('')}
function addMsg(role,html){const m=document.createElement('div');m.className='msg '+role;m.innerHTML=(role=='bot'?LOGO:'')+`<div class="bub">${html}</div>`;$('#msgs').appendChild(m);bottom();return m}
function persist(){const l=loadChats().filter(c=>c.id!=cur.id);cur.updated=Date.now();l.unshift(cur);saveChats(l)}
function clearDom(){cur=null;hist=[];$$('#msgs .msg').forEach(n=>n.remove());$('#empty').classList.remove('gone')}
function showView(v){const h=v=='history';$('#hp').classList.toggle('gone',!h);$('#bk').classList.toggle('gone',!h);$('#bl').classList.toggle('gone',h);$('#cf').classList.toggle('gone',h);
$('#bttl').textContent=h?'Chat history':'StockSense Guide';$('#bsub').textContent=h?'Saved in this browser':'Ask how any page or field works';if(h)renderHistory()}
function newChat(){clearDom();showView('chat');setTimeout(()=>$('#cq').focus(),50)}
function renderHistory(){const l=loadChats();$('#hp').innerHTML=l.length?l.map(c=>`<div class="hi2"><button class="pill" data-c="${c.id}" type="button"><b>${esc(c.title)}</b><small>${new Date(c.updated).toLocaleString([],{dateStyle:'medium',timeStyle:'short'})}</small></button><button class="del" data-d="${c.id}" aria-label="Delete chat" title="Delete chat" type="button">&times;</button></div>`).join('')+'<button class="lnk" id="ca" type="button">Clear all history</button>':'<p class="dim">No saved chats yet. Your conversations are saved in this browser.</p>'}
async function send(t){if(busy)return;busy=true;showView('chat');$('#empty').classList.add('gone');addMsg('user',esc(t));
const b=addMsg('bot','<div class="typing"><i></i><i></i><i></i><span>Looking it up</span></div>').querySelector('.bub');
try{const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:t,history:hist})});if(!r.ok)throw 0;const a=await r.json();
b.innerHTML=reveal(a.answer);if(!cur)cur={id:Date.now(),title:t.slice(0,60),messages:[],updated:0};cur.messages.push({role:'user',content:t},{role:'assistant',content:a.answer});persist();hist=cur.messages.slice(-8)}
catch(e){b.innerHTML='I could not reach the server. Check that it is running, then ask again.'}
busy=false;bottom();setTimeout(bottom,dur+500)}
$('#hp').addEventListener('click',e=>{const c=e.target.closest('[data-c]'),d=e.target.closest('[data-d]');
if(c){const chat=loadChats().find(x=>x.id==c.dataset.c);if(chat){clearDom();$('#empty').classList.add('gone');cur=chat;hist=chat.messages.slice(-8);
chat.messages.forEach(m=>addMsg(m.role=='user'?'user':'bot',m.role=='user'?esc(m.content):md(m.content)));showView('chat')}}
if(d){const id=d.dataset.d;saveChats(loadChats().filter(x=>x.id!=id));if(cur&&cur.id==id)clearDom();renderHistory()}
if(e.target.id=='ca'&&confirm('Delete all saved chats?')){saveChats([]);clearDom();renderHistory()}});
$('#nc').onclick=newChat;$('#bk').onclick=()=>showView('chat');$('#hb').onclick=()=>showView($('#hp').classList.contains('gone')?'history':'chat');
$('#msgs').addEventListener('click',e=>{const q=e.target.closest('#qs .pill');if(q)send(q.textContent)});
$('#cf').onsubmit=e=>{e.preventDefault();const t=$('#cq').value.trim();if(t){$('#cq').value='';send(t)}};
const toggle=o=>{const open=o??$('#bot').classList.contains('closed');$('#bot').classList.toggle('closed',!open);$('#fab').classList.toggle('open',open);$('#tip').classList.add('gone');if(open)setTimeout(()=>$('#cq').focus(),350)};
$('#fab').onclick=()=>toggle();$('#x').onclick=()=>toggle(false);$('#tip').onclick=()=>toggle(true);setTimeout(()=>$('#tip').classList.add('gone'),15000);
document.addEventListener('keydown',e=>{if(e.key=='Escape'){if(!$('#hp').classList.contains('gone'))showView('chat');else toggle(false)}});
$('#bl').innerHTML=LOGO;$('#cf .send').innerHTML=ARROW;
fetch('/api/reference').then(r=>r.json()).then(r=>ref=r).catch(()=>{}).finally(route);
