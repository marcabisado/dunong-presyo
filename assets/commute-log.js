/* Commute Mo: "Mga biyahe ko", a log of the trips you actually took. Made by Dunong (https://dunong.org).
   A trip is written down when you tap "Simulan ang biyahe" (trip mode, assets/commute-trip.js) and is marked finished
   when trip mode reaches the end, or at once when you tap "Itala ang biyaheng ito" on a route. Everything stays on this phone (localStorage key cm.log): no account, nothing is sent
   anywhere, and it is not part of the Google sync that saved places use. Fares and minutes are the planner's estimates
   for that trip, not what was really paid.

   Ride count (opt-in, off until the person says yes): with "Ibahagi ang bilang ng sakay" on, each trip written down here
   also sends the Worker the list of rides in it and nothing else, e.g. ["bus|48|Pacita Complex–Plaza Lawton"], so we
   learn which routes people really use (POST /api/ride-count in worker/worker.js). Not sent: where the trip started or
   ended, the time, the fare, any name, account or phone id. The choice is kept in localStorage cm.count ('1' yes, '0' no);
   the question is asked once, after the first trip is written down, and the switch stays in this box. */
(function(){
const P=window.Py||{t:a=>a,lang:'tl'};const t=(tl,en)=>P.t(tl,en);
const box=document.getElementById('c-log'),det=document.getElementById('c-logd'),sum=document.getElementById('c-logsum');
if(!box||!det)return;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY='cm.log',MAX=300,SHOW=8;
let L=[];try{L=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
if(!Array.isArray(L))L=[];
let all=false,editing=false;
const CK='cm.count',API=(window.PRESYO&&window.PRESYO.api)||'';
const share=()=>{try{return localStorage.getItem(CK)}catch(e){return '0'}};   // '1' yes, '0' no, null not asked yet
const setShare=v=>{try{localStorage.setItem(CK,v)}catch(e){}};
function count(keys){
 if(share()!=='1'||!API||!keys||!keys.length)return;
 try{fetch(API+'/api/ride-count',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({rides:keys.slice(0,8)}),keepalive:true,credentials:'omit'}).catch(()=>{})}catch(e){}
}
// the rides of the first trip wait here while the question is on screen, and go only if the answer is yes
let held=null;
const save=()=>{L=L.sort((a,b)=>b.d-a.d).slice(0,MAX);try{localStorage.setItem(KEY,JSON.stringify(L))}catch(e){}};
const mins=m=>{m=Math.round(m);const h=Math.floor(m/60),r=m%60;return h?h+t(' oras',' hr')+(r?' '+r+' min':''):r+' min'};
const peso=n=>'₱'+Math.round(n).toLocaleString('en-PH');
const when=d=>{const x=new Date(d),loc=P.lang==='en'?'en-PH':'fil-PH';
 try{return x.toLocaleDateString(loc,{month:'short',day:'numeric'})+', '+x.toLocaleTimeString(loc,{hour:'numeric',minute:'2-digit'})}catch(e){return x.toDateString()}};

// ---------- trip mode tells us when a trip starts and when it reaches the end ----------
document.addEventListener('commute:tripmode',e=>{const d=e.detail;if(!d||!d.id)return;
 let x=L.find(r=>r.id===d.id);
 if(d.kind==='start'&&!x){L.push({id:d.id,d:Date.now(),a:d.a,b:d.b,min:d.min,fare:d.fare,rides:d.rides||[],link:d.link||'',done:0});save();
  if(share()===null)held=d.keys||[];else count(d.keys);draw()}
 else if(d.kind==='done'&&x&&!x.done){x.done=Date.now();save();draw()}
 // "Itala ang biyaheng ito": a trip taken without trip mode. A second tap on the same trip within 10 minutes adds nothing.
 else if(d.kind==='log'){const now=Date.now();
  if(L.some(r=>r.a===d.a&&r.b===d.b&&Math.round(r.fare)===Math.round(d.fare)&&now-r.d<6e5))return;
  L.push({id:d.id+'m'+now.toString(36),d:now,a:d.a,b:d.b,min:d.min,fare:d.fare,rides:d.rides||[],link:d.link||'',done:now});save();
  if(share()===null){held=d.keys||[];det.open=true}else count(d.keys);draw()}});

function draw(){
 const n=L.length;
 if(sum)sum.textContent=t('Mga biyahe ko','My trips')+(n?' ('+n+')':'');
 det.hidden=false;
 if(!n){box.innerHTML=`<p class="cm-log-note">${t('Wala pang biyahe rito. Kapag pinindot mo ang "Simulan ang biyahe" o "Itala ang biyaheng ito" sa isang ruta, itatala iyon dito: saan ka galing, saan pumunta, anong sinakyan at magkano ang tantiyang pamasahe.','No trips here yet. When you tap "Start trip" or "Log this trip" on a route, it is written down here: where you came from, where you went, what you rode and the estimated fare.')} ${t('Nasa phone na ito lang; walang account at walang ipinapadala.','It stays on this phone only; no account, and nothing is sent.')}</p>`;return}
 const now=new Date(),mon=L.filter(r=>{const x=new Date(r.d);return x.getFullYear()===now.getFullYear()&&x.getMonth()===now.getMonth()});
 const tot=a=>({n:a.length,fare:a.reduce((s,r)=>s+(r.fare||0),0),min:a.reduce((s,r)=>s+(r.min||0),0)});
 const line=(lbl,o)=>`<li><span>${lbl}</span><b>${o.n} ${t('biyahe',o.n===1?'trip':'trips')}</b><b>${peso(o.fare)}</b><b>${mins(o.min)}</b></li>`;
 const rows=all?L:L.slice(0,SHOW);
 const what=t('Ipapadala lang kung anong ruta ang sinakyan (hal. "Bus 48"), para malaman namin kung aling ruta ang madalas gamitin. Hindi kasama ang pinanggalingan, pupuntahan, oras, pamasahe, pangalan o phone mo.','Only which routes were ridden is sent (e.g. "Bus 48"), so we learn which routes people use most. Not sent: where you started or went, the time, the fare, your name or your phone.');
 const ask=API&&share()===null?`<div class="cm-log-ask" role="group" aria-label="${t('Ibahagi ang bilang ng sakay','Share ride counts')}"><b>${t('Tulungan kaming pagandahin ang Commute Mo?','Help us improve Commute Mo?')}</b><p>${what}</p>
  <div class="cm-log-act"><button type="button" class="btn sm" data-cnt="1">${t('Oo, ibahagi ang bilang','Yes, share the counts')}</button><button type="button" class="cm-sv-ed" data-cnt="0">${t('Huwag','No thanks')}</button></div></div>`:'';
 const sw=API&&share()!==null?`<label class="cm-log-sw"><input type="checkbox" data-cnt-sw ${share()==='1'?'checked':''}> <span><b>${t('Ibahagi ang bilang ng sakay','Share ride counts')}</b><br>${what}</span></label>`:'';
 box.innerHTML=ask+`<ul class="cm-log-tot">${line(t('Ngayong buwan','This month'),tot(mon))}${n>mon.length?line(t('Lahat','All'),tot(L)):''}</ul>
 <ul class="cm-log-list">${rows.map(r=>{
  const rides=(r.rides||[]).map(x=>esc(P.lang==='en'?x.en:x.tl)).join(' › ');
  const body=`<span class="cm-log-w">${esc(when(r.d))}${r.done?'':` · <i>${t('hindi tinapos','not finished')}</i>`}</span><span class="cm-log-ab">${esc(r.a)} <i aria-hidden="true">→</i> ${esc(r.b)}</span><span class="cm-log-r">${rides?rides+' · ':''}${peso(r.fare||0)} · ${mins(r.min||0)}</span>`;
  return `<li>${r.link?`<a class="cm-log-e" href="${esc(r.link)}" title="${t('Hanapin ulit ang rutang ito','Plan this trip again')}">${body}</a>`:`<span class="cm-log-e">${body}</span>`}${editing?`<button type="button" class="cm-sv-x" data-del="${esc(r.id)}" aria-label="${t('Burahin ang biyaheng ito','Delete this trip')}">×</button>`:''}</li>`}).join('')}</ul>
 <div class="cm-log-act">${n>SHOW?`<button type="button" class="cm-sv-ed" data-more>${all?t('Mas kaunti','Show fewer'):t('Ipakita lahat','Show all')} (${n})</button>`:''}
  <button type="button" class="cm-sv-ed" data-edit aria-pressed="${editing}">${editing?t('Tapos na','Done'):t('Ayusin','Edit')}</button>
  ${editing?`<button type="button" class="cm-sv-ed" data-clear>${t('Burahin lahat','Clear all')}</button>`:''}</div>${sw}
 <p class="cm-log-note">${t('Tantiya ng planner ang pamasahe at oras, hindi ang aktuwal na ibinayad. Ang listahang ito ay nasa phone na ito lang at walang account.','Fares and times are the planner\'s estimates, not what was actually paid. This list stays on this phone only, with no account.')} ${share()==='1'?t('Bilang ng sakay lang ang ibinabahagi mo.','You share ride counts only.'):t('Walang ipinapadala.','Nothing is sent.')}</p>`;
}
box.addEventListener('change',e=>{const c=e.target.closest('[data-cnt-sw]');if(c){setShare(c.checked?'1':'0');draw()}});
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
 if(b.dataset.cnt){setShare(b.dataset.cnt);if(b.dataset.cnt==='1')count(held);held=null;draw();return}
 if('more' in b.dataset){all=!all;draw()}
 else if('edit' in b.dataset){editing=!editing;draw()}
 else if(b.dataset.del){L=L.filter(r=>String(r.id)!==b.dataset.del);save();draw()}
 else if('clear' in b.dataset){if(confirm(t('Burahin ang lahat ng naitalang biyahe?','Delete all logged trips?'))){L=[];editing=false;save();draw()}}});
document.addEventListener('presyo:lang',draw);
// another tab of the app changed the log
window.addEventListener('storage',e=>{if(e.key===KEY){try{L=JSON.parse(e.newValue||'[]')||[]}catch(x){L=[]}draw()}});
draw();
})();
