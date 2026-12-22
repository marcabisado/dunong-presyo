/* Commute Mo: "Mga biyahe ko", a log of the trips you actually took. Made by Dunong (https://dunong.org).
   A trip is written down when you tap "Simulan ang biyahe" (trip mode, assets/commute-trip.js) and is marked finished
   when trip mode reaches the end, or at once when you tap "Itala ang biyaheng ito" on a route. Everything stays on this phone (localStorage key cm.log): no account, nothing is sent
   anywhere, and it is not part of the Google sync that saved places use. Fares and minutes are the planner's estimates
   for that trip, not what was really paid. */
(function(){
const P=window.Py||{t:a=>a,lang:'tl'};const t=(tl,en)=>P.t(tl,en);
const box=document.getElementById('c-log'),det=document.getElementById('c-logd'),sum=document.getElementById('c-logsum');
if(!box||!det)return;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY='cm.log',MAX=300,SHOW=8;
let L=[];try{L=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
if(!Array.isArray(L))L=[];
let all=false,editing=false;
const save=()=>{L=L.sort((a,b)=>b.d-a.d).slice(0,MAX);try{localStorage.setItem(KEY,JSON.stringify(L))}catch(e){}};
const mins=m=>{m=Math.round(m);const h=Math.floor(m/60),r=m%60;return h?h+t(' oras',' hr')+(r?' '+r+' min':''):r+' min'};
const peso=n=>'₱'+Math.round(n).toLocaleString('en-PH');
const when=d=>{const x=new Date(d),loc=P.lang==='en'?'en-PH':'fil-PH';
 try{return x.toLocaleDateString(loc,{month:'short',day:'numeric'})+', '+x.toLocaleTimeString(loc,{hour:'numeric',minute:'2-digit'})}catch(e){return x.toDateString()}};

// ---------- trip mode tells us when a trip starts and when it reaches the end ----------
document.addEventListener('commute:tripmode',e=>{const d=e.detail;if(!d||!d.id)return;
 let x=L.find(r=>r.id===d.id);
 if(d.kind==='start'&&!x){L.push({id:d.id,d:Date.now(),a:d.a,b:d.b,min:d.min,fare:d.fare,rides:d.rides||[],link:d.link||'',done:0});save();draw()}
 else if(d.kind==='done'&&x&&!x.done){x.done=Date.now();save();draw()}
 // "Itala ang biyaheng ito": a trip taken without trip mode. A second tap on the same trip within 10 minutes adds nothing.
 else if(d.kind==='log'){const now=Date.now();
  if(L.some(r=>r.a===d.a&&r.b===d.b&&Math.round(r.fare)===Math.round(d.fare)&&now-r.d<6e5))return;
  L.push({id:d.id+'m'+now.toString(36),d:now,a:d.a,b:d.b,min:d.min,fare:d.fare,rides:d.rides||[],link:d.link||'',done:now});save();draw()}});

function draw(){
 const n=L.length;
 if(sum)sum.textContent=t('Mga biyahe ko','My trips')+(n?' ('+n+')':'');
 det.hidden=false;
 if(!n){box.innerHTML=`<p class="cm-log-note">${t('Wala pang biyahe rito. Kapag pinindot mo ang "Simulan ang biyahe" o "Itala ang biyaheng ito" sa isang ruta, itatala iyon dito: saan ka galing, saan pumunta, anong sinakyan at magkano ang tantiyang pamasahe.','No trips here yet. When you tap "Start trip" or "Log this trip" on a route, it is written down here: where you came from, where you went, what you rode and the estimated fare.')} ${t('Nasa phone na ito lang; walang account at walang ipinapadala.','It stays on this phone only; no account, and nothing is sent.')}</p>`;return}
 const now=new Date(),mon=L.filter(r=>{const x=new Date(r.d);return x.getFullYear()===now.getFullYear()&&x.getMonth()===now.getMonth()});
 const tot=a=>({n:a.length,fare:a.reduce((s,r)=>s+(r.fare||0),0),min:a.reduce((s,r)=>s+(r.min||0),0)});
 const line=(lbl,o)=>`<li><span>${lbl}</span><b>${o.n} ${t('biyahe',o.n===1?'trip':'trips')}</b><b>${peso(o.fare)}</b><b>${mins(o.min)}</b></li>`;
 const rows=all?L:L.slice(0,SHOW);
 box.innerHTML=`<ul class="cm-log-tot">${line(t('Ngayong buwan','This month'),tot(mon))}${n>mon.length?line(t('Lahat','All'),tot(L)):''}</ul>
 <ul class="cm-log-list">${rows.map(r=>{
  const rides=(r.rides||[]).map(x=>esc(P.lang==='en'?x.en:x.tl)).join(' › ');
  const body=`<span class="cm-log-w">${esc(when(r.d))}${r.done?'':` · <i>${t('hindi tinapos','not finished')}</i>`}</span><span class="cm-log-ab">${esc(r.a)} <i aria-hidden="true">→</i> ${esc(r.b)}</span><span class="cm-log-r">${rides?rides+' · ':''}${peso(r.fare||0)} · ${mins(r.min||0)}</span>`;
  return `<li>${r.link?`<a class="cm-log-e" href="${esc(r.link)}" title="${t('Hanapin ulit ang rutang ito','Plan this trip again')}">${body}</a>`:`<span class="cm-log-e">${body}</span>`}${editing?`<button type="button" class="cm-sv-x" data-del="${esc(r.id)}" aria-label="${t('Burahin ang biyaheng ito','Delete this trip')}">×</button>`:''}</li>`}).join('')}</ul>
 <div class="cm-log-act">${n>SHOW?`<button type="button" class="cm-sv-ed" data-more>${all?t('Mas kaunti','Show fewer'):t('Ipakita lahat','Show all')} (${n})</button>`:''}
  <button type="button" class="cm-sv-ed" data-edit aria-pressed="${editing}">${editing?t('Tapos na','Done'):t('Ayusin','Edit')}</button>
  ${editing?`<button type="button" class="cm-sv-ed" data-clear>${t('Burahin lahat','Clear all')}</button>`:''}</div>
 <p class="cm-log-note">${t('Tantiya ng planner ang pamasahe at oras, hindi ang aktuwal na ibinayad. Nasa phone na ito lang; walang account at walang ipinapadala.','Fares and times are the planner\'s estimates, not what was actually paid. It stays on this phone only; no account, and nothing is sent.')}</p>`;
}
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if('more' in b.dataset){all=!all;draw()}
 else if('edit' in b.dataset){editing=!editing;draw()}
 else if(b.dataset.del){L=L.filter(r=>String(r.id)!==b.dataset.del);save();draw()}
 else if('clear' in b.dataset){if(confirm(t('Burahin ang lahat ng naitalang biyahe?','Delete all logged trips?'))){L=[];editing=false;save();draw()}}});
document.addEventListener('presyo:lang',draw);
// another tab of the app changed the log
window.addEventListener('storage',e=>{if(e.key===KEY){try{L=JSON.parse(e.newValue||'[]')||[]}catch(x){L=[]}draw()}});
draw();
})();
