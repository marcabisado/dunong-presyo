/* Commute Mo: saved places (Home, Work, your own) and recent trips. Made by Dunong (https://dunong.org).
   Everything is kept on this phone (localStorage) and never leaves it, unless you choose to sign in with Google:
   then the same list is synced through presyo-api.dunong.org so it shows on your other phones and computers.
   Google's sign-in script is only loaded when you tap "Sign in". */
(function(){
const P=window.Py||{t:a=>a};const t=(tl,en)=>P.t(tl,en);
const C=window.CommuteMo,box=document.getElementById('c-saved');
if(!C||!box)return;
const $=id=>document.getElementById('c-'+id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const API=(P.api||'https://presyo-api.dunong.org').replace(/\/$/,'');
const KEY='cm.saved',SKEY='cm.sync',MAXP=60,MAXR=30,SHOWR=5,TOMB=90*864e5;
const ICON={home:'🏠',work:'💼',other:'⭐'};
const LBL={home:()=>t('Bahay','Home'),work:()=>t('Trabaho','Work')};
const store={get(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}},set(k,v){try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let S=store.get(KEY)||{places:[],recent:[]};if(!Array.isArray(S.places))S.places=[];if(!Array.isArray(S.recent))S.recent=[];
let sync=store.get(SKEY);   /* {session, name, email, pic} once signed in */
let target='',editing=false,allRecent=false,last=null,clientId=null;

const live=a=>a.filter(x=>!x.del);
const places=()=>live(S.places);
const place=k=>places().find(p=>p.k===k);
const others=()=>places().filter(p=>p.k==='other').sort((a,b)=>a.name.localeCompare(b.name));
const recent=()=>live(S.recent).sort((a,b)=>b.u-a.u);
const rid=()=>Math.random().toString(36).slice(2,10)+Date.now().toString(36);
const short=n=>String(n).replace(/^📍\s*/,'').split(/ \(|, (?=[A-Z])/)[0];
// deletions stay as markers (so a sync doesn't bring the item back); old ones drop off
function tidy(){const cut=Date.now()-TOMB;
 const cap=(a,m)=>{const l=a.filter(x=>!x.del).sort((x,y)=>y.u-x.u).slice(0,m);return[...l,...a.filter(x=>x.del&&x.u>cut)]};
 S.places=cap(S.places,MAXP);S.recent=cap(S.recent,MAXR)}
function changed(){tidy();store.set(KEY,S);draw();push()}

// ---------- which box a saved place goes into ----------
const tgt=()=>target||($('from').value.trim()&&$('to').value.trim()!==$('from').value.trim()?'to':'from');
for(const k of['from','to'])$(k).addEventListener('focus',()=>{target=k;drawTarget()});
function drawTarget(){box.querySelectorAll('[data-tg]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tg===tgt())))}
function usePlace(p){const k=tgt();C.setEnd(k,p.q,p.name);target=k==='from'?'to':'';drawTarget();
 if($('from').value.trim()&&$('to').value.trim())C.go();else $(k==='from'?'to':'from').focus()}

// ---------- every trip that is planned becomes a recent trip ----------
document.addEventListener('commute:trip',e=>{const d=e.detail;if(!d||d.auto)return;last=d;
 const id=(d.f+'|'+d.t).toLowerCase().slice(0,80),now=Date.now();
 S.recent=S.recent.filter(x=>x.id!==id);S.recent.push({id,u:now,f:d.f,t:d.t,fn:short(d.fn),tn:short(d.tn)});changed()});

// ---------- drawing ----------
function draw(){
 const pl=places(),rc=recent(),h=place('home'),w=place('work');
 const chip=(p,k)=>p?`<span class="cm-sv-c"><button type="button" class="cm-sv-p" data-use="${esc(p.id)}" title="${esc(p.q.startsWith('@')?p.name:p.q)}">${ICON[p.k]} ${esc(p.k==='other'?p.name:LBL[p.k]())}</button>${editing?`<button type="button" class="cm-sv-x" data-delp="${esc(p.id)}" aria-label="${t('Burahin','Delete')} ${esc(p.name)}">×</button>`:''}</span>`
  :`<button type="button" class="cm-sv-p cm-sv-empty" data-add="${k}">${ICON[k]} ${LBL[k]()} <small>+</small></button>`;
 const rshow=allRecent?rc:rc.slice(0,SHOWR);
 box.innerHTML=`<div class="cm-sv-row"><span class="cm-sv-h">${t('Naka-save','Saved')}</span>
  <span class="cm-sv-tg" role="group" aria-label="${t('Saan ilalagay ang lugar','Which box the place goes in')}">${t('Ilagay sa','Put in')}: <button type="button" data-tg="from"><b class="cm-pin from">A</b></button><button type="button" data-tg="to"><b class="cm-pin to">B</b></button></span></div>
 <div class="cm-sv-list">${chip(h,'home')}${chip(w,'work')}${others().map(p=>chip(p)).join('')}
  <button type="button" class="cm-sv-p cm-sv-add" data-add="">☆ ${t('I-save ang lugar','Save a place')}</button>
  ${pl.length||rc.length?`<button type="button" class="cm-sv-ed" data-edit aria-pressed="${editing}">${editing?t('Tapos na','Done'):t('Ayusin','Edit')}</button>`:''}</div>
 ${rc.length?`<div class="cm-sv-row"><span class="cm-sv-h">${t('Kamakailan','Recent trips')}</span>${editing?`<button type="button" class="cm-sv-ed" data-clear>${t('Burahin lahat','Clear all')}</button>`:''}</div>
 <ul class="cm-sv-rec">${rshow.map(r=>`<li><button type="button" class="cm-sv-r" data-trip="${esc(r.id)}"><span>${esc(r.fn)}</span><i aria-hidden="true">→</i><span>${esc(r.tn)}</span></button>${editing?`<button type="button" class="cm-sv-x" data-delr="${esc(r.id)}" aria-label="${t('Burahin','Delete')}">×</button>`:''}</li>`).join('')}</ul>
 ${rc.length>SHOWR?`<button type="button" class="cm-sv-ed" data-more>${allRecent?t('Mas kaunti','Show fewer'):t('Ipakita lahat','Show all')} (${rc.length})</button>`:''}`:''}
 <p class="cm-sv-sync">${sync&&sync.session?`${t('Naka-sync sa Google account','Synced to Google account')} <b>${esc(sync.email||sync.name||'')}</b>. <button type="button" class="cm-sv-link" data-out>${t('Mag-sign out','Sign out')}</button> · <button type="button" class="cm-sv-link" data-del>${t('Burahin ang naka-sync','Delete synced data')}</button>`
  :`${t('Nasa phone na ito lang naka-save.','Saved on this phone only.')}${clientId?` <button type="button" class="cm-sv-link" data-in>${t('Mag-sign in sa Google para magamit sa ibang phone o computer','Sign in with Google to use them on your other phones or computers')}</button>`:''}`}</p>`;
 drawTarget();
 // the box sits folded in one line that counts what is inside
 const sum=document.getElementById('c-svsum');
 if(sum)sum.textContent=`${t('Naka-save','Saved')} (${pl.length}) · ${t('Kamakailan','Recent')} (${rc.length})`;
}
box.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
 if(d.tg){target=d.tg;drawTarget();return}
 if(d.use){const p=places().find(p=>p.id===d.use);if(p)usePlace(p);return}
 if(d.add!=null){openSave(d.add);return}
 if(d.edit!=null){editing=!editing;draw();return}
 if(d.more!=null){allRecent=!allRecent;draw();return}
 if(d.trip){const r=recent().find(r=>r.id===d.trip);if(r){C.setEnd('from',r.f,r.fn);C.setEnd('to',r.t,r.tn);C.go();document.getElementById('h-cm-r').scrollIntoView({behavior:'smooth',block:'start'})}return}
 const kill=(a,id)=>{const x=a.find(x=>x.id===id);if(x){for(const k of Object.keys(x))if(k!=='id')delete x[k];x.del=1;x.u=Date.now()}};
 if(d.delp){kill(S.places,d.delp);changed();return}
 if(d.delr){kill(S.recent,d.delr);changed();return}
 if(d.clear!=null){if(confirm(t('Burahin lahat ng kamakailang biyahe?','Clear all recent trips?'))){live(S.recent).forEach(r=>kill(S.recent,r.id));changed()}return}
 if(d.in!=null){signIn();return}
 if(d.out!=null){signOut(false);return}
 if(d.del!=null){if(confirm(t('Burahin ang naka-save na listahan sa server at mag-sign out? Mananatili ang listahan sa phone na ito.','Delete your synced list from the server and sign out? The list stays on this phone.')))signOut(true);return}
});

// ---------- saving a place ----------
const dlg=document.createElement('dialog');dlg.className='cm-sv-dlg';document.body.appendChild(dlg);
function openSave(kind){
 const cur=C.current(),opts=[];
 for(const k of['from','to'])if(cur[k]&&!opts.some(o=>o.q===cur[k].q))opts.push({...cur[k],end:k});
 if(!opts.length){dlg.innerHTML=`<form method="dialog"><h3>${t('I-save ang lugar','Save a place')}</h3><p>${t('Hanapin muna ang ruta, o mag-pin sa mapa, tapos pindutin ulit ito.','First find a route or drop a pin on the map, then tap this again.')}</p><p class="cm-sv-btns"><button class="btn" value="x">OK</button></p></form>`;dlg.showModal();return}
 const pre=opts.find(o=>o.end===tgt())||opts[opts.length-1];
 dlg.innerHTML=`<form method="dialog"><h3>${t('I-save ang lugar','Save a place')}</h3>
  <fieldset><legend>${t('Aling lugar','Which place')}</legend>${opts.map((o,i)=>`<label class="cm-sv-opt"><input type="radio" name="q" value="${i}"${o===pre?' checked':''}> <b class="cm-pin ${o.end}">${o.end==='from'?'A':'B'}</b> ${esc(short(o.name))}</label>`).join('')}</fieldset>
  <fieldset><legend>${t('I-save bilang','Save as')}</legend>
   <label class="cm-sv-opt"><input type="radio" name="k" value="home"${kind==='home'?' checked':''}> 🏠 ${LBL.home()}</label>
   <label class="cm-sv-opt"><input type="radio" name="k" value="work"${kind==='work'?' checked':''}> 💼 ${LBL.work()}</label>
   <label class="cm-sv-opt"><input type="radio" name="k" value="other"${kind!=='home'&&kind!=='work'?' checked':''}> ⭐ ${t('Iba pa, pangalan:','Other, name:')}</label>
   <input class="in" name="n" maxlength="40" placeholder="${t('hal. Kina Lola, Eskwela','e.g. Grandma\'s, School')}"></fieldset>
  <p class="cm-sv-msg" role="alert"></p>
  <p class="cm-sv-btns"><button type="button" class="btn line" value="x" data-x>${t('Kanselahin','Cancel')}</button><button class="btn" value="ok">${t('I-save','Save')}</button></p></form>`;
 const f=dlg.querySelector('form'),nm=f.elements.n,msg=f.querySelector('.cm-sv-msg');
 const pickName=()=>{const o=opts[+f.elements.q.value];if(!nm.dataset.typed)nm.value=short(o.name).slice(0,40)};pickName();
 f.addEventListener('change',e=>{if(e.target.name==='q')pickName();if(e.target.name==='k'&&e.target.value==='other')nm.focus()});
 nm.addEventListener('input',()=>{nm.dataset.typed=1;f.querySelector('[name=k][value=other]').checked=true});
 f.querySelector('[data-x]').addEventListener('click',()=>dlg.close());
 f.addEventListener('submit',e=>{const o=opts[+f.elements.q.value],k=f.elements.k.value,n=nm.value.trim().slice(0,40);
  if(k==='other'&&!n){e.preventDefault();msg.textContent=t('Lagyan ng pangalan.','Give it a name.');nm.focus();return}
  const now=Date.now();
  if(k==='other'){const same=places().find(p=>p.k==='other'&&p.name.toLowerCase()===n.toLowerCase());
   if(same){same.q=o.q;same.u=now}else S.places.push({id:rid(),u:now,k,name:n,q:o.q})}
  else{const p=S.places.find(p=>p.id===k);const v={id:k,u:now,k,name:short(o.name).slice(0,60),q:o.q};if(p){for(const x of Object.keys(p))delete p[x];Object.assign(p,v)}else S.places.push(v)}
  changed()});
 dlg.showModal();
}

// ---------- optional Google sign-in and sync ----------
const api=(path,opt={})=>fetch(API+path,{method:opt.body?'POST':(opt.method||'GET'),headers:{'Content-Type':'application/json',...(sync&&sync.session?{Authorization:'Bearer '+sync.session}:{})},body:opt.body?JSON.stringify(opt.body):undefined});
let pushT=0,busy=false;
function push(now){clearTimeout(pushT);if(!sync||!sync.session)return;pushT=setTimeout(doPush,now?0:1500)}
async function doPush(){if(busy){push();return}busy=true;
 try{const r=await api('/api/me/saved',{body:{places:S.places,recent:S.recent}});
  if(r.status===401){sync=null;store.set(SKEY,null);draw();return}
  if(r.ok){const d=await r.json();S={places:d.places||[],recent:d.recent||[]};tidy();store.set(KEY,S);draw()}}
 catch(e){}finally{busy=false}}
async function config(){
 // Google does not allow its sign-in inside an app's web view, so the Play and App Store apps keep saved places on the phone only
 if(window.Capacitor&&Capacitor.isNativePlatform&&Capacitor.isNativePlatform()){clientId='';return}
 const c=store.get('cm.auth');if(c&&Date.now()-c.at<6*36e5){clientId=c.google||'';return}
 try{const r=await fetch(API+'/api/auth/config');if(r.ok){const d=await r.json();clientId=d.google||'';store.set('cm.auth',{google:clientId,at:Date.now()})}}catch(e){}
}
function gis(){return window.google&&google.accounts&&google.accounts.id?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=true;s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function signIn(){
 dlg.innerHTML=`<form method="dialog"><h3>${t('Mag-sign in sa Google','Sign in with Google')}</h3><p>${t('Para magamit ang mga naka-save na lugar at kamakailang biyahe sa ibang phone o computer. Ang listahan lang ang itatago namin, hindi ang email o pangalan mo.','So your saved places and recent trips show on your other phones and computers. We keep only the list, not your email or name.')} <a href="/pangako/#commute" target="_blank" rel="noopener">${t('Basahin ang pangako namin','Read our promise')}</a></p>
  <div id="c-gbtn" class="cm-sv-g">${t('Nilo-load…','Loading…')}</div><p class="cm-sv-msg" role="alert"></p><p class="cm-sv-btns"><button class="btn line" value="x">${t('Kanselahin','Cancel')}</button></p></form>`;
 dlg.showModal();const msg=dlg.querySelector('.cm-sv-msg'),g=dlg.querySelector('#c-gbtn');
 try{await gis();
  google.accounts.id.initialize({client_id:clientId,callback:r=>done(r.credential,msg),ux_mode:'popup',context:'signin',itp_support:true});
  g.textContent='';google.accounts.id.renderButton(g,{type:'standard',theme:'outline',size:'large',text:'signin_with',shape:'pill',locale:t('fil','en')});
 }catch(e){g.textContent='';msg.textContent=t('Hindi ma-load ang Google sign-in. Subukan ulit mamaya.','Could not load Google sign-in. Try again later.')}
}
async function done(cred,msg){
 msg.textContent=t('Sandali…','One moment…');
 let info={};try{const b=cred.split('.')[1].replace(/-/g,'+').replace(/_/g,'/');info=JSON.parse(decodeURIComponent(escape(atob(b))))}catch(e){}
 try{const r=await fetch(API+'/api/auth/google',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({credential:cred})});
  const d=await r.json().catch(()=>({}));
  if(!r.ok||!d.session){msg.textContent=d.error||t('Hindi natuloy ang sign-in. Subukan ulit.','Sign-in did not go through. Try again.');return}
  sync={session:d.session,name:info.name||'',email:info.email||''};store.set(SKEY,sync);dlg.close();draw();push(true);
 }catch(e){msg.textContent=t('Walang koneksyon. Subukan ulit.','No connection. Try again.')}
}
async function signOut(wipe){
 try{await api(wipe?'/api/me/delete':'/api/auth/logout',{body:{}})}catch(e){}
 try{window.google&&google.accounts&&google.accounts.id.disableAutoSelect()}catch(e){}
 sync=null;store.set(SKEY,null);draw();
}

document.addEventListener('presyo:lang',draw);
window.addEventListener('storage',e=>{if(e.key===KEY){S=store.get(KEY)||S;draw()}if(e.key===SKEY){sync=store.get(SKEY);draw()}});
box.hidden=false;{const d=document.getElementById('c-svd');if(d)d.hidden=false}draw();
config().then(()=>{draw();if(sync&&sync.session)push(true)});
})();
