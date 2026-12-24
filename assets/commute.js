/* Commute Mo: commute routes, fares and travel times. Made by Dunong (https://dunong.org).
   Routes: OpenStreetMap (ODbL) plus the DOTC 2015 jeepney GTFS as a fallback. Not a DOTr or LTFRB app.
   Runs entirely in the browser over /data/commute/*.json (rebuild those with tools/commute/osm.py). */
(function(){
const P=window.Py||{t:a=>a,lang:'tl'};const t=(tl,en)=>P.t(tl,en);
const $=id=>document.getElementById('c-'+id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// ---------- Rail and Carousel (coordinates approximate; f = track length factor) ----------
const LINES={
 L1:{name:'LRT-1',mode:'l1',f:1.03,st:[['Fernando Poe Jr. (Roosevelt)',14.6575,121.0211],['Balintawak',14.6574,121.0040],['Monumento',14.6543,120.9837],['5th Avenue',14.6444,120.9835],['R. Papa',14.6360,120.9822],['Abad Santos',14.6306,120.9815],['Blumentritt',14.6227,120.9829],['Tayuman',14.6167,120.9827],['Bambang',14.6112,120.9824],['Doroteo Jose',14.6054,120.9820],['Carriedo',14.5992,120.9813],['Central Terminal',14.5928,120.9817],['United Nations',14.5826,120.9846],['Pedro Gil',14.5765,120.9881],['Quirino',14.5703,120.9916],['Vito Cruz',14.5633,120.9948],['Gil Puyat',14.5543,120.9970],['Libertad',14.5477,120.9986],['EDSA',14.5386,121.0006],['Baclaran',14.5343,120.9983],['Redemptorist-Aseana',14.5297,120.9930],['MIA Road',14.5185,120.9930],['PITX',14.5097,120.9915],['Ninoy Aquino Avenue',14.4993,120.9941],['Dr. Santos',14.4855,120.9895]]},
 L2:{name:'LRT-2',mode:'l2',f:1.10,st:[['Recto',14.6034,120.9834],['Legarda',14.6009,120.9926],['Pureza',14.6017,121.0051],['V. Mapa',14.6040,121.0170],['J. Ruiz',14.6106,121.0262],['Gilmore',14.6135,121.0343],['Betty Go-Belmonte',14.6186,121.0428],['Araneta Center-Cubao',14.6228,121.0526],['Anonas',14.6280,121.0648],['Katipunan',14.6311,121.0727],['Santolan',14.6221,121.0859],['Marikina-Pasig',14.6206,121.1003],['Antipolo',14.6249,121.1213]]},
 M3:{name:'MRT-3',mode:'m3',f:1.08,st:[['North Avenue',14.6522,121.0323],['Quezon Avenue',14.6427,121.0387],['GMA-Kamuning',14.6353,121.0433],['Araneta Center-Cubao',14.6195,121.0511],['Santolan-Annapolis',14.6078,121.0565],['Ortigas',14.5878,121.0567],['Shaw Boulevard',14.5813,121.0536],['Boni',14.5738,121.0482],['Guadalupe',14.5667,121.0455],['Buendia',14.5544,121.0345],['Ayala',14.5492,121.0279],['Magallanes',14.5420,121.0195],['Taft Avenue',14.5376,121.0014]]},
 // MMDA Pasig River Ferry, Escolta to Pinagbuhatan (stations from OpenStreetMap/Overture; Maybunga, on the Marikina River, left out).
 // Free. Monday to Saturday, about hourly, 7 AM to 5:30 PM from Escolta (MMDA timetable as reported in 2025).
 PRF:{name:'Pasig River Ferry',mode:'ferry',f:1.15,st:[['Escolta',14.59644,120.9775],['Lawton',14.59558,120.98146],['Quinta (Quiapo)',14.59664,120.98288],['PUP Sta. Mesa',14.5961,121.01083],['Santa Ana',14.58268,121.01202],['Lambingan',14.58736,121.0184],['Valenzuela (Makati)',14.57391,121.02572],['Hulo',14.56802,121.0337],['Guadalupe',14.56797,121.04791],['San Joaquin',14.5546,121.07385],['Kalawaan',14.55317,121.08212],['Pinagbuhatan',14.536,121.10219]]},
 CR:{name:'EDSA Carousel',mode:'bus',f:1.15,st:[['Monumento',14.6566,120.9845],['Bagong Barrio',14.6574,120.9963],['Balintawak',14.6578,121.0024],['Roosevelt',14.6575,121.0205],['North Avenue',14.6545,121.0305],['Quezon Avenue',14.6422,121.0386],['Nepa Q-Mart',14.6265,121.0479],['Main Avenue',14.6125,121.0548],['Santolan',14.6078,121.0567],['Ortigas',14.5878,121.0573],['Guadalupe',14.5671,121.0453],['Buendia',14.5544,121.0350],['One Ayala',14.5494,121.0283],['Tramo',14.5383,121.0070],['Taft Avenue',14.5374,120.9998],['Roxas Boulevard',14.5378,120.9935],['SM Mall of Asia',14.5357,120.9851],['DFA',14.5302,120.9880],['Ayala Malls Manila Bay',14.5199,120.9890],['PITX',14.5099,120.9925]]}
};
// Landmarks. Third flag: tricycles are the usual first or last ride there (our guess).
const PLACES=[
['SM North EDSA',14.6566,121.0297],['Trinoma',14.6531,121.0330],['Quezon City Hall',14.6510,121.0495],['UP Diliman',14.6537,121.0687],['Ateneo (Katipunan)',14.6397,121.0779],
['Cubao (Gateway Mall)',14.6206,121.0530],['Eastwood City',14.6096,121.0799],['Greenhills Shopping Center',14.6019,121.0494],['San Juan City Hall',14.6038,121.0296],
['Quiapo Church',14.5986,120.9838],['Divisoria (168 Mall)',14.6020,120.9725],['UST (España)',14.6096,120.9894],['Intramuros',14.5915,120.9734],['Rizal Park (Luneta)',14.5831,120.9794],
['Manila City Hall',14.5896,120.9817],['Philippine General Hospital',14.5778,120.9857],['Malate Church',14.5714,120.9902],['SM Mall of Asia',14.5352,120.9822],['Baclaran Church',14.5291,120.9964],
['NAIA Terminal 3',14.5207,121.0189],['NAIA Terminal 1',14.5086,121.0039],['Makati (Greenbelt)',14.5524,121.0213],['BGC High Street',14.5507,121.0509],['Ortigas (SM Megamall)',14.5851,121.0566],
['Shangri-La Plaza',14.5815,121.0540],['Mandaluyong City Hall',14.5772,121.0336],['Pasig Kapitolyo',14.5687,121.0607,1],['Pasig City Hall',14.5605,121.0784,1],['Pateros',14.5444,121.0682,1],
['Taguig City Hall',14.5281,121.0741,1],['Marikina Riverbanks',14.6326,121.0835,1],['Marikina Bayan',14.6311,121.0967,1],['Antipolo Cathedral',14.5866,121.1763,1],['Batasan (Commonwealth)',14.6918,121.0950,1],
['Novaliches Bayan',14.7225,121.0398,1],['SM Fairview',14.7339,121.0571,1],['Monumento (Caloocan)',14.6545,120.9840],['Valenzuela City Hall',14.7001,120.9832,1],['Malabon City Hall',14.6626,120.9567,1],
['Navotas City Hall',14.6667,120.9417,1],['Las Piñas City Hall',14.4476,120.9935,1],['Alabang Town Center',14.4235,121.0306,1]];

// Town and city centers in Bulacan, Pampanga, Cavite and Laguna (OpenStreetMap place nodes, Dec 2026). Tricycles are usual there.
const PROV_PLACES=[['Alaminos, Laguna',14.065,121.2464,1],['Alfonso, Cavite',14.138,120.8554,1],['Amadeo, Cavite',14.1699,120.9218,1],['Angat, Bulacan',14.9278,121.0291,1],['Angeles City, Pampanga',15.145,120.5887,1],['Apalit, Pampanga',14.9499,120.7588,1],['Arayat, Pampanga',15.1505,120.7727,1],['Bacolor, Pampanga',14.9966,120.6514,1],['Bacoor City, Cavite',14.4593,120.9402,1],['Balagtas, Bulacan',14.8178,120.9064,1],['Baliwag City, Bulacan',14.9542,120.9009,1],['Bay, Laguna',14.181,121.2848,1],['Biñan City, Laguna',14.3388,121.0842,1],['Bocaue, Bulacan',14.7954,120.9254,1],['Bulakan, Bulacan',14.7947,120.8793,1],['Bustos, Bulacan',14.9535,120.9188,1],['Cabuyao City, Laguna',14.2801,121.1235,1],['Calamba City, Laguna',14.206,121.1556,1],['Calauan, Laguna',14.1454,121.315,1],['Calumpit, Bulacan',14.9152,120.7662,1],['Candaba, Pampanga',15.0924,120.8273,1],['Carmona City, Cavite',14.3135,121.0574,1],['Cavinti, Laguna',14.2454,121.507,1],['Cavite City, Cavite',14.4821,120.9089,1],['Clark International Airport, Pampanga',15.1859,120.56,1],['Dasmariñas City, Cavite',14.3271,120.9371,1],['Dau Bus Terminal, Mabalacat, Pampanga',15.1798,120.5884,1],['Doña Remedios Trinidad, Bulacan',14.9706,121.0648,1],['Famy, Laguna',14.4354,121.4492,1],['Floridablanca, Pampanga',14.9746,120.5277,1],['General Emilio Aguinaldo, Cavite',14.1843,120.7964,1],['General Mariano Alvarez, Cavite',14.2955,121.0071,1],['General Trias City, Cavite',14.3861,120.8803,1],['Guagua, Pampanga',14.9654,120.6336,1],['Guiguinto, Bulacan',14.8282,120.8786,1],['Hagonoy, Bulacan',14.8355,120.7335,1],['Imus City, Cavite',14.429,120.9366,1],['Indang, Cavite',14.1958,120.8785,1],['Kalayaan, Laguna',14.3276,121.4799,1],['Kawit, Cavite',14.4443,120.9035,1],['Liliw, Laguna',14.1303,121.4358,1],['Los Baños, Laguna',14.1791,121.2218,1],['Lubao, Pampanga',14.9378,120.6005,1],['Luisiana, Laguna',14.185,121.51,1],['Lumban, Laguna',14.2975,121.4591,1],['Mabalacat City, Pampanga',15.2251,120.5734,1],['Mabitac, Laguna',14.4259,121.4294,1],['Macabebe, Pampanga',14.9082,120.715,1],['Magalang, Pampanga',15.2141,120.6616,1],['Magallanes, Cavite',14.1875,120.7573,1],['Magdalena, Laguna',14.1996,121.4293,1],['Majayjay, Laguna',14.1456,121.4725,1],['Malolos City, Bulacan',14.8438,120.8114,1],['Maragondon, Cavite',14.2741,120.7349,1],['Marilao, Bulacan',14.7576,120.9485,1],['Masantol, Pampanga',14.8929,120.7053,1],['Mendez, Cavite',14.1301,120.9051,1],['Mexico, Pampanga',15.0644,120.7205,1],['Meycauayan City, Bulacan',14.7345,120.9572,1],['Minalin, Pampanga',14.9675,120.6831,1],['Nagcarlan, Laguna',14.1332,121.4153,1],['Naic, Cavite',14.3192,120.7643,1],['Norzagaray, Bulacan',14.9056,121.0423,1],['Noveleta, Cavite',14.4278,120.8808,1],['Obando, Bulacan',14.7099,120.9365,1],['Paete, Laguna',14.3641,121.4816,1],['Pagsanjan, Laguna',14.2729,121.4558,1],['Pakil, Laguna',14.3808,121.4786,1],['Pandi, Bulacan',14.8654,120.9572,1],['Pangil, Laguna',14.4029,121.4678,1],['Paombong, Bulacan',14.8364,120.7875,1],['Pila, Laguna',14.2347,121.3641,1],['Plaridel, Bulacan',14.8863,120.8599,1],['Porac, Pampanga',15.0726,120.543,1],['Pulilan, Bulacan',14.9023,120.8488,1],['Rizal, Laguna',14.11,121.3934,1],['Rosario, Cavite',14.4167,120.8553,1],['SM City Clark, Pampanga',15.1676,120.5806,1],['San Fernando City, Pampanga',15.0278,120.6934,1],['San Ildefonso, Bulacan',15.0781,120.9398,1],['San Jose del Monte City, Bulacan',14.8102,121.0474,1],['San Luis, Pampanga',15.0387,120.7898,1],['San Miguel, Bulacan',15.1405,120.9771,1],['San Pablo City, Laguna',14.0701,121.3256,1],['San Pedro City, Laguna',14.3639,121.0568,1],['San Rafael, Bulacan',14.9581,120.9637,1],['San Simon, Pampanga',14.9955,120.7792,1],['Santa Ana, Pampanga',15.0947,120.766,1],['Santa Cruz, Laguna',14.2818,121.4149,1],['Santa Maria, Bulacan',14.8188,120.9607,1],['Santa Maria, Laguna',14.47,121.423,1],['Santa Rita, Pampanga',15.0001,120.6173,1],['Santa Rosa City, Laguna',14.3141,121.1123,1],['Santo Tomas, Pampanga',14.9888,120.709,1],['Sasmuan, Pampanga',14.9362,120.6227,1],['Silang, Cavite',14.2234,120.9743,1],['Siniloan, Laguna',14.4215,121.4444,1],['Tagaytay City, Cavite',14.0993,120.9392,1],['Tanza, Cavite',14.4007,120.8573,1],['Ternate, Cavite',14.2862,120.716,1],['Trece Martires City, Cavite',14.2822,120.8684,1],['UP Los Baños, Laguna',14.1675,121.2434,1],['Victoria, Laguna',14.227,121.3281,1]];

// ---------- Fares ----------
const q4=x=>Math.round(x*4)/4, peso=x=>'₱'+(Number.isInteger(x)?x:x.toFixed(2));
const FARE={
 jeep:(km,o)=>{const t=o.jeep==='mod'?[17,2.40]:[14,2];const f=t[0]+Math.max(0,Math.ceil(km-4))*t[1];return q4(o.disc?f*.8:f)},
 tri:(km,o)=>{const f=20+Math.max(0,Math.ceil(km-1))*5;return q4(o.disc?f*.8:f)},
 bus:(km,o)=>{const f=18+Math.max(0,Math.ceil(km-5))*2.98;return Math.round(o.disc?f*.8:f)},
 // Trains. beep = stored value card, sjt = single journey ticket
 l1:(km,o)=>{const b=Math.round(16.25+1.47*km),f=o.ticket==='sjt'?Math.max(20,Math.ceil(b/5)*5):b;return o.disc?Math.ceil(f/2):f},
 l2:(km,o)=>o.ticket==='sjt'?Math.ceil(Math.max(15,Math.round(13.29+1.21*km))/2):Math.max(14,Math.round(11.79+1.21*km))/2,
 m3:(km,o,n=1)=>[13,13,13,16,16,20,20,20,24,24,24,28,28][Math.min(12,n)]/2|0,
 uv:(km,o)=>{const f=Math.max(4,km)*2.60;return Math.round(o.disc?f*.8:f)},
 prov:(km,o)=>{const f=12.25+Math.max(0,Math.ceil(km-5))*2.45;return Math.round(o.disc?f*.8:f)},
 p2p:(km,o)=>{const f=13.5+Math.max(0,Math.ceil(km-5))*2.70;return Math.round(o.disc?f*.8:f)},
 ferry:()=>0,  // the Pasig River Ferry is free
 walk:()=>0
};

// The fares table is written into the page by tools/apps.py so search engines can read it.

// ---------- Geometry ----------
const rad=Math.PI/180;
const hav=(a,b)=>{const dl=(b.lat-a.lat)*rad,dn=(b.lng-a.lng)*rad,x=Math.sin(dl/2)**2+Math.cos(a.lat*rad)*Math.cos(b.lat*rad)*Math.sin(dn/2)**2;return 12742*Math.asin(Math.sqrt(x))};
// Average door-to-door speeds in km/h by traffic level (our estimates, not official)
// jeepR/busR/uvR: jeeps, city buses and UVs on routes that run mostly outside Metro Manila, on open provincial roads.
// Checked against Google Maps (Dec 2026): provincial buses that Google times at 40-50 km/h, where our city jeep speed gave twice the time.
// p2pX: a P2P bus that runs mostly on the Skyway or SLEX (the 'fast' list in extra-routes.json). Google times Alabang Town Center to
// Market Market at 30 min in the evening rush and to Greenhills at 37 min; the city P2P speeds gave about twice that.
const SPEED={
 light:{walk:4.5,jeep:20,tri:22,bus:24,cr:28,uv:30,p2p:45,p2pX:50,prov:60,l1:32,l2:32,m3:30,jeepR:32,busR:36,uvR:45,ferry:14},
 mod:  {walk:4.5,jeep:14,tri:18,bus:18,cr:24,uv:22,p2p:35,p2pX:42,prov:48,l1:32,l2:32,m3:30,jeepR:25,busR:28,uvR:36,ferry:14},
 heavy:{walk:4.5,jeep:8, tri:12,bus:10,cr:20,uv:12,p2p:18,p2pX:32,prov:28,l1:30,l2:30,m3:26,jeepR:15,busR:16,uvR:22,ferry:14}};
// the ferry leaves about hourly, so the average wait is half an hour
const WAIT={walk:0,jeep:6,tri:4,bus:8,cr:5,uv:8,p2p:15,p2pX:15,prov:20,l1:5,l2:5,m3:6,jeepR:8,busR:10,uvR:10,ferry:30},XWAIT={light:-1,mod:0,heavy:5};
// On an expressway a city bus, UV or P2P does not crawl with city traffic. xkm is the part of a ride that runs on one (the hops
// listed by tools/commute/xseg.py), timed at XSPD when that is faster. Google Maps times Bocaue to TriNoma, 23 km mostly on
// NLEX, at 37 minutes non-stop; our city bus speed gave 1 h 30 min. The three speeds are ours, set to fit that.
const XSPD={light:70,mod:60,heavy:40},XMODE=new Set(['bus','busR','uv','uvR','p2p','jeep','jeepR']);
const mins=(sm,km,tr='mod',xkm=0)=>{if(sm==='walk')return km/4.5*60;
 const v=SPEED[tr][sm],x=xkm>0&&XMODE.has(sm)&&XSPD[tr]>v?Math.min(xkm,km):0;
 return ((km-x)/v+x/XSPD[tr])*60+WAIT[sm]+(sm==='tri'||sm==='ferry'?0:XWAIT[tr])};
// ---------- Clock (Philippine time; minutes on a wall clock with no time zone, so the day of week and hour read directly) ----------
const nowWall=()=>Math.floor((Date.now()+8*3600e3)/60000);
const wallDate=m=>new Date(m*60000),hourOf=m=>{const d=wallDate(m);return d.getUTCHours()+d.getUTCMinutes()/60},weekend=m=>wallDate(m).getUTCDay()%6===0;
const fmtClock=m=>{const d=wallDate(Math.round(m)),h=d.getUTCHours(),mi=d.getUTCMinutes();return (h%12||12)+':'+String(mi).padStart(2,'0')+(h<12?' AM':' PM')};
// Traffic by time of day: heavy on weekday rush hours, light late at night (our estimate, not live traffic)
function trafficAt(m){const h=hourOf(m);if(h<5||h>=22)return'light';if(!weekend(m)&&((h>=6&&h<9.5)||(h>=16.5&&h<20)))return'heavy';return'mod'}
// Fewer jeeps and buses run from 11 PM to 4 AM, so the wait doubles then (our estimate)
const lateNight=m=>{const h=hourOf(m);return h>=23||h<4};
// Train hours (regular days, LRTA/LRMC/MRT-3 schedules as published Dec 2026). first = first train from either end;
// last = last train leaving the first station of the line as listed above ('f') or the last station ('r'). [weekday, weekend]
const HOURS={
 L1:{first:[4.5,5],f:[22.75,21.75],r:[22.5,21.5]},
 L2:{first:[5,5],f:[21.5,21.5],r:[21,21]},
 M3:{first:[4.5,4.5],rfirst:[5+5/60,5+5/60],f:[22.5,21.5],r:[23+9/60,22+9/60]},
 // Pasig River Ferry: no Sunday trips; last boat 5:30 PM from Escolta, about 4 PM from Pinagbuhatan
 PRF:{first:[7,7],f:[17.5,17.5],r:[16,16],noSun:1}};
// A bus with a timetable (R.sch: days it runs, 0 = Sunday, and departures in minutes after midnight). The next departure you can
// catch when you reach its stop at wall time m, as a wall time; null when there is none left that day. Sources disagree by up
// to 15 minutes on these times, so you have to be at the stop LEAD minutes before the listed departure (our choice).
const LEAD=15;
const dayNames=d=>{const n=[['Linggo','Sunday'],['Lunes','Monday'],['Martes','Tuesday'],['Miyerkoles','Wednesday'],['Huwebes','Thursday'],['Biyernes','Friday'],['Sabado','Saturday']].map(x=>t(x[0],x[1]));
 if(d.length===7)return t('araw-araw','every day');
 const run=d.every((x,i)=>!i||x===d[i-1]+1);return run&&d.length>2?n[d[0]]+t(' hanggang ',' to ')+n[d.at(-1)]:d.map(x=>n[x]).join(', ')};
// (sch can be a list, one entry for each group of days. An entry with no t has no published departures: h is its first and last trip, when known)
const schOn=(sch,m)=>[].concat(sch).find(x=>x.d.includes(wallDate(m).getUTCDay()))||null;
// a fixed P2P fare we could not confirm may be older than the 15% increase of 2026
const estT=R=>R.charge?t('Tantiya ang pamasahe sa P2P; puwedeng hanggang 15% na mas mataas','P2P fare estimated; it can be up to 15% higher'):t('Tantiya ang pamasahe sa P2P','P2P fare estimated');
function nextDep(sch,m){
 // today's next one, or one that leaves up to 3 hours into the next day (NAIA to Clark at midnight)
 const now=((m%1440)+1440)%1440;for(const k of [0,1440]){const S=schOn(sch,m+k);if(!S||!S.t)continue;
  const x=S.t.find(x=>x+k>=now+LEAD);if(x!=null&&(!k||x<=180))return m-now+k+x}
 return null;
}
// Is this train running when you board at stop index b of route R at wall time m?
function trainRuns(R,b,m){
 const H=HOURS[R.line];if(!H)return true;
 if(H.noSun&&wallDate(m).getUTCDay()===0)return false;
 const fw=R.s[0]===LINES[R.line].ids[0],we=weekend(m)?1:0,ride=R.cum[b]/SPEED.mod[R.mode];
 let h=hourOf(m);if(h<3)h+=24;
 const first=(!fw&&H.rfirst?H.rfirst:H.first)[we]+ride,last=H[fw?'f':'r'][we]+ride;
 return h>=first&&h<=last;
}
const TRL=()=>({light:t('Light na trapiko','Light traffic'),mod:t('Katamtamang trapiko','Moderate traffic'),heavy:t('Mabigat na trapiko','Heavy traffic')});

// ---------- Network (filled after the route file loads) ----------
const stops=[],routes=[],byStop=[],foot=[];let grid=new Map(),places=[];
const cell=(lat,lng)=>Math.floor(lat/0.005)+':'+Math.floor(lng/0.005);
const near=(p,km)=>{const out=[],r=Math.ceil(km/0.55),a=Math.floor(p.lat/0.005),b=Math.floor(p.lng/0.005);
 for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j++)for(const s of grid.get((a+i)+':'+(b+j))||[]){const d=hav(p,stops[s]);if(d<=km)out.push([s,d])}
 return out.sort((x,y)=>x[1]-y[1])};
const gridAdd=i=>{const s=stops[i],c=cell(s.lat,s.lng);if(!grid.has(c))grid.set(c,[]);grid.get(c).push(i)};
// extra minutes for rides whose path we estimated (Lugar.ph plans, LTFRB/LGU route lists) or traced by GPS
const SRC_PEN={lugar:2,parasol:1,lgu:2,rider:1};
const kmOf=L=>new Map((L||[]).map(([r,f,h])=>[r,[f,h]]));   // route number -> hk (see addRoute)
function addRoute(name,mode,ids,line,f,x={}){
 // hk: [factor for the other hops, [[hop, km], ...]] (tools/commute/realkm.py): hops over 3 km have the length of their real road
 const hk=x.hk&&new Map(x.hk[1]);if(hk)f=x.hk[0];
 const cum=[0];for(let i=1;i<ids.length;i++)cum[i]=cum[i-1]+(hk&&hk.get(i-1)||hav(stops[ids[i-1]],stops[ids[i]])*f);
 const r=routes.length;routes.push({name,mode,s:ids,cum,line,pen:0,...x});
 // xs: [hop, percent on an expressway] (tools/commute/xseg.py) -> xc: expressway km up to each stop, like cum
 if(x.xs&&x.xs.length){const part=new Map(x.xs),xc=[0];for(let i=1;i<ids.length;i++)xc[i]=xc[i-1]+(cum[i]-cum[i-1])*(part.get(i-1)||0)/100;routes[r].xc=xc}
 delete routes[r].xs;delete routes[r].hk;
 // a jeep, city bus or UV whose stops are mostly outside Metro Manila runs at provincial road speeds (smR)
 if(!line&&(mode==='jeep'||mode==='bus'||mode==='uv'))routes[r].rural=ids.filter(i=>!inMM(stops[i])).length>=ids.length*0.75;
 ids.forEach((s,i)=>byStop[s].push([r,i]));
}
// A stop named after an expressway itself ("South Luzon Expressway, Taguig City"), not a street crossing it: nobody boards there
const XN=/^(North Luzon|South Luzon|Subic-Clark-Tarlac|Tarlac-Pangasinan-La Union|Manila-Cavite|Cavite-Laguna|NAIA) Expressway,|^Skyway,|^(NLEX|SLEX|SCTEX|TPLEX|CALAX|CAVITEX|NAIAX|Skyway)$/i;
// ---------- Landmarks: stops are named after the best-known building beside them ----------
// Most stops here are points taken every 350 m along a route and named after the nearest stop of the 2015 route list,
// usually a street corner ("Shaw Blvd / Acacia Ln Intersection"). People know buildings better than side streets, so a stop
// is shown by the landmark beside it, and the street becomes the small second line. Landmarks are the OpenStreetMap places
// already loaded for search (data/commute/places.json), sorted into kinds by their names, plus the train stations.
// [kind, how far (km) the landmark still names a stop, pattern]. A lower kind wins when two are about as near.
const LMC=[
 [5,0.09,/barangay hall|bulwagang pambarangay|brgy\.? hall/i],
 [1,0.2,/terminal|bus stop|bus station|bus ?port|PITX|P2P/i],
 [2,0.25,/\bSM\b|\bmall\b|robinsons|starmall|waltermart|puregold|glorietta|greenbelt|trinoma|market! market|shangri-la plaza|gateway|farmers plaza|festival|town cent|shopping|supermarket|hypermarket|savemore|landers|\bS&R\b|ever gotesco|isetann|tutuban|lucky chinatown|ayala (malls|center|triangle)|u\.?p\.? town|\bplaza (fair|pacita)/i],
 [3,0.2,/hospital|medical cent|medical city|universit|pamantasan|unibersidad|polytechnic|\bcollege\b|colegio/i],
 [4,0.13,/city hall|municipal hall|munisipyo|capitol|\bmarket\b|palengke|cathedral|basilica|shrine|parish|simbahan|\bschool\b|academy|hotel|stadium|coliseum|arena|sementeryo|cemetery/i],
 [5,0.08,/church|iglesia|chapel|mosque/i]];
// names that say nothing by themselves, and tricycle terminals (there is one on every corner)
const LMX=/tricycle|\btoda\b|trike|pedicab|^((jeepney|uv express|transport|bus|van|fx|puj) )?(terminal|station)s?$|^uv express( terminal)?$|^(church|chapel|market|tiangge|school|hospital|mall|parish|supermarket)$/i;
const marks=new Map();
function addMark(name,lat,lng,kind,reach){
 if(kind==null){if(name.length<4||LMX.test(name))return;const c=LMC.find(c=>c[2].test(name));if(!c)return;kind=c[0];reach=c[1]}
 const k=cell(lat,lng),m={name,lat,lng,kind,reach};if(!marks.has(k))marks.set(k,[]);marks.get(k).push(m);return m;
}
// the landmark that names a point, and how far it is (km); null when nothing known is close enough
// ok (optional) picks which landmarks count: whereP asks for the bus stop and for the building beside it separately
function markNear(p,ok){
 const a=Math.floor(p.lat/0.005),b=Math.floor(p.lng/0.005);let best=null,bs=9;
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(const m of marks.get((a+i)+':'+(b+j))||[]){if(ok&&!ok(m))continue;const d=hav(p,m);if(d>m.reach)continue;
  const sc=d/m.reach+Math.max(0,m.kind-1)*0.12;if(sc<bs){bs=sc;best=[m,d]}}
 return best;
}
// Stops we name by hand: the big boarding points people call by one name. [Tagalog, English, lat, lng, radius km, x]
// x marks a bus stop on an expressway where city buses and UV Express do stop (elsewhere nobody boards on an expressway,
// except beside a bus stop mapped in OpenStreetMap: see busStops below).
// Bicutan: city buses on SLEX stop at the Bicutan interchange, and the footbridge leads to SM City Bicutan (Sakay.ph, checked Dec 2026).
const HUBS=[
 ['Bicutan bus stop sa SLEX (tapat ng SM City Bicutan)','Bicutan bus stop on SLEX (beside SM City Bicutan)',14.4871,121.0449,0.3,1],
 ['Magallanes bus stop (MRT-3 Magallanes, San Lorenzo Place)','Magallanes bus stop (MRT-3 Magallanes, San Lorenzo Place)',14.5418,121.0188,0.22,0],
 ['One Ayala Terminal (MRT-3 Ayala)','One Ayala Terminal (MRT-3 Ayala)',14.5503,121.0282,0.15,0],
 ['Starmall EDSA-Shaw (MRT-3 Shaw Boulevard)','Starmall EDSA-Shaw (MRT-3 Shaw Boulevard)',14.5820,121.0537,0.2,0]];
// ---------- Real bus stops (data/commute/bus-stops.json, built by tools/commute/busstops.py from OpenStreetMap) ----------
// 1. A stop beside a mapped bus stop is named after it (within BS_REACH km; it ranks like a terminal, ahead of other landmarks
//    about as near). Terminals from the same file are sorted into kinds by their names, like the places above.
//    When a landmark is beside the stop too, both are shown, the bus stop first: "Presidents Avenue (malapit sa SM BF
//    Parañaque)". See whereP.
// 2. A mapped bus stop on a stretch we treat as an expressway proves that buses do stop there, so the route points beside it
//    can be boarded by city buses and jeeps, the way the Bicutan stop is (xs; 2 here, 1 for a stop named by hand). Not by
//    UV Express: its franchise is terminal to terminal (LTFRB MC 2005-023; MC 2009-019 allows pick-ups only within 2 km of
//    a route's ends), and nobody has checked these stops the way Bicutan was. This covers real expressway stops
//    (Sucat, Alabang) and also service roads and Osmeña Highway, whose points carry the 2015 name "South Luzon Expressway".
//    Only points of a route that passes within BS_SIDE km of the bus stop count, and only those within BS_ALONG km, since
//    route points are 350 m apart. Routes on the stop's own road pass within 9 m of it and routes on the carriageway
//    beside it at 12 m or more, so 10 m keeps a stop on the service road from opening the expressway next to it.
const BS_REACH=0.1,BS_ALONG=0.2,BS_SIDE=0.01;
// distance (km) from p to the straight line between two stops
function segD(p,a,b){
 const cx=Math.cos(p.lat*Math.PI/180)*111.195,ax=(a.lng-p.lng)*cx,ay=(a.lat-p.lat)*111.195,vx=(b.lng-a.lng)*cx,vy=(b.lat-a.lat)*111.195;
 const L=vx*vx+vy*vy,u=L?Math.max(0,Math.min(1,-(ax*vx+ay*vy)/L)):0;return Math.hypot(ax+vx*u,ay+vy*u);
}
function busStops(bs){
 if(!bs)return;
 for(const [name,lat,lng,term] of bs.stops){
  if(name.length<3||LMX.test(name))continue;
  if(term){const c=LMC.find(c=>c[2].test(name));addMark(name,lat,lng,c?c[0]:1,c?c[1]:0.15);continue}
  const m=addMark(name,lat,lng,1,BS_REACH);m.bs=1;
  for(const [i,d] of near(m,BS_ALONG)){const S=stops[i];if(!(S.xn||S.xw||S.xs)||S.term||S.line||S.hub)continue;
   const by=byStop[i].some(([r,k])=>{const R=routes[r];return !R.line&&(k>0&&segD(m,stops[R.s[k-1]],S)<=BS_SIDE||k<R.s.length-1&&segD(m,S,stops[R.s[k+1]])<=BS_SIDE)});
   if(!by)continue;S.xn=false;S.xs=2;if(!S.lm||d<S.lm[1])S.lm=[m,d]}
 }
}
function build(data,osm,lm,ex,bs){
 const clean=n=>[...new Set(n.replace(/\s+/g,' ').split(/\s*,\s*/).filter(x=>x&&x!=='Manila'))].join(', ');
 for(const [name,lat,lng] of data.stops){const n=clean(name);stops.push({name:n,lat,lng,xn:XN.test(n)});byStop.push([])}
 const o0=stops.length;
 for(const [lat,lng,name,term] of osm.stops){stops.push({name:name||'',lat,lng,term:!!term,xn:!term&&XN.test(name||'')});byStop.push([])}
 // routes Google Maps showed that the OSM build lacks (tools/commute/extra.py)
 const e0=stops.length;
 if(ex)for(const [lat,lng,name,term] of ex.stops){stops.push({name:name||'',lat,lng,term:!!term,xn:!term&&XN.test(name||'')});byStop.push([])}
 if(ex&&ex.xway)for(const i of ex.xway)stops[o0+i].xw=1;
 for(const [k,L] of Object.entries(LINES)){
  L.ids=L.st.map(([n,lat,lng])=>{stops.push({name:n,lat,lng,line:k});byStop.push([]);return stops.length-1});
 }
 stops.forEach((s,i)=>gridAdd(i));
 for(const h of HUBS)for(const [i] of near({lat:h[2],lng:h[3]},h[4])){const s=stops[i];if(s.line||s.hub)continue;s.hub=h;if(h[5]){s.xn=false;s.xs=1}}
 if(lm)for(const [n,,lat,lng] of lm.places)addMark(n,lat,lng);
 for(const [k,L] of Object.entries(LINES))for(const [n,lat,lng] of L.st)addMark(k==='CR'?'EDSA Carousel '+n:k==='PRF'?n+' ferry station':L.name+' '+n+' station',lat,lng,0,0.12);
 for(const [name,ids] of data.routes)addRoute(name,'jeep',ids,null,1.08,{src:'2015',pen:4});
 // tools/commute/extra.py lists broken OSM routes to drop and one-way ones to also ride in reverse
 const drop=new Set(ex&&ex.drop||[]),rev=new Set(ex&&ex.rev||[]),fastP=new Set(ex&&ex.fast||[]),sched=ex&&ex.sched||{},fareO=ex&&ex.fare_osm||{},fareE=new Set(ex&&ex.fare_est||[]);   // fareE: fixed fares we could not confirm, shown as estimates   // fastP: expressway P2P buses; sched: timetables (see nextDep)
 const hops=L=>{const m=new Map();for(const [r,k,pc] of L||[]){if(!m.has(r))m.set(r,[]);m.get(r).push([k,pc])}return m},xo=hops(ex&&ex.xseg_osm),xe=hops(ex&&ex.xseg),ko=kmOf(ex&&ex.km_osm),ke=kmOf(ex&&ex.km);
 osm.routes.forEach(([name,ref,mode,jt,free,f,ids,charge],ri)=>{if(drop.has(name))return;
  // a timetable or a fixed fare that tools/commute/extra.py gives an OpenStreetMap route (by its name, and its first stop)
  const xs=xo.get(ri),sch=sched[name]&&sched[name][osm.stops[ids[0]][2]]||null,x={ref,jt,free,charge:charge||fareO[name]||null,est:fareE.has(name),src:'osm',sch,pen:mode==='prov'||mode==='p2p'?3:0,lh:mode==='prov'||mode==='p2p',xs,hk:ko.get(ri)},g=ids.map(i=>i+o0);
  addRoute(name,mode,g,null,f,x);if(rev.has(name))addRoute(name,mode,g.slice().reverse(),null,f,{...x,back:1,xs:xs&&xs.map(([k,pc])=>[ids.length-2-k,pc]),hk:x.hk&&[x.hk[0],x.hk[1].map(([k,d])=>[ids.length-2-k,d])]})});
 if(ex)ex.routes.forEach(([name,ref,mode,jt,free,f,ids,charge,src],ri)=>addRoute(name,mode,ids.map(i=>i+e0),null,f,{ref,jt,free,charge,src,est:fareE.has(name),xs:xe.get(ri),hk:ke.get(ri),xp:fastP.has(name),sch:sched[name]&&sched[name][ex.stops[ids[0]][2]]||null,pen:(mode==='prov'||mode==='p2p'?3:0)+(SRC_PEN[src]||0),lh:mode==='prov'||mode==='p2p'}));
 for(const [k,L] of Object.entries(LINES)){addRoute(L.name,L.mode,L.ids,k,L.f);addRoute(L.name,L.mode,[...L.ids].reverse(),k,L.f)}
 // a point with no name between two expressway points of its route is on the expressway too (nobody boards there)
 for(const R of routes){if(R.line)continue;for(let i=1;i<R.s.length-1;i++){const S=stops[R.s[i]];if(!S.name&&!S.term&&!S.xs&&!S.hub&&stops[R.s[i-1]].xn&&stops[R.s[i+1]].xn)S.xn2=1}}
 for(const S of stops)if(S.xn2)S.xn=true;
 busStops(bs);
 // footpaths: 400 m between any stops, 600 m between train/Carousel stops of different lines
 stops.forEach((s,i)=>{foot[i]=near(s,0.6).filter(([t,d])=>t!==i&&(d<=0.4||((s.line||stops[t].line)&&s.line!==stops[t].line))).map(([t,d])=>[t,d*1.3])});
 // searchable names
 const seen=new Set(),opts=[];
 const push=(label,p,name,tier)=>{if(!seen.has(label)){seen.add(label);opts.push(sInfo([label,p],name,tier))}};
 PLACES.forEach((p,i)=>push(p[0],{name:p[0],lat:p[1],lng:p[2],tri:!!p[3]},p[0],i/50));
 PROV_PLACES.forEach(p=>push(p[0],{name:p[0],lat:p[1],lng:p[2],tri:!!p[3]},p[0].split(',')[0],4));
 // landmarks and barangays from OpenStreetMap, labeled with their city or town
 if(lm)for(const [n,c,lat,lng,tri] of lm.places){const l=n+', '+c;push(l,{name:l,lat,lng,tri:!!tri},n,kindTier(n))}
 for(const [k,L] of Object.entries(LINES))if(k!=='CR')L.ids.forEach(i=>push(`${stops[i].name} (${L.name} station)`,{name:stops[i].name+' station',lat:stops[i].lat,lng:stops[i].lng},stops[i].name,k==='PRF'?10:4));
 const cnt={};stops.forEach(s=>{if(!s.line)cnt[s.name]=(cnt[s.name]||0)+1});
 stops.forEach(s=>{if(s.term)push(s.name+' (bus terminal)',{name:s.name,lat:s.lat,lng:s.lng},s.name,10)});
 stops.forEach(s=>{if(!s.line&&s.name&&!s.term&&cnt[s.name]<=2)push(s.name,{name:s.name,lat:s.lat,lng:s.lng,tri:/Antipolo|Bacoor|Dasmari|Montalban|San Mateo|Cainta|Taytay|Binangonan|Imus|Molino/.test(s.name)},s.name,20)});
 places=opts.sort((a,b)=>a[0].localeCompare(b[0]));
 allOpts=places.map(o=>`<option value="${esc(o[0])}">`).join('');$('places').innerHTML=allOpts;$('places').dataset.all='1';
}
// ---------- Regional route packs (tools/commute/packs.py): loaded when a trip starts or ends in, or crosses, their area ----------
let PACKS=[],TOWNS=[];const packP=new Map();

function addPack(P){
 const s0=stops.length;
 // xway: the pack's stops that sit on an expressway (tools/commute/packs_xway.py). A long-haul bus only passes them: no boarding
 // or getting off there, as in the core files.
 const X=new Set(P.xway||[]);
 P.stops.forEach(([lat,lng,name,term],i)=>{stops.push({name:name||'',lat,lng,term:!!term,xn:!term&&XN.test(name||''),...(X.has(i)?{xw:1}:{})});byStop.push([]);gridAdd(stops.length-1)});
 const xp=new Map();for(const [r,k,pc] of P.xseg||[]){if(!xp.has(r))xp.set(r,[]);xp.get(r).push([k,pc])}
 const kp=kmOf(P.km);
 P.routes.forEach(([name,ref,mode,jt,free,f,ids,charge,src],ri)=>{const lh=mode==='prov'||mode==='p2p';
  addRoute(name,mode,ids.map(i=>i+s0),null,f,{ref,jt,free,charge,src,xs:xp.get(ri),hk:kp.get(ri),pen:(lh?3:0)+(SRC_PEN[src]||0),lh})});
 // walking links (400 m) to and from the new stops
 for(let i=s0;i<stops.length;i++){foot[i]=[];for(const [t,d] of near(stops[i],0.4))if(t!==i){foot[i].push([t,d*1.3]);if(t<s0)foot[t].push([i,d*1.3])}}
}
function needPacks(A,B){
 const pad=.15,lo=[Math.min(A.lat,B.lat),Math.min(A.lng,B.lng)],hi=[Math.max(A.lat,B.lat),Math.max(A.lng,B.lng)];
 return PACKS.filter(k=>!(k.bbox[0]-pad>hi[0]||k.bbox[2]+pad<lo[0]||k.bbox[1]-pad>hi[1]||k.bbox[3]+pad<lo[1]));
}
function loadPacks(A,B){
 return Promise.all(needPacks(A,B).map(k=>{
  if(!packP.has(k.key))packP.set(k.key,fetch('/data/commute/packs/'+k.key+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(addPack).catch(()=>{packP.delete(k.key)}));
  return packP.get(k.key)}));
}
function addTowns(T){
 TOWNS=T.towns;const have=new Set(places.map(o=>o[0]));
 for(const [n,lat,lng] of TOWNS)if(!have.has(n))places.push(sInfo([n,{name:n,lat,lng,tri:true}],n.split(',')[0],4));
 places.sort((a,b)=>a[0].localeCompare(b[0]));
 allOpts=places.map(o=>`<option value="${esc(o[0])}">`).join('');$('places').innerHTML=allOpts;$('places').dataset.all='1';
}
// ---------- More places: about 300,000 stores, eateries, buildings, streets and more, loaded only as you type ----------
// tools/commute/search.py writes /data/commute/search/<region>/<first letters>.json (Overture Maps Places and OpenStreetMap)
const nk=s=>s.toLowerCase().replace(/[^a-z0-9ñ]+/g,'');
const sk=(k,n)=>[...(k+'__').slice(0,n)].map(c=>c>='a'&&c<='z'?c:'0').join('');
const XP={idx:null,got:new Map(),rows:[],by:new Map()};
XP.index=()=>XP.idx||(XP.idx=fetch('/data/commute/search/index.json').then(r=>r.json()).catch(()=>{XP.idx=null;return null}));
// loads the files a query needs; one letter is enough unless that letter is split into two-letter files
// when no place has all the words typed, the files for each later word are loaded too (see two() below)
XP.load=async q=>{await XP.load1(q);const f=fold(q).replace(JOIN,' '),ws=f.split(' ');if(ws.length<2||ws.length>8||nick(q)||fits(f).length)return;
 await Promise.all(ws.slice(1).map((w,i)=>XP.load1(ws.slice(i+1).join(' '))))};
XP.load1=async q=>{
 const k=nk(q);if(!k)return;const ix=await XP.index();if(!ix)return;
 const want=[];
 for(const [rg,files] of Object.entries(ix.regions)){const f=files.includes(sk(k,1))?sk(k,1):k.length>1&&files.includes(sk(k,2))?sk(k,2):null;if(f)want.push(rg+'/'+f)}
 await Promise.all(want.map(f=>{
  if(!XP.got.has(f))XP.got.set(f,fetch('/data/commute/search/'+f+'.json').then(r=>r.json()).then(rs=>{const tri=!f.startsWith('ncr/');
   for(const [n,ctx,ci,lat,lng,ty] of rs){const label=n+(ctx?', '+ctx:'')+', '+ix.cities[ci];if(XP.by.has(label))continue;const o=sInfo([label,{name:label,lat,lng,tri}],n,'mt'.includes(ty)?14:'eghlwk'.includes(ty)?18:ty==='r'?22:20);XP.by.set(label,o);XP.rows.push(o)}}).catch(()=>XP.got.delete(f)));
  return XP.got.get(f)}));
};
// ---------- Which place a typed name means ----------
// Short names people use (MOA, UST, BGC) and the place in the main list they mean, plus common names that are also something
// else (Antipolo is a street in Manila too). Add new ones here; tests/commute_search_test.py checks that every target exists.
const NICK={
 'SM Mall of Asia':'MOA,SM MOA','UST (España)':'UST,Santo Tomas','Philippine General Hospital':'PGH','UP Diliman':'UP,UPD',
 'Polytechnic University of the Philippines, Manila':'PUP','Far Eastern University, Manila':'FEU','De La Salle University Manila, Manila':'DLSU,La Salle,La Salle Taft',
 'Mapúa University, Manila':'Mapua','National University, Manila':'NU','Ateneo (Katipunan)':'ADMU','NAIA Terminal 3':'NAIA,airport,T3','NAIA Terminal 1':'T1',
 'Alabang Town Center':'ATC','Alabang (bus terminal)':'Alabang','SM Fairview':'Fairview','SM City Bicutan, Parañaque':'Bicutan','SM City Sucat, Parañaque':'Sucat',
 'Shaw Boulevard (MRT-3 station)':'Crossing,EDSA Crossing,EDSA Shaw,Shaw','Taft Avenue (MRT-3 station)':'EDSA Taft,Pasay Rotonda,Taft,Pasay','Ayala (MRT-3 station)':'Ayala,Ayala Avenue',
 'Ortigas (SM Megamall)':'Megamall,SM Megamall,Ortigas','SM North EDSA':'SM North,North EDSA','Quezon City Hall':'QC,QC Hall,Quezon City','Park & Ride Lawton, Manila':'Lawton','PITX (bus terminal)':'PITX','Rizal Park (Luneta)':'Luneta',
 'Antipolo Cathedral':'Antipolo','Pasig City Hall':'Pasig','Monumento (Caloocan)':'Caloocan','Marikina Bayan':'Marikina','Muntinlupa City Hall, Muntinlupa':'Muntinlupa',
 'Dasmariñas City, Cavite':'Dasma','San Jose del Monte City, Bulacan':'SJDM,San Jose del Monte','General Trias City, Cavite':'Gen Trias','SM City Clark, Pampanga':'Clark',
 'Robinsons Galleria, Quezon City':'Galleria,Rob Galleria','Market! Market!, Taguig':'Market Market','St. Luke\'s Medical Center Global City, Taguig':'St Lukes BGC','Santa Mesa, Manila':'Sta Mesa',
 'Bacoor City/Zapote (bus terminal)':'Zapote','Power Plant Mall, Makati':'Rockwell,Power Plant,Powerplant','Naga City, Camarines Sur':'Naga','Blumentritt (LRT-1 station)':'Blumentritt','Valenzuela City Hall':'Valenzuela',
 'Malolos City, Bulacan':'Bulacan','San Fernando City, Pampanga':'Pampanga','Calamba City, Laguna':'Laguna','Rodriguez, Rizal':'Montalban,Montalban Rizal','Sto. Tomas City, Batangas':'Santo Tomas Batangas','Muñoz Market, Quezon City':'Muñoz','General Santos City, South Cotabato':'GenSan,Gen San'};
// plain small letters: no accents or signs, and "SM City Marikina" is the same as "SM Marikina"
const fold=x=>x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f'’]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').replace(/^ ?sm city( |$)/,'sm ').trim(),sq=x=>x.replace(/ /g,'');
const NICKS=new Map();for(const [to,ns] of Object.entries(NICK))for(const n of ns.split(','))NICKS.set(fold(n),[n,to]);
// the place a short name stands for: "moa", or the suggestion "MOA (SM Mall of Asia)"
const nick=x=>{let n=NICKS.get(fold(x));if(!n){const m=x.match(/^([^(]+) \((.+)\)$/);n=m&&NICKS.get(fold(m[1]));if(!n||n[1].toLowerCase()!==m[2].toLowerCase())return null}
 return places.find(o=>o[0]===n[1])||null};
// How well known a landmark is by its kind (lower comes first): terminals, malls, hospitals, universities and city halls,
// then other landmarks and barangays, then barangay halls. "A - B Terminal" names a route between two places, not the place.
function kindTier(n){
 if(/barangay hall|bulwagang pambarangay|brgy/i.test(n))return 20;
 const c=LMC.find(c=>c[2].test(n)),big=c&&c[0]<4&&!/supermarket|puregold|savemore|hypermarket|college/i.test(n)||/^[^,]*(city|municipal) hall$/i.test(n);
 return(big?10:14)+(/ [-–] |\bto\b|bound for/i.test(n)?6:0);
}
// what the ranking needs: [name without its note in brackets, whole name, whole label, how well known + how far from Metro Manila]
const MNL={lat:14.6,lng:121.0};
function sInfo(o,name,tier){o.s=null;o.n=name;o.k=tier;o.w=tier+(inMM(o[1])?0:hav(o[1],MNL)<130?6:12);return o}
// "East Ave" is "East Avenue": where the words typed are looked for anywhere in a place's name and city, the long spellings of road words are read as the short ones
const ROADW={avenue:'ave',street:'st',boulevard:'blvd',road:'rd',extension:'ext',highway:'hway',hiway:'hway',hwy:'hway'},ROMAN={i:'1',ii:'2',iii:'3',iv:'4',v:'5',vi:'6',vii:'7',viii:'8',ix:'9',x:'10'},
 roadw=x=>x.replace(/\b(avenue|street|boulevard|road|extension|highway|hiway|hwy)\b/g,m=>ROADW[m]).replace(/\b(i{1,3}|iv|vi{0,3}|ix|x)\b/g,m=>ROMAN[m]);   // "Salinas 2" is barangay "Salinas II"
const sText=o=>o.s||(o.s=[fold(o.n.replace(/\s*\(.*$/,''))||fold(o.n),fold(o.n),roadw(fold(o[0]))]);
// how closely a place's name fits what was typed (lower is closer), or -1
function fit(o,q,qs,ws){
 const [b,n,l]=sText(o),bs=sq(b);
 if(bs===qs||b===q+' city'||ws.length>1&&l===ws.join(' '))return 0;   // the last: the whole label without its comma ("Parola Cainta")
 if(b.startsWith(q+' '))return 6;
 if(bs.startsWith(qs))return 10;
 if((' '+n+' ').includes(' '+q+' '))return 14;
 if((' '+n).includes(' '+q))return 18;
 if(ws.every(w=>(' '+l).includes(' '+w)))return(' '+n).includes(' '+ws[0])?22:30;
 return qs.length>2&&sq(l).includes(qs)?34:-1;
}
// every place whose name fits what was typed, closest and best known first: [score, place, fit]
const fits=(q,to)=>{
 const qs=sq(q),ws=roadw(q).split(' '),w0=q.split(' ')[0],out=[];
 for(const L of[places,XP.rows])for(const o of L){
  if(o===to||L===XP.rows&&!sq(sText(o)[1]).startsWith(w0))continue;
  const f=fit(o,q,qs,ws);if(f>=0)out.push([f+o.w,o,f])}
 // on a tie, a name that starts with the word typed ("PSA CRS Building") comes before one that only starts with the same letters ("PS Arcade")
 return out.sort((a,b)=>a[0]-b[0]||(a[2]>=10)-(b[2]>=10)||a[1][0].length-b[1][0].length||a[1][0].localeCompare(b[1][0]));
};
// Two names typed together ("FEU Morayta", "East Avenue PSA"): no single place has all the words, so the words are split in
// two and the places that fit one name are ranked by how near they are to a place that fits the other (10 points per km, our
// choice; the other place is one of the 5 best fits, or of up to 30 within 14 points of the best). The name that only says where is the street or town, or else the one whose matches all lie in one area; the other
// name is the place that opens. With nothing to tell them apart, the first name typed is the place.
const parts=new Map();
const part=q=>{q=q.replace(/^sm city( |$)/,'sm ');if(sq(q).length<2)return[];if(parts.has(q))return parts.get(q);
 const to=nick(q),ws=roadw(q).split(' ');let c=fits(q,to);
 // words spread over the name and its city ("east ave quezon city"): whole words come well before words that only start the same ("Eastwood")
 for(const x of c)if(x[2]>=22&&!ws.every(w=>(' '+sText(x[1])[2]+' ').includes(' '+w+' ')))x[0]+=15;
 c.sort((a,b)=>a[0]-b[0]);if(to)c.unshift([0,to,0]);if(c.some(x=>x[2]<10))c=c.filter(x=>x[2]!==10&&x[2]!==34);parts.set(q,c);return c};
const spread=c=>{const t=c.slice(0,8);return t.reduce((s,x)=>s+hav(t[0][1][1],x[1][1]),0)/t.length};
const isArea=c=>c[0][1].k===22||c[0][1].k===4;
function two(q){
 const ws=q.split(' ');let best=[];
 for(let i=1;i<ws.length;i++){
  const a=part(ws.slice(0,i).join(' ')),b=a.length?part(ws.slice(i).join(' ')):[];if(!b.length)continue;
  const ra=isArea(a),rb=isArea(b),sa=spread(a),sb=spread(b),sub=ra!==rb?(ra?b:a):sb>2&&sb>sa*2?b:a,anc=sub===a?b:a;
  // a word found all over the map ("city", "street") says little about where: that way of splitting counts for less
  const near=anc.filter((x,i)=>i<5||x[0]<=anc[0][0]+14).slice(0,30),loose=Math.min(40,spread(near)*10);
  const out=sub.map(([s,o,f])=>[s+loose+Math.min(...near.map(([t,p])=>t+hav(o[1],p[1])*10)),o,f]).sort((x,y)=>x[0]-y[0]);
  if(!best.length||out[0][0]<best[0][0])best=out}
 return best;
}
// words that only join two names: "Jollibee malapit sa PGH", "PSA sa East Avenue"
const JOIN=/ (?:(?:malapit|tapat|katabi|kanto|harap|likod|tabi|near|beside|corner|cor|sa|ng|may|in|at) )+/g;
// what was typed, read as loosely as it has to be: one name; then two names; then with one word left out
const direct=(q,to)=>{const r=fits(q,to);return to?[[0,to,0],...r]:r};
function match(q,to){
 let r=direct(q,to);if(r.length)return r;
 loose=true;
 const ws=q.split(' ');if(ws.length<2||ws.length>8)return r;
 const q2=q.replace(JOIN,' ');if(q2!==q)return match(q2,nick(q2));
 r=two(q);if(r.length)return r;
 for(let i=ws.length-1;i>=0;i--){const q3=ws.filter((w,j)=>j!==i).join(' ');let m=direct(q3,nick(q3));if(!m.length)m=two(q3);if(m.length&&(!r.length||m[0][0]<r[0][0]))r=m}
 return r;
}
// the best matches from both lists: a close, well-known place in Metro Manila first
let lastQ='',lastM=[],loose=false,lastLoose=false,lastF=0,lastS=0;
const ranked=(x,lim)=>{
 const q=fold(x);if(!q)return[];const r=[],have=new Set(),to=nick(x),k=x+'|'+places.length+'|'+XP.rows.length;
 if(k!==lastQ){parts.clear();loose=false;lastM=match(q,to);lastLoose=loose;lastQ=k}
 for(const [sc,o,f] of lastM){if(r.length>=lim)break;if(have.has(o[0])||o!==to&&NICKS.has(fold(o[0])))continue;if(!r.length){lastF=f;lastS=sc}have.add(o[0]);r.push(o)}
 return r;
};
// a short name, then a full name exactly as listed, then the best match
// unsure: the last find() had to guess. 1: the words were read as two names, a word was left out, or the words are only scattered
// over a place's name and city (fit 22 and up). 2: the name fits, but another place more than 2 km away (1 km asked about "Pandacan", whose namesakes are stops inside the district) carries the very same name and
// ranks just as high ("Jollibee", "Mercury Drug"), so which one is meant is a guess. A short name, a full name, or a one-of-a-kind name is not a guess.
let unsure=0;
const find=t=>{unsure=0;t=t.trim().toLowerCase();if(!t)return null;
 const o=nick(t)||places.find(o=>o[0].toLowerCase()===t);if(o)return o;const x=XP.by.get([...XP.by.keys()].find(k=>k.toLowerCase()===t));
 if(x)return x;const r=ranked(t,1)[0]||null;if(!r)return r;
 unsure=lastLoose||lastF>=22?1:lastM.some(([sc,o])=>o!==r&&sc<=lastS&&sText(o)[0]===sText(r)[0]&&hav(o[1],r[1])>2)?2:0;return r};
// suggestions: the usual list until two letters are typed, then the best matches from both lists.
// The browser only shows options that contain what was typed, so a short name is written out ("MOA (SM Mall of Asia)") and
// a name spelled another way (ñ, SM City) gets a label with what was typed.
let allOpts='',sugT=0;
const suggest=async id=>{
 const q=$(id).value.trim();if(q.length<2||q.startsWith('📍')){if($('places').dataset.all!=='1'){$('places').innerHTML=allOpts;$('places').dataset.all='1'}return}
 await XP.load(q);if($(id).value.trim()!==q)return;
 const ql=q.toLowerCase(),to=nick(q),opt=o=>{if(o[0].toLowerCase().includes(ql))return`<option value="${esc(o[0])}">`;
  if(o===to&&NICKS.has(fold(q)))return`<option value="${esc(NICKS.get(fold(q))[0]+' ('+o[0]+')')}">`;
  const p=o[0].normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  return`<option value="${esc(o[0])}" label="${esc(p.toLowerCase().includes(ql)?p:q+' · '+p)}">`};
 $('places').dataset.all='0';$('places').innerHTML=ranked(q,60).map(opt).join('');
};
for(const id of['from','to'])$(id).addEventListener('input',()=>{clearTimeout(sugT);sugT=setTimeout(()=>suggest(id),120)});

// ---------- Planner (RAPTOR-style rounds; each round adds one ride) ----------
const MAXR=4;
// A long walk counts for more than its minutes: past the first 700 m of one walk, every minute counts twice when choosing
// (people ride on rather than walk 1.7 km from Magallanes to Greenbelt; our estimate). The minutes shown are not changed.
const WALK_FREE=0.7,walkX=l=>l.mode==='walk'&&l.km>WALK_FREE?(l.km-WALK_FREE)/4.5*60:0,walkP=j=>j.legs.reduce((s,l)=>s+walkX(l),0);
const W={
 fast:l=>l.min+walkX(l)+(l.mode==='walk'?0:5)+(l.pen||0),
 freq:l=>l.min+walkX(l)+(l.mode==='walk'?0:5)+(l.pen||0),
 // less walking: every walking minute counts three times
 walk:l=>l.min*(l.mode==='walk'?3:1)+(l.mode==='walk'?0:5)+(l.pen||0),
 cheap:l=>l.fare+(l.min+walkX(l))*.25+(l.mode==='walk'?0:4)+(l.pen||0)
};
const fareR=(R,km,o,n)=>R.free?0:R.charge?Math.round(o.disc?R.charge*.8:R.charge):FARE[R.mode](km,R.jt?{...o,jeep:R.jt}:o,n);
const smR=R=>R.line==='CR'?'cr':R.xp?'p2pX':R.rural?R.mode+'R':R.mode;
function leg(mode,km,o,extra){const l={mode,sm:mode,km,fare:FARE[mode](km,o),min:mins(mode,km,o.tr),...extra};return l}
function rleg(R,km,o,n,b,i){const xkm=R.xc?R.xc[i]-R.xc[b]:0;return{mode:R.mode,sm:smR(R),km,xkm,fare:fareR(R,km,o,n),min:mins(smR(R),km,o.tr,xkm),pen:R.pen}}
function endLegs(p,o,isEnd,q){
 // walk to stops within 1 km; tricycle when nothing is walkable, or where tricycles are usual
 // with tricycles avoided, walk up to 1.5 km instead
 // q is the other end of the trip: a first ride is never boarded, nor a last one left, at a stop that lies the wrong way
 // (it once sent people from SM City Clark by tricycle toward Porac, to ride a jeep back past SM Clark to Dau)
 const D=q?hav(p,q):0,away=([s])=>!q||hav(stops[s],q)<=D+Math.max(1,0.25*D);
 const noTri=o.avoid&&o.avoid.has('tri'),out=[];const w=near(p,noTri?1.5:1.0).filter(away);
 // the 40 nearest stops, plus any bus terminal within walking distance (dense areas like Cubao have more than 40 stops nearby)
 // (terminals do not use up the 40: two airport bus terminals added at NAIA Terminal 3 pushed the Sales Road jeep stop out)
 {let n=0;w.filter(([s])=>stops[s].term||n++<40).forEach(([s,d])=>out.push([s,leg('walk',d*1.3,o)]))}
 // train and ferry stations up to 1.25 km away are walkable too (people walk to a station rather than take a short jeep)
 near(p,1.25).filter(([s,d])=>d>(noTri?1.5:1.0)&&stops[s].line&&stops[s].line!=='CR').filter(away).forEach(([s,d])=>out.push([s,leg('walk',d*1.3,o)]));
 // A tricycle goes to the 16 nearest stops (out to the nearest road with rides, as tricycles do). From where it drops you,
 // you can also walk (foot: up to 400 m, the same link used between two rides) to a big boarding point beside it: a bus stop
 // on an expressway or one named by hand (xs, hub), a train or Carousel station, or a terminal. The leg then carries the walk
 // in `then`, and the trip shows tricycle, then walk (at the far end: walk, then tricycle). Before this the search never walked
 // right after a tricycle, so a rider dropped beside SM City Bicutan was never offered the buses at the SLEX side of the same
 // stop (Born in Zion, Parañaque to Mandaluyong went by two jeeps to Magallanes; the bus is 12 minutes faster).
 // Only big boarding points, not every stop, and only in a search of its own (o.then, see plan): the search keeps one best
 // way to each stop, and tricycle-and-walk trips pushed out better trips that the rules after the search (roundabout) then
 // removed. Run beside the usual searches, it can only add trips.
 const big=s=>{const S=stops[s];return S.xs||S.hub||S.line||S.term};
 if(!noTri&&(w.length<3||p.tri))near(p,p.tri&&!inMM(p)?7:3).filter(([,d])=>d>0.6).filter(away).slice(0,16).forEach(([s,d])=>{
  const tl=leg('tri',d*1.35,o,{guess:1,pen:TRI_PEN});out.push([s,tl]);
  if(o.then)for(const [t,km] of foot[s]||[])if(km<=0.52&&big(t))out.push([t,{...tl,then:{s,l:leg('walk',km,o)}}])});
 return out;
}
// Outside Metro Manila, provincial buses also pick up along the highway, not only at terminals
const inMM=p=>p.lat>=14.35&&p.lat<=14.80&&p.lng>=120.90&&p.lng<=121.15;
// Where a long-haul bus may stop: terminals always; in Metro Manila and for P2P only named stops; elsewhere anywhere on the road
// except on an expressway (SCTEX, NLEX, SLEX, TPLEX, CALAX, STAR: marked by tools/commute/extra.py), where buses don't stop.
// Outside Metro Manila that goes for jeeps and city buses on an expressway too (e.g. the Clark–San Fernando jeep on NLEX).
function canStop(s,R){
 const S=stops[s];if(S.term)return true;
 if(S.xn&&!R.line||S.xs&&R.lh||S.xs===2&&R.mode==='uv')return false;
 if(!R.lh)return !!S.xs||!(S.xw&&!R.line&&!inMM(S));
 if(R.mode==='p2p'||inMM(S))return !!S.name&&!S.xw;
 return !S.xw;
}
// Tricycles count 8 minutes extra when choosing, so a jeep is used where one runs (tricycles are the messy option)
// A provincial bus is not taken for a short hop (it once had people ride an Olongapo bus 3 km within Dau)
const MIN_PROV=8,LONG_WALK=2;
const TRI_PEN=8,triN=j=>j.legs.filter(l=>l.mode==='tri').length;
// A jeep or bus ride under 1.5 km counts 6 minutes extra when choosing: most people walk that far to a station rather than
// wait for another ride (Google Maps walks it; checked Dec 2026). Trains and the ferry are not penalized.
const SHORT_PEN=6,isShort=(R,km)=>!R.line&&R.mode!=='tri'&&km<1.5,shortN=j=>j.legs.filter(l=>l.route!=null&&isShort(routes[l.route],l.km)).length;
// ---------- Which ride comes most often ----------
// Nobody publishes how many people ride each route, or how often each one passes (the 2015 route list has a placeholder of
// one trip a minute for nearly every route). What the route data does show is how many different routes of the same kind run
// the same way past where you board and where you get off: on EDSA–SLEX a dozen bus routes do, on a side street one jeep.
// The more routes share the stretch, the sooner one comes and the easier the ride is to find, so trips are ranked with
// that in mind. It only changes the order of the trips; the minutes shown are not changed.
const nbrs=[],nbr=s=>nbrs[s]||(nbrs[s]=near(stops[s],0.15).map(x=>x[0]));
const FQH=3;  // looks three stops (about 1 km) ahead or back
function freq(r){
 const R=routes[r];if(R.fq)return R.fq;
 const n=R.s.length,own=!(R.line||R.lh||R.mode==='tri'),f=new Uint8Array(n).fill(own?1:0),g=new Uint8Array(n).fill(own?1:0);R.fq=[f,g];
 if(!own)return R.fq;  // trains, the Carousel, the ferry and long-haul buses keep their own waiting times (0 = not counted)
 // same-kind routes stopping within 150 m of each stop of this one, with where along them that is
 const at=R.s.map(s=>{const m=new Map();for(const u of nbr(s))for(const [q,k] of byStop[u]){const Q=routes[q];if(Q.mode===R.mode&&!Q.line&&!Q.lh&&(!m.has(q)||k<m.get(q)))m.set(q,k)}return m});
 // routes passing stop a and later stop b; the two directions of one route count once, and all 2015-only routes count as one
 const cnt=(a,b)=>{const keys=new Set([R.ref||rname(R)]);let old=0;for(const [q,k] of at[a]){const k2=at[b].get(q);if(q===r||k2==null||k2<=k)continue;const Q=routes[q];if(Q.src==='2015')old=1;else keys.add(Q.ref||rname(Q))}return Math.min(250,keys.size+old)};
 for(let i=0;i<n;i++){if(i<n-1)f[i]=cnt(i,Math.min(n-1,i+FQH));if(i>0)g[i]=cnt(Math.max(0,i-FQH),i)}
 return R.fq;
}
// how many routes you can take for the ride from stop index b to i of route r
// Only inside Metro Manila: in the provinces our route lists are thin, so one route on a road there says little (0 = not counted)
const fqN=(r,b,i)=>{const R=routes[r];if(!inMM(stops[R.s[b]])||!inMM(stops[R.s[i]]))return 0;const [f,g]=freq(r);return Math.min(f[b],g[i])};
// minutes added or taken off when choosing: a lone route is a longer wait, a shared trunk a shorter one (our estimate)
const FQP=n=>!n?0:n===1?3:n===2?1.5:n<=4?0:n<=7?-1.5:-2.5;
// UV Express fills up at its terminal, so boarding one partway along its route counts 8 minutes extra when choosing (our estimate)
// (in Metro Manila; in the provinces UVs are flagged down along the road much like jeeps)
const UV_MID=8,uvMid=(R,b)=>R.mode==='uv'&&R.cum[b]>1.5&&!stops[R.s[b]].term&&inMM(stops[R.s[b]])?UV_MID:0;
// what a ride adds to a trip's rank, and how many routes share it (nfq)
const rankOf=(r,b,i)=>{const n=fqN(r,b,i);return[FQP(n)+uvMid(routes[r],b),n]};
const rankP=j=>j.legs.reduce((s,l)=>s+(l.rp||0),0);
// "Kaunting lakad" beside the fastest trip. When the fastest trip has a walk longer than LW_MIN km, the search is run once
// more with walking weighed three times as heavy (W.walk), and the trip that walks least is shown too, if it saves at
// least LW_SAVE km of walking and is not much slower. The search alone never offers it: it keeps a trip with one more ride
// only when that trip is quicker, and a jeep after the bus is rarely quicker than walking the last kilometre
// (Bicutan to Kapampangan Street, Manila: bus then 1.2 km on foot, or 7 minutes more with a Pedro Gil jeep and 300 m on foot).
const LW_MIN=0.8,LW_SAVE=0.4,walkKmJ=j=>j.legs.reduce((s,l)=>s+(l.mode==='walk'?l.km:0),0),longWalk=j=>j.legs.some(l=>l.mode==='walk'&&l.km>LW_MIN);
const lessWalk=(L,fast)=>longWalk(fast)?L.filter(u=>u!==fast&&u.sig!==fast.sig&&u.min<=fast.min*1.3+10&&walkKmJ(u)<=walkKmJ(fast)-LW_SAVE).sort((a,b)=>walkKmJ(a)-walkKmJ(b)||a.min-b.min)[0]||null:null;
// "Pinakamabilis" goes on the trip with the shortest time shown, which is not always the one the planner puts first: choosing adds minutes
// nobody sees for tricycles, long walks, rides under 1.5 km and rarely seen routes. Times are shown to 5 minutes (shown5), and of trips
// that read the same the one listed first gets the label. A slower first trip says "Mungkahi" (sug), unless it is there as "Kaunting lakad".
const shown5=m=>Math.round(m/5)*5||5;
const tagFast=(L,sug)=>{if(!L.length)return L;const m=Math.min(...L.map(r=>shown5(r.j.min))),f=L.find(r=>shown5(r.j.min)===m);
 for(const r of L){r.tags=r.tags.filter(k=>k!=='fast'&&k!=='best');if(r===f)r.tags.unshift('fast')}
 if(sug&&f!==L[0]&&!L[0].tags.includes('walk'))L[0].tags.unshift('best');return L};
function raptor(A,B,o,crit,ban){
 const N=stops.length,w=W[crit],bp=R=>ban&&ban.has(rkey(R))?30:0;
 const sp=(R,km)=>isShort(R,km)?SHORT_PEN:0,wq=crit!=='cheap'?(R,km,n,x)=>mins(smR(R),km,o.tr,x)+5+R.pen+bp(R)+sp(R,km):(R,km,n,x)=>fareR(R,km,o,n)+mins(smR(R),km,o.tr,x)*.25+4+R.pen+bp(R)+sp(R,km);
 // 'freq' searches like 'fast' but leans toward rides that come often, so those trips are found even when a rarer ride is a little quicker
 const useRp=crit==='freq';
 const cost=[],from=[];
 // No ride may leave you much farther from B than where you boarded it (rides out and back made 50 km trips of 10 km ones),
 // nor farther from B than A is, by more than the same slack (else one route ridden in two pieces gets around the first rule)
 const D=hav(A,B),slack=Math.max(1.5,0.25*D),dB=new Float64Array(N);for(let s=0;s<N;s++)dB[s]=hav(stops[s],B);
 cost[0]=new Float64Array(N).fill(Infinity);from[0]=new Array(N).fill(null);
 let marked=new Set();
 // an end leg may be a tricycle with a walk after it (endLegs): both count
 const wE=l=>w(l)+(l.then?w(l.then.l):0);
 for(const [s,l] of endLegs(A,o,0,B)){const c=wE(l);if(c<cost[0][s]){cost[0][s]=c;from[0][s]={t:'acc',l};marked.add(s)}}
 const egress=new Map();for(const [s,l] of endLegs(B,o,1,A)){const c=wE(l);if(!egress.has(s)||c<wE(egress.get(s)))egress.set(s,l)}
 const found=[];
 // direct walk or tricycle with no rides
 const dd=hav(A,B);
 if(dd<1.2)found.push({k:0,legs:[leg('walk',dd*1.3,o,{from:-1,to:-2})]});
 // outside Metro Manila a tricycle goes farther (up to 7 km), as it does for the first and last ride
 else if(dd<(inMM(A)||inMM(B)?3:7)&&(A.tri||B.tri)&&!(o.avoid&&o.avoid.has('tri')))found.push({k:0,legs:[leg('tri',dd*1.35,o,{guess:1,pen:TRI_PEN,from:-1,to:-2})]});
 for(let k=1;k<=MAXR;k++){
  const C=cost[k-1],cur=C.slice(),fr=from[k-1].slice(),rideC=new Float64Array(N).fill(Infinity),rideF=new Array(N).fill(null);
  const rs=new Set();for(const s of marked)for(const [r] of byStop[s])rs.add(r);
  const improved=[];
  for(const r of rs){
   const R=routes[r],n=R.s.length;
   if(o.avoid&&o.avoid.has(GRP[R.mode])||o.closed&&(R.line&&o.closed.has(R.line)||R.sch&&o.closed.has(R.name)))continue;
   const boards=[];
   for(let i=0;i<n;i++){
    const s=R.s[i];
    for(const b of boards){
     const km=R.cum[i]-R.cum[b];
     if(R.mode==='prov'&&km<(o.shortProv?3:MIN_PROV)||dB[s]-dB[R.s[b]]>slack||dB[s]>D+slack)continue;
     const base=C[R.s[b]]+wq(R,km,i-b,R.xc?R.xc[i]-R.xc[b]:0);if(base-(useRp?2.5:0)>=rideC[s]||base-(useRp?2.5:0)>=cur[s]||!canStop(s,R))continue;
     const c=useRp?base+rankOf(r,b,i)[0]:base;
     if(c<rideC[s]&&c<cur[s]){rideC[s]=c;rideF[s]={t:'ride',r,b,i,k,l:rleg(R,km,o,i-b,b,i)}}
    }
    if(C[s]<Infinity&&canStop(s,R))boards.push(i);
   }
  }
  marked=new Set();
  for(let s=0;s<N;s++)if(rideC[s]<cur[s]){cur[s]=rideC[s];fr[s]=rideF[s];marked.add(s);improved.push(s)}
  for(const s of improved)for(const [t,k0] of foot[s]){const km=o.footReal?o.footReal.get(s+':'+t)||k0*Math.max(o.footScale.get(s)||1,o.footScale.get(t)||1):k0,l=leg('walk',km,o);const c=rideC[s]+w(l);if(c<cur[t]){cur[t]=c;fr[t]={t:'walk',s,l,ride:rideF[s]};marked.add(t)}}
  cost[k]=cur;from[k]=fr;
  // best arrival at destination this round
  let best=Infinity,bs=-1;
  for(const [s,l] of egress){if(fr[s]&&fr[s].t!=='acc'){const c=cur[s]+wE(l);if(c<best){best=c;bs=s}}}
  if(bs>=0){
   const eg=egress.get(bs),{then:eT,...eL}=eg;
   const legs=eT?[{...eT.l,from:bs,to:eT.s},{...eL,from:eT.s,to:-2}]:[{...eL,from:bs,to:-2}];
   let s=bs,p=fr[s];
   while(p&&p.t!=='acc'){
    if(p.t==='walk'){legs.unshift({...p.l,from:p.s,to:s});s=p.s;p=p.ride}
    const R=routes[p.r];legs.unshift({...p.l,from:R.s[p.b],to:R.s[p.i],route:p.r,n:p.i-p.b,b:p.b,i:p.i});
    s=R.s[p.b];p=from[p.k-1][s];
   }
   if(p){const {then:aT,...aL}=p.l;if(aT){legs.unshift({...aT.l,from:aT.s,to:s});legs.unshift({...aL,from:-1,to:aT.s})}else legs.unshift({...aL,from:-1,to:s})}
   const m=[];for(const l of legs){const p=m.at(-1);if(l.mode==='walk'&&p&&p.mode==='walk'){p.km+=l.km;p.min+=l.min;p.to=l.to}else m.push({...l})}
   found.push({k,legs:m.filter(l=>l.mode!=='walk'||l.km>0.03)});
  }
  if(!marked.size)break;
 }
 return found;
}
const rkey=R=>R.line||R.mode+':'+R.name;
// A trip that changes rides for nothing: a later ride also passes (within 400 m) a spot the trip reached before its earlier
// rides, or a ride goes on to where the next rides take you, and riding it is about as quick. Alternatives found while
// steering away from some routes are prone to this. A train in between is a fair reason to change, so it is left alone.
// Trips no commuter would take: they change rides for nothing, cover more than twice the ground of the straight line,
// stray far to one side, or ride a jeep or bus for less than 500 m. plan() and refine() drop them unless every trip is like that.
function oddTrip(j,A,B){
 const D=hav(A,B),P=k=>k<0?(k===-1?A:B):stops[k];
 return needless(j,A,B)||j.legs.reduce((s,l)=>s+l.km,0)>2*D+3||j.legs.some(l=>{const p=P(l.to);return hav(A,p)+hav(p,B)-D>Math.max(3.5,0.55*D)})
  ||j.legs.length>1&&j.legs.some(l=>l.route!=null&&!routes[l.route].line&&l.km<0.5);
}
function needless(j,A,B){
 const L=j.legs,P=k=>k===0?A:k>=L.length?B:stops[L[k-1].to];
 const mn=(u,v)=>L.slice(u,v).reduce((s,l)=>s+l.min,0),ok=(u,v)=>{const x=L.slice(u,v);return x.some(l=>l.mode!=='walk')&&!x.some(l=>RAIL.test(l.mode))};
 for(let k=0;k<L.length;k++){const l=L[k];if(l.route==null)continue;const R=routes[l.route],sp=SPEED.mod[smR(R)];
  for(let at=0;at<k;at++){if(!ok(at,k))continue;const p=P(at);
   for(let n=0;n<l.b;n++){const s=R.s[n];if(hav(stops[s],p)<=0.4&&canStop(s,R)&&(R.cum[l.b]-R.cum[n])/sp*60<=mn(at,k)+2)return true}}
  for(let at=k+2;at<=L.length;at++){if(!ok(k+1,at))continue;const p=P(at);
   for(let n=l.i+1;n<R.s.length;n++){const s=R.s[n];if(hav(stops[s],p)<=0.4&&canStop(s,R)&&(R.cum[n]-R.cum[l.i])/sp*60<=mn(k+1,at)+2)return true}}
 }
 return false;
}
// Kinds of ride a person can choose to avoid
const GRP={jeep:'jeep',tri:'tri',bus:'bus',p2p:'bus',prov:'bus',uv:'uv',l1:'rail',l2:'rail',m3:'rail',ferry:'ferry'};
// Fastest trip first, then up to 5 other ways to go (different rides), each tagged if it is the cheapest or has the fewest rides.
// Roundabout trips: never send someone away and then back past where they started (or past where they are going),
// never take a short ride next to a longer tricycle ride or a long walk, and never use a tricycle or walk as long as going straight there.
function roundabout(j,A,B){const P=i=>i===-1?A:i===-2?B:stops[i],dAB=hav(A,B);
const rides=j.legs.filter(l=>l.mode!=='walk'&&l.mode!=='tri');if(!rides.length)return false;
   const d0=hav(A,P(rides[0].from)),dE=hav(B,P(rides.at(-1).to));
   for(const l of rides){if(l!==rides[0]&&hav(A,P(l.from))<d0-0.3)return true;if(hav(A,P(l.to))<d0-0.3)return true;
    if(l!==rides.at(-1)&&hav(B,P(l.to))<dE-0.3)return true;if(l!==rides[0]&&hav(B,P(l.from))<dE-0.3)return true}
   // a short ride next to a longer tricycle ride or a long walk: the tricycle or walk could have gone straight there
   if(j.legs.some((l,i)=>l.mode!=='walk'&&l.mode!=='tri'&&l.km<2&&[j.legs[i-1],j.legs[i+1]].some(x=>x&&(x.mode==='tri'||x.mode==='walk'&&x.km>1)&&x.km>l.km)))return true;
   return j.legs.some(l=>(l.mode==='tri'||l.mode==='walk')&&l.km>=dAB*1.3)}
function plan(A,B,o){
 const sum=j=>{for(const l of j.legs)if(l.route!=null&&l.rp===undefined)[l.rp,l.nfq]=rankOf(l.route,l.b,l.i);return sum0(j)},sum0=j=>({...j,fare:j.legs.reduce((s,l)=>s+l.fare,0),min:j.legs.reduce((s,l)=>s+l.min,0),rides:j.legs.filter(l=>l.mode!=='walk').length,
  sig:j.legs.filter(l=>l.mode!=='walk').map(l=>l.route!=null?rkey(routes[l.route]):l.mode).join('>')||'walk'});
 // the third search (rides that come often) only matters in Metro Manila, where rides are counted
 // one more search where a tricycle may be followed by a short walk to a big boarding point (endLegs); only when a tricycle is in play
 const oT={...o,then:1},triOK=!(o.avoid&&o.avoid.has('tri'))&&(endLegs(A,oT,0,B).some(([,l])=>l.then)||endLegs(B,oT,1,A).some(([,l])=>l.then));
 let cands=[...raptor(A,B,o,'fast'),...raptor(A,B,o,'cheap'),...(inMM(A)||inMM(B)?raptor(A,B,o,'freq'):[]),...(triOK?raptor(A,B,oT,'fast'):[])].map(sum);
 // where the data has no jeep, a short provincial bus ride beats no answer (buses on the MacArthur Highway do drop people off)
 if(!cands.length&&!o.shortProv){o={...o,shortProv:1};cands=[...raptor(A,B,o,'fast'),...raptor(A,B,o,'cheap')].map(sum)}
 if(!cands.length)return[];
 const score=j=>j.min+j.rides*5+triN(j)*TRI_PEN+shortN(j)*SHORT_PEN+rankP(j)+walkP(j),eff=j=>j.min+triN(j)*TRI_PEN+shortN(j)*SHORT_PEN+rankP(j)+walkP(j);
 const best=()=>cands.reduce((a,b)=>score(b)<score(a)?b:a);
 // look again while steering away from the rides already found, to surface real alternatives
 const ban=new Set();
 for(let r=0;r<1;r++){
  for(const j of cands)if(j.sig!=='walk'&&score(j)<=score(best())*1.6+20)for(const l of j.legs)if(l.route!=null)ban.add(rkey(routes[l.route]));
  cands.push(...raptor(A,B,o,'fast',ban).map(sum));
 }
 const pref=o.pref||'fast',walkKm=j=>j.legs.reduce((s,l)=>s+(l.mode==='walk'?l.km:0),0);
 if(pref==='walk'||pref==='fast'&&longWalk(best())){cands.push(...raptor(A,B,o,'walk').map(sum));if(triOK)cands.push(...raptor(A,B,oT,'walk').map(sum))}
 {const ok=cands.filter(j=>!roundabout(j,A,B));if(ok.length)cands=ok}
 {const ok=cands.filter(j=>!oddTrip(j,A,B));if(ok.length)cands=ok}
 const by=new Map();for(const c of cands){const e=by.get(c.sig);if(!e||score(c)<score(e))by.set(c.sig,c)}
 const fast=cands.reduce((a,b)=>eff(b)<eff(a)-0.5||(Math.abs(eff(b)-eff(a))<=0.5&&b.rides<a.rides)?b:a),list=[...by.values()].filter(c=>c.min<=fast.min*2+30);
 const cheap=list.reduce((a,b)=>b.fare+b.min*.25<a.fare+a.min*.25?b:a);
 const few=list.filter(u=>u.min<=fast.min*1.35+10).sort((a,b)=>a.rides-b.rides||a.min-b.min)[0];
 const alts=list.filter(c=>c.sig!==fast.sig).sort((a,b)=>a.min+rankP(a)+walkP(a)-b.min-rankP(b)-walkP(b)||a.rides-b.rides).slice(0,5);
 if(cheap.sig!==fast.sig&&!alts.includes(cheap))alts.push(cheap);
 if(few&&few.sig!==fast.sig&&!alts.includes(few))alts.push(few);
 const lwF=pref==='fast'?lessWalk(list,fast):null;if(lwF&&!alts.includes(lwF))alts.push(lwF);
 // the trip that walks least goes first, ahead of the fastest: a long walk is hot by day and risky at night in Metro Manila
 if(pref==='fast')return tagFast([...(lwF?[lwF]:[]),fast,...alts.filter(j=>j!==lwF)].map(j=>({j,tags:[j===cheap||(j===fast&&cheap.sig===fast.sig)?'cheap':null,j===few&&few.sig!==fast.sig?'few':null,j===lwF?'walk':null].filter(Boolean)})),1);
 // The person chose to put another kind of trip first: that trip opens first and the others follow in the same order
 const fewest=list.slice().sort((a,b)=>a.rides-b.rides||a.min-b.min)[0];
 const lw=list.filter(u=>u.min<=fast.min*1.5+15).sort((a,b)=>walkKm(a)-walkKm(b)||a.min-b.min)[0]||fast;
 const key={cheap:j=>j.fare+j.min*.25,few:j=>j.rides*1000+j.min,walk:j=>walkKm(j)*1000+j.min}[pref];
 const top=pref==='cheap'?cheap:pref==='few'?fewest:lw;
 const rest=list.filter(c=>c.sig!==top.sig).sort((a,b)=>key(a)-key(b)).slice(0,5);
 if(fast.sig!==top.sig&&!rest.some(c=>c.sig===fast.sig))rest.push(fast);
 return tagFast([top,...rest].map(j=>({j,tags:[j.sig===cheap.sig?'cheap':null,j.sig===fewest.sig&&fewest.rides<fast.rides?'few':null,pref==='walk'&&j.sig===lw.sig&&walkKm(lw)<walkKm(fast)-0.05?'walk':null].filter(Boolean)})));
}

// ---------- Streets: walking and tricycle paths along real roads ----------
// data/commute/roads/ holds the street map in 2.8 km tiles (tools/commute/roads.py, from Overture Maps, which is OpenStreetMap data).
// Only the tiles around a leg are loaded, and the shortest path is found here in the browser, so no routing server is needed.
// is this route point on an expressway? (named as one, listed as one, or opened as a bus stop or hub beside one)
const onX=s=>{const S=stops[s];return !!(S.xn||S.xw||S.xs)};
// The same for a whole ride, for ROADS.trace: 1 = on an expressway; 2 = on one, and the jeep's own name says it takes the expressway
// ("via Expressway", "via NLEX"); 0 = not, which includes a jeep whose name says it takes the service road. The names matter for the
// 2015 jeepney list only: its stops sit at the curb, 30 to 40 m from the expressway, whichever of the two roads the jeep uses.
const X_VIA=/express|\bnlex\b|\bslex\b|skyway/i,S_VIA=/service\s*r(oa)?d/i;
const rideX=(R,ids)=>{const jeep=R.mode==='jeep',sv=jeep&&S_VIA.test(R.name),ex=jeep&&!sv&&X_VIA.test(R.name);return ids.map(s=>onX(s)?sv?0:ex?2:1:0)};
const ROADS=(()=>{
 const U=1.11195;  // 1e-5 degree of latitude in meters
 const key=(la,lo)=>la*2e7+lo;
 const dec=s=>{const o=[];let i=0,la=0,lo=0;const n=()=>{let r=0,sh=0,b;do{b=s.charCodeAt(i++)-63;r|=(b&31)<<sh;sh+=5}while(b>=32);return r&1?~(r>>1):r>>1};while(i<s.length){la+=n();lo+=n();o.push([la,lo])}return o};
 const tk=(y,x)=>y+'_'+x;
 // who may use an edge, and how much each meter costs (walkers avoid big roads a little; tricycles stay off highways when they can)
 const cls=f=>f&31; // 0 motorway 1 trunk 2 primary 3 secondary 4 tertiary 5 unclassified 6 residential 7 living 8 service 9 pedestrian 10 footway 11 steps 12 path 13 track 14 cycleway 15 bridleway 16 unknown
 const WK=[9,1.25,1.12,1.05,1,1,1,1,1.02,.97,.97,1.3,1.02,1.1,1,1.1,1.05],TK=[9,2.2,1.35,1.12,1,1,1,1,1.05,9,9,9,9,1.2,9,9,1.1];
 // 'ride' is a jeep or bus between two points of its route: any street a vehicle may use, big roads first
 const RK=[9,.8,.85,.9,1,1.15,1.3,1.4,1.7,9,9,9,9,2,9,9,1.3];
 const ok=(e,mode)=>mode==='walk'?(e.f&32):(e.f&64);
 const cost=(e,mode)=>mode==='walk'?WK[cls(e.f)]:mode==='ride'?RK[cls(e.f)]:TK[cls(e.f)]*(e.f&512?1.6:1);
 // may we travel the edge forward (a to b) or backward?
 const fw=(e,mode)=>mode==='walk'||!(e.f&256),bw=(e,mode)=>mode==='walk'||!(e.f&128);
 // the part of an edge between two distances along it (in either direction), as [lat,lng] points
 function cut(e,s0,s1){
  const rev=s0>s1,a=Math.min(s0,s1),b=Math.max(s0,s1),q=e.p,m=e.m,o=[];
  const at=s=>{let k=1;while(k<m.length-1&&m[k]<s)k++;const t=m[k]>m[k-1]?(s-m[k-1])/(m[k]-m[k-1]):0;return[q[k-1][0]+(q[k][0]-q[k-1][0])*t,q[k-1][1]+(q[k][1]-q[k-1][1])*t]};
  o.push(at(a));for(let k=0;k<q.length;k++)if(m[k]>a&&m[k]<b)o.push(q[k]);o.push(at(b));
  return rev?o.reverse():o;
 }
 // a small binary heap for the path search
 function heap(){const h=[];return{get size(){return h.length},push(x){h.push(x);let i=h.length-1;while(i){const p=(i-1)>>1;if(h[p][0]<=h[i][0])break;[h[p],h[i]]=[h[i],h[p]];i=p}},
  pop(){const top=h[0],l=h.pop();if(h.length){h[0]=l;let i=0;for(;;){const a=2*i+1,b=a+1;let s=i;if(a<h.length&&h[a][0]<h[s][0])s=a;if(b<h.length&&h[b][0]<h[s][0])s=b;if(s===i)break;[h[s],h[i]]=[h[i],h[s]];i=s}}return top}}}
 // One map of roads kept as tiles. There are two: the street map (walking, tricycles, and jeeps and buses in and around Metro Manila)
 // and the ride map (data/commute/rides/, tools/commute/rides.py): national highways everywhere a provincial bus runs, and the streets
 // of the cities outside the street map where jeeps run. The ride map is only for drawing rides, never for walking: it has no footpaths.
 function layer(BASE,TS){
  let idx=null;const tiles=new Map(),tileE=new Map(),E=[],adj=new Map();
  function add(tk,d){
   const ids=[];
   for(const [f,ni,g] of d.e){
    const p=dec(g),cx=Math.cos(p[0][0]/1e5*Math.PI/180)*U,m=[0];
    for(let k=1;k<p.length;k++)m.push(m[k-1]+Math.hypot((p[k][0]-p[k-1][0])*U,(p[k][1]-p[k-1][1])*cx));
    const e={f,nm:d.n[ni],p,m,cx,a:key(...p[0]),b:key(...p.at(-1))},id=E.push(e)-1;ids.push(id);
    for(const n of [e.a,e.b]){let l=adj.get(n);if(!l)adj.set(n,l=[]);l.push(id)}
   }
   tileE.set(tk,ids);
  }
  const index=()=>idx||(idx=fetch(BASE+'index.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>new Set(d.tiles.map(([y,x])=>tk(y,x)))).catch(()=>{idx=null;return new Set()}));
  // is this point ([lat,lng]) inside the map?
  const covers=async p=>(await index()).has(tk(Math.floor(p[0]/TS),Math.floor(p[1]/TS)));
  async function ensure(la0,lo0,la1,lo1){
   const have=await index(),ps=[];
   for(let y=Math.floor(la0/TS);y<=Math.floor(la1/TS);y++)for(let x=Math.floor(lo0/TS);x<=Math.floor(lo1/TS);x++){
    const k=tk(y,x);if(!have.has(k))continue;
    if(!tiles.has(k))tiles.set(k,fetch(BASE+k+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>add(k,d)).catch(()=>tiles.delete(k)));
    ps.push(tiles.get(k));
   }
   await Promise.all(ps);
  }
  // nearest points on allowed streets within 350 m, one per street, nearest first (a few, in case the nearest is a dead end or an island)
  function snap(p,mode){
   const la=p.lat*1e5,lo=p.lng*1e5,y=Math.floor(p.lat/TS),x=Math.floor(p.lng/TS);const all=[];
   for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)for(const id of tileE.get(tk(y+dy,x+dx))||[]){
    const e=E[id];if(!ok(e,mode))continue;const q=e.p,cx=e.cx;let best=null;
    for(let k=1;k<q.length;k++){
     const ax=(q[k-1][1]-lo)*cx,ay=(q[k-1][0]-la)*U,bx=(q[k][1]-lo)*cx,by=(q[k][0]-la)*U,vx=bx-ax,vy=by-ay,L=vx*vx+vy*vy;
     if(Math.min(ax,bx)>350||Math.max(ax,bx)<-350||Math.min(ay,by)>350||Math.max(ay,by)<-350)continue;
     const t=L?Math.max(0,Math.min(1,-(ax*vx+ay*vy)/L)):0,d=Math.hypot(ax+vx*t,ay+vy*t);
     if(d<=350&&(!best||d<best.d))best={id,d,s:e.m[k-1]+t*(e.m[k]-e.m[k-1])};
    }
    if(best)all.push(best);
   }
   all.sort((a,b)=>a.d-b.d);
   return all.filter((c,i)=>i<5&&c.d<=all[0].d+120);
  }
  async function route(A,B,mode,lim=Infinity){
   const pad=mode==='walk'?0.006:mode==='ride'?0.004:0.012;
   await ensure(Math.min(A.lat,B.lat)-pad,Math.min(A.lng,B.lng)-pad,Math.max(A.lat,B.lat)+pad,Math.max(A.lng,B.lng)+pad);
   const SA=snap(A,mode),SB=snap(B,mode);if(!SA.length||!SB.length)return null;
   const OFF=1.5; // stepping off a street to reach the pin costs a little more than walking along one
   const tla=B.lat*1e5,tlo=B.lng*1e5,cxB=Math.cos(B.lat*Math.PI/180)*U;
   const h=n=>Math.max(0,Math.hypot((Math.floor(n/2e7)-tla)*U,((n%2e7)-tlo)*cxB)-SB.at(-1).d)*.95;
   const g=new Map(),prev=new Map(),H=heap();
   const relax=(n,c,from)=>{if(c<(g.get(n)??Infinity)){g.set(n,c);prev.set(n,from);H.push([c+h(n),n])}};
   for(const sa of SA){const ea=E[sa.id],c0=sa.d*OFF;
    if(fw(ea,mode))relax(ea.b,c0+(ea.m.at(-1)-sa.s)*cost(ea,mode),{start:sa,e:sa.id,s0:sa.s,s1:ea.m.at(-1)});
    if(bw(ea,mode))relax(ea.a,c0+sa.s*cost(ea,mode),{start:sa,e:sa.id,s0:sa.s,s1:0})}
   // ways to finish: from either end of a street near B, or along the same street when A and B share it
   const fin=new Map(),fset=(n,v)=>{if(!fin.has(n)||fin.get(n).c>v.c)fin.set(n,v)};
   for(const sb of SB){const eb=E[sb.id],c1=sb.d*OFF;
    if(fw(eb,mode))fset(eb.a,{sb,s0:0,c:c1+sb.s*cost(eb,mode)});
    if(bw(eb,mode))fset(eb.b,{sb,s0:eb.m.at(-1),c:c1+(eb.m.at(-1)-sb.s)*cost(eb,mode)})}
   let best=Infinity,end=null;
   for(const sa of SA)for(const sb of SB)if(sa.id===sb.id&&(sb.s>=sa.s?fw(E[sa.id],mode):bw(E[sa.id],mode))){
    const c=(sa.d+sb.d)*OFF+Math.abs(sb.s-sa.s)*cost(E[sa.id],mode);if(c<best){best=c;end={direct:1,sa,sb}}}
   const done=new Set();let n=0;
   while(H.size&&n++<150000){
    const [f,u]=H.pop();if(f>=best||f>lim)break;if(done.has(u))continue;done.add(u);const gu=g.get(u);
    const F=fin.get(u);if(F&&gu+F.c<best){best=gu+F.c;end={u,s0:F.s0,sb:F.sb}}
    for(const id of adj.get(u)||[]){const e=E[id];if(!ok(e,mode))continue;const L=e.m.at(-1)*cost(e,mode);
     if(e.a===u&&fw(e,mode))relax(e.b,gu+L,{u,e:id,s0:0,s1:e.m.at(-1)});
     if(e.b===u&&bw(e,mode))relax(e.a,gu+L,{u,e:id,s0:e.m.at(-1),s1:0})}
   }
   if(!end)return null;
   // pieces of street in travel order
   const pcs=[],sb=end.sb;let sa=end.sa;
   if(end.direct)pcs.push({e:E[sa.id],pts:cut(E[sa.id],sa.s,sb.s)});
   else{pcs.push({e:E[sb.id],pts:cut(E[sb.id],end.s0,sb.s)});let u=end.u;
    for(;;){const p=prev.get(u);pcs.push({e:E[p.e],pts:cut(E[p.e],p.s0,p.s1)});if(p.start){sa=p.start;break}u=p.u}
    pcs.reverse()}
   const ll=q=>[q[0]/1e5,q[1]/1e5];
   const pts=[[A.lat,A.lng]];let m=sa.d+sb.d;
   for(const pc of pcs){for(const q of pc.pts)pts.push(ll(q));pc.len=0;for(let k=1;k<pc.pts.length;k++)pc.len+=Math.hypot((pc.pts[k][0]-pc.pts[k-1][0])*U,(pc.pts[k][1]-pc.pts[k-1][1])*pc.e.cx);m+=pc.len}
   pts.push([B.lat,B.lng]);
   return{m,pts,steps:steps(pcs,sa.d),roads:pcs};
  }
  return{route,covers};
 }
 const STREETS=layer('/data/commute/roads/',0.025),RIDES=layer('/data/commute/rides/',0.05),route=STREETS.route;
 // turn-by-turn steps for walking: one step per street, with the turn onto it
 const brg=(a,b)=>Math.atan2((b[1]-a[1])*Math.cos(a[0]/1e5*Math.PI/180),b[0]-a[0])*180/Math.PI;
 const head=(q,fromEnd)=>{if(q.length<2)return null;if(!fromEnd){let k=1;while(k<q.length-1&&Math.hypot(q[k][0]-q[0][0],q[k][1]-q[0][1])<8)k++;return brg(q[0],q[k])}
  let k=q.length-2;while(k>0&&Math.hypot(q.at(-1)[0]-q[k][0],q.at(-1)[1]-q[k][1])<8)k--;return brg(q[k],q.at(-1))};
 function label(e){
  const c=cls(e.f),sub=e.f&1024;
  if(e.nm)return{tl:e.nm,en:e.nm,named:1};
  if(c===11)return{tl:'hagdan',en:'the stairs'};
  if(sub&&c===10)return{tl:'bangketa o tawiran',en:'the sidewalk or crossing'};
  if(c>=9&&c<=15)return{tl:'daanan ng tao',en:'the footpath'};
  if(c===8)return{tl:'eskinita o daanang walang pangalan',en:'an alley or unnamed lane'};
  return{tl:'kalyeng walang pangalan',en:'an unnamed street'};
 }
 function steps(pcs){
  const gs=[];
  for(const pc of pcs){if(pc.pts.length<2)continue;const L=label(pc.e),k=L.tl,last=gs.at(-1);
   if(last&&last.k===k){last.len+=pc.len;last.end=head(pc.pts,1)??last.end}
   else gs.push({k,L,len:pc.len,start:head(pc.pts,0),end:head(pc.pts,1)})}
  // fold tiny bits (under 15 m) into the step before, then join steps left on the same street
  const o=[];for(const s of gs){const p=o.at(-1);if(p&&(s.len<15||s.k===p.k)){p.len+=s.len;if(s.k===p.k)p.end=s.end;continue}o.push(s)}
  const DIR=[['hilaga','north'],['hilagang-silangan','northeast'],['silangan','east'],['timog-silangan','southeast'],['timog','south'],['timog-kanluran','southwest'],['kanluran','west'],['hilagang-kanluran','northwest']];
  return o.map((s,i)=>{
   const on=s.L,m=Math.max(10,Math.round(s.len/10)*10);
   if(i===0||o[i-1].end==null||s.start==null){const d=DIR[Math.round(((s.start??0)+360)%360/45)%8];return{tl:`Maglakad pa-${d[0]} sa ${on.tl}`,en:`Head ${d[1]} on ${on.en}`,m}}
   let a=((s.start-o[i-1].end)%360+540)%360-180;
   const tl=Math.abs(a)<25?'Dumiretso sa':Math.abs(a)<50?(a<0?'Bahagyang kumaliwa sa':'Bahagyang kumanan sa'):(a<0?'Kumaliwa sa':'Kumanan sa');
   const en=Math.abs(a)<25?'Continue onto':Math.abs(a)<50?(a<0?'Bear left onto':'Bear right onto'):Math.abs(a)<150?(a<0?'Turn left onto':'Turn right onto'):(a<0?'Turn sharp left onto':'Turn sharp right onto');
   return{tl:`${tl} ${on.tl}`,en:`${en} ${on.en}`,m};
  });
 }
 // ---- Expressways ----
 // The street tiles leave expressways out, so they have their own small map: data/commute/expressways.json (tools/commute/xways.py,
 // 48 KB for all of Luzon). It is fetched once, and only when a ride shown close up or in trip mode has a stretch that may be on one.
 const XF='/data/commute/expressways.json',XBOX=[13.7,120.2,16.3,121.4],XC=0.01;   // XBOX: a little wider than the file's own box
 let xw=null;
 const xin=p=>p[0]>=XBOX[0]&&p[0]<=XBOX[2]&&p[1]>=XBOX[1]&&p[1]<=XBOX[3];
 function xload(){
  return xw||(xw=fetch(XF).then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{
   const X=[],out=new Map(),grid=new Map();
   for(const [f,g] of d.e){
    const p=dec(g),cx=Math.cos(p[0][0]/1e5*Math.PI/180)*U,m=[0];
    for(let k=1;k<p.length;k++)m.push(m[k-1]+Math.hypot((p[k][0]-p[k-1][0])*U,(p[k][1]-p[k-1][1])*cx));
    const e={f,p,m,cx,a:key(...p[0]),b:key(...p.at(-1))},id=X.push(e)-1;
    const go=(n,dir)=>{let l=out.get(n);if(!l)out.set(n,l=[]);l.push([id,dir])};
    go(e.a,1);if(!(f&1))go(e.b,-1);
    // every grid cell a piece of the line passes through (pieces can be a kilometer long after simplifying)
    const seen=new Set();
    for(let k=1;k<p.length;k++){const y0=Math.floor(Math.min(p[k-1][0],p[k][0])/1e5/XC),y1=Math.floor(Math.max(p[k-1][0],p[k][0])/1e5/XC),x0=Math.floor(Math.min(p[k-1][1],p[k][1])/1e5/XC),x1=Math.floor(Math.max(p[k-1][1],p[k][1])/1e5/XC);
     for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const c=y+'_'+x;if(seen.has(c))continue;seen.add(c);let l=grid.get(c);if(!l)grid.set(c,l=[]);l.push(id)}}
   }
   return{X,out,grid};
  }).catch(()=>{xw=null;return null}));
 }
 // places on the expressway within r meters of a point: one per line, nearest first
 function xsnap(G,p,r){
  const la=p[0]*1e5,lo=p[1]*1e5,y=Math.floor(p[0]/XC),x=Math.floor(p[1]/XC),all=[],seen=new Set();
  for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)for(const id of G.grid.get((y+dy)+'_'+(x+dx))||[]){
   if(seen.has(id))continue;seen.add(id);const e=G.X[id],q=e.p,cx=e.cx;let best=null;
   for(let k=1;k<q.length;k++){
    const ax=(q[k-1][1]-lo)*cx,ay=(q[k-1][0]-la)*U,bx=(q[k][1]-lo)*cx,by=(q[k][0]-la)*U,vx=bx-ax,vy=by-ay,L=vx*vx+vy*vy;
    const t=L?Math.max(0,Math.min(1,-(ax*vx+ay*vy)/L)):0,d=Math.hypot(ax+vx*t,ay+vy*t);
    if(d<=r&&(!best||d<best.d))best={id,d,s:e.m[k-1]+t*(e.m[k]-e.m[k-1])};
   }
   if(best)all.push(best);
  }
  return all.sort((a,b)=>a.d-b.d).slice(0,6);
 }
 // The way along the expressway from a to b ([lat,lng]), each within ra and rb meters of it; null when there is none within lim meters.
 // Being off the line costs three times its distance, so of two carriageways side by side the nearer one wins unless it runs the wrong way.
 async function xroute(a,b,ra,rb,lim){
  const G=await xload();if(!G)return null;
  const SA=xsnap(G,a,ra),SB=xsnap(G,b,rb);if(!SA.length||!SB.length)return null;
  const X=G.X,OFF=3,g=new Map(),prev=new Map(),H=heap();
  const relax=(n,c,from)=>{if(c<(g.get(n)??Infinity)){g.set(n,c);prev.set(n,from);H.push([c,n])}};
  for(const sa of SA){const e=X[sa.id],L=e.m.at(-1);relax(e.b,sa.d*OFF+L-sa.s,{sa,e:sa.id,s0:sa.s,s1:L});if(!(e.f&1))relax(e.a,sa.d*OFF+sa.s,{sa,e:sa.id,s0:sa.s,s1:0})}
  const fin=new Map(),fset=(n,v)=>{if(!fin.has(n)||fin.get(n).c>v.c)fin.set(n,v)};
  for(const sb of SB){const e=X[sb.id],L=e.m.at(-1);fset(e.a,{sb,s0:0,c:sb.d*OFF+sb.s});if(!(e.f&1))fset(e.b,{sb,s0:L,c:sb.d*OFF+L-sb.s})}
  let best=Infinity,end=null;
  for(const sa of SA)for(const sb of SB)if(sa.id===sb.id&&(sb.s>=sa.s||!(X[sa.id].f&1))){const c=(sa.d+sb.d)*OFF+Math.abs(sb.s-sa.s);if(c<best){best=c;end={direct:1,sa,sb}}}
  const done=new Set();
  while(H.size){
   const [c,u]=H.pop();if(c>=best||c>lim)break;if(done.has(u))continue;done.add(u);
   const F=fin.get(u);if(F&&c+F.c<best){best=c+F.c;end={u,s0:F.s0,sb:F.sb}}
   for(const [id,dir] of G.out.get(u)||[]){const e=X[id],L=e.m.at(-1);relax(dir>0?e.b:e.a,c+L,{u,e:id,s0:dir>0?0:L,s1:dir>0?L:0})}
  }
  if(!end)return null;
  const pcs=[];let sa=end.sa;const sb=end.sb;
  if(end.direct)pcs.push(cut(X[sa.id],sa.s,sb.s));
  else{pcs.push(cut(X[sb.id],end.s0,sb.s));let u=end.u;for(;;){const p=prev.get(u);pcs.push(cut(X[p.e],p.s0,p.s1));if(p.sa){sa=p.sa;break}u=p.u}pcs.reverse()}
  const pts=[];let m=0;
  for(const pc of pcs)for(const q of pc){const z=[q[0]/1e5,q[1]/1e5],l=pts.at(-1);if(l){const d=hav({lat:l[0],lng:l[1]},{lat:z[0],lng:z[1]})*1000;if(d<.5)continue;m+=d}pts.push(z)}
  return{m,pts,off:[sa.d,sb.d]};
 }
 // A ride drawn along real roads. Routes are kept as points about 350 m apart (2 km for provincial buses), so a straight line
 // between them cuts corners; here each gap is replaced by the road between its two points.
 //  - Expressway first, for a gap with a point marked as on one (x[k]), and for a long gap (over TR_MAX) whose two points both sit
 //    right on one. A short gap between unmarked points is never tried here: Skyway runs above streets that jeeps use.
 //  - Streets next, for a gap up to TR_MAX km inside the street map, unless both its points are on an expressway (it would be
 //    drawn on the service road beside it).
 //  - The ride map for the rest, up to RIDE_MAX km: provincial buses on national highways, and jeeps in cities outside the street map.
 //  - A gap over RIDE_MAX km: its road from longgaps.json, first of all.
 //  - A gap keeps its straight line when none fits: it crosses the sea, a point is not on a road we have, or the road is much
 //    longer than the gap (a one-way street we would have to go around).
 // Returns {pts, at, n}: the new line, where each of the old points sits in it, and how many gaps were traced.
 // Used only when a step is shown close up (M.zoom) and in trip mode, so nobody downloads street tiles just to read a trip.
 // Points may sit up to TR_OFF m from the street (the 2015 stops are at the curb of wide avenues).
 const TR_MAX=1.5,TR_OFF=45;
 // The ride map takes the gaps the street map does not: longer ones up to RIDE_MAX km, and any with a point outside the street map.
 // A highway may be up to RIDE_K times its gap (mountain roads wind); only roads near a route are in the ride map, so a far detour cannot be drawn.
 const RIDE_MAX=3,RIDE_K=2;
 // Gaps over RIDE_MAX km (non-stop stretches of provincial buses) are too long to search on a phone: their roads are worked out ahead of
 // time by tools/commute/longgaps.py, about 420 of them in one 79 KB file, fetched once and only when such a gap is drawn.
 let lgP=null;const e5=p=>Math.round(p[0]*1e5)+','+Math.round(p[1]*1e5);
 const longGap=async(a,b)=>{const d=await(lgP||(lgP=fetch('/data/commute/longgaps.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(()=>{lgP=null;return null}))),l=d&&d.g[e5(a)+'>'+e5(b)];return l?dec(l).map(p=>[p[0]/1e5,p[1]/1e5]):null};
 // How near the expressway a point must be. X_ON, for a marked point and for both points of a long unmarked gap: route points taken
 // from OpenStreetMap sit within 8 m of it, the service road beside it is 20 m or more away, and the 2015 jeepney stops (at the curb,
 // 30 to 40 m off, service road or not) stay out, so those rides keep their straight lines. X_RAMP, for the unmarked point next to
 // a marked one: it may be at the foot of a ramp.
 // X_NAMED is for a marked point of a jeep whose name says it takes the expressway (rideX gives 2).
 const X_ON=15,X_RAMP=250,X_NAMED=80,rad=(v,sure)=>v===2?X_NAMED:v||!sure?X_ON:X_RAMP;
 async function trace(pts,x){
  const out=[pts[0]],at=[0],dm=(a,b)=>hav({lat:a[0],lng:a[1]},{lat:b[0],lng:b[1]})*1000;let n=0;
  const r5=q=>q.map(p=>[+p[0].toFixed(5),+p[1].toFixed(5)]);
  for(let k=1;k<pts.length;k++){
   const a=pts[k-1],b=pts[k],d=dm(a,b),xa=!!(x&&x[k-1]),xb=!!(x&&x[k]),far=d>TR_MAX*1000;let seg=null;
   if(d>RIDE_MAX*1000){const g=await longGap(a,b);if(g)seg=g}
   if(!seg&&d>30&&(xa||xb||far)&&xin(a)&&xin(b)){let r=null;const sure=xa||xb;
    try{r=await xroute(a,b,rad(x&&x[k-1],sure),rad(x&&x[k],sure),d*(sure?1.5:1.35)+(sure?400:250))}catch(e){}
    if(r&&r.pts.length>1&&r.m<=d*(sure?1.5:1.35)+(sure?300:200))seg=r5(r.pts)}
   if(!seg&&d>30&&!(xa&&xb)&&d<=RIDE_MAX*1000){let r=null,k=1.6;const A={lat:a[0],lng:a[1]},B={lat:b[0],lng:b[1]};
    try{if(!far&&await STREETS.covers(a)&&await STREETS.covers(b))r=await route(A,B,'ride',d*2+400);else{k=RIDE_K;r=await RIDES.route(A,B,'ride',d*k+400)}}catch(e){}
    if(r&&r.pts.length>3){const q=r.pts;if(dm(q[0],q[1])<=TR_OFF&&dm(q.at(-2),q.at(-1))<=TR_OFF&&r.m<=d*k+60)seg=r5(q.slice(1,-1))}}
   if(seg){out.push(...seg);n++}else out.push(b);
   at.push(out.length-1);
  }
  return{pts:out,at,n};
 }
 return{route,trace,xroute};
})();
// Swap the straight-line guesses for real street paths in the trips found, then update their times, fares and tags.
// Streets that fail to load leave the guess in place.
async function refine(res,o,A0,B0){
 await streets(res,o,A0,B0);
 // Second look. The search guesses a walk between two stops as 1.3 times the straight line. When the streets show such a
 // walk to be at least 250 m longer (Quirino Ave to Dr. Santos station: 630 m guessed, 1.1 km on foot), the trip built on
 // it may no longer be the best, and the better one was dropped inside the search. So plan again with the real
 // lengths of those walks (o.footReal) and add what turns up. Starmall Las Piñas to Metro Point Mall at rush hour: the
 // bus to PITX then LRT-1 now shows beside the jeep and the 15-minute walk to Dr. Santos station.
 // A walk to a train station that proves long tells us the other stops beside that station are farther than guessed
 // too (the same river, fence or highway is in the way), so their walks are stretched by the same ratio (footScale).
 // Up to two more looks, each only when new long walks show up.
 if(!o.again&&!(o.pref&&o.pref!=='fast')){
  const real=new Map(),scale=new Map(),key=j=>j.legs.map(l=>l.mode+':'+(l.route??'')+':'+l.from+'>'+l.to).join('|'),have=new Set(res.map(r=>key(r.j)));
  let look=res;
  for(let n=0;n<2;n++){
   let grew=0;
   for(const r of look)for(const l of r.j.legs)if(l.mode==='walk'&&l.from>=0&&l.to>=0&&l.km0!=null&&l.km>=l.km0+0.25&&!real.has(l.from+':'+l.to)){
    real.set(l.from+':'+l.to,l.km);real.set(l.to+':'+l.from,l.km);grew++;
    for(const st of [l.from,l.to])if(stops[st].line)scale.set(st,Math.max(scale.get(st)||1,l.km/l.km0))}
   if(!grew)break;
   const o2={...o,footReal:real,footScale:scale,again:1};
   let more=[];try{more=plan(A0,B0,o2).filter(r=>!have.has(key(r.j)))}catch(e){}
   if(!more.length)break;
   await streets(more,o2,A0,B0);for(const r of more)have.add(key(r.j));res=[...res,...more];look=more;
  }
 }
 for(const r of res){const j=r.j;j.fare=j.legs.reduce((s,l)=>s+l.fare,0);j.min=j.legs.reduce((s,l)=>s+l.min,0)}
 // a stop 400 m away as the crow flies can be 2 km or more on foot (around an expressway, a river or a gated village):
 // such trips are dropped when another one is left
 // so are trips that the street paths show to be roundabout
 const far=r=>r.j.legs.length>1&&r.j.legs.some(l=>l.mode==='walk'&&l.km>LONG_WALK)||oddTrip(r.j,A0,B0);
 if(res.some(r=>!far(r)))res=res.filter(r=>!far(r));
 // with a departure or arrival time, time the trips again (tricycle times follow the traffic at that hour)
 if(o.at!=null){for(const r of res)fitTime(r.j,o);res=alive(res)}
 // other "Unahin" choices keep plan()'s order and tags
 // street paths can turn a short transfer into a long walk (e.g. across SLEX): drop trips that became roundabout
 {const ok=res.filter(r=>!roundabout(r.j,A0,B0));if(ok.length)res=ok}
 return o.pref&&o.pref!=='fast'?tagFast(res):retag(res.map(r=>r.j));
}
// A change between two bays of one terminal is a walk inside the building. The street map has no paths in there, so it went around the
// block: 2.3 km from a provincial bus at PITX to the Carousel, 150 m away. Such a walk keeps the straight-line guess. [lat, lng, km]
const INDOOR=[[14.5105,120.9917,0.2]],indoor=p=>INDOOR.some(([lat,lng,r])=>hav(p,{lat,lng})<=r);
// the street paths of the walks and tricycle rides in these trips (km0 keeps the straight-line guess of a walk)
async function streets(res,o,A0,B0){
 const jobs=new Map();
 for(const r of res)for(const l of r.j.legs){
  if((l.mode!=='walk'&&l.mode!=='tri')||l.path)continue;
  const a=l.from===-1?A0:l.from===-2?B0:stops[l.from],b=l.to===-1?A0:l.to===-2?B0:stops[l.to];if(!a||!b||l.mode==='walk'&&indoor(a)&&indoor(b))continue;
  const k=l.mode+':'+a.lat+','+a.lng+'>'+b.lat+','+b.lng;if(!jobs.has(k))jobs.set(k,{a,b,mode:l.mode,legs:[]});jobs.get(k).legs.push(l);
 }
 await Promise.all([...jobs.values()].map(async J=>{
  let R=null;try{R=await ROADS.route(J.a,J.b,J.mode)}catch(e){}
  if(!R)return;
  const km=R.m/1000;
  for(const l of J.legs){
   l.path=R.pts;l.km0=l.km;l.km=km;
   if(l.mode==='walk'){l.min=mins('walk',km,o.tr);l.steps=R.steps}
   else{l.min=mins('tri',km,o.tr);l.fare=FARE.tri(km,o);
    // the main roads, longest first, so riders can check the driver's way
    const by=new Map();for(const p of R.roads)if(p.e.nm)by.set(p.e.nm,(by.get(p.e.nm)||0)+p.len);
    l.via=[...by].filter(x=>x[1]>150).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0])}
  }
 }));
}
// the same order and tags as plan(), worked out again after the times change; the planner's pick goes first, after the least-walking trip when there is one
function retag(L){
 if(!L.length)return[];
 const eff=j=>j.min+triN(j)*TRI_PEN+shortN(j)*SHORT_PEN+rankP(j)+walkP(j);
 const fast=L.reduce((a,b)=>eff(b)<eff(a)-0.5||(Math.abs(eff(b)-eff(a))<=0.5&&b.rides<a.rides)?b:a);
 const cheap=L.reduce((a,b)=>b.fare+b.min*.25<a.fare+a.min*.25?b:a);
 const few=L.filter(u=>u.min<=fast.min*1.35+10).sort((a,b)=>a.rides-b.rides||a.min-b.min)[0],lw=lessWalk(L,fast);
 return tagFast([...(lw?[lw]:[]),fast,...L.filter(j=>j!==fast&&j!==lw).sort((a,b)=>eff(a)-eff(b))].map(j=>({j,tags:[j===cheap||(j===fast&&cheap.sig===fast.sig)?'cheap':null,j===few&&few.sig!==fast.sig?'few':null,j===lw?'walk':null].filter(Boolean)})),1);
}

// ---------- Render ----------
const LBL=()=>({best:t('Mungkahi','Suggested'),fast:t('Pinakamabilis','Fastest'),cheap:t('Pinakamura','Cheapest'),few:t('Kaunting sakay','Fewest rides'),walk:t('Kaunting lakad','Least walking')});
const MODE={walk:['Lakad','var(--walk)'],jeep:['Jeep','var(--jeep)'],tri:['Tricycle','var(--tri)'],bus:['Bus','var(--bus)'],p2p:['P2P','var(--p2p)'],prov:['Provincial bus','var(--prov)'],uv:['UV Express','var(--uv)'],l1:['LRT-1','var(--l1)'],l2:['LRT-2','var(--l2)'],m3:['MRT-3','var(--m3)'],ferry:['Ferry','var(--ferry)']};
const fmtMin=m=>{m=shown5(m);return m<60?m+' min':Math.floor(m/60)+' '+t('oras','hr')+(m%60?' '+m%60+' min':'')};
let RES=[],cur=0,A=null,B=null,O={tr:'mod'},CLOSED=new Set();
// ---------- Depart at / arrive by ----------
// Each ride is timed with the traffic at the hour it starts, so a trip that leaves at 9 AM eases out of the rush as it goes.
const RAIL=/^(l1|l2|m3)$/;
function retime(j,start,o){
 let m=start;j.live=null;
 for(const l of j.legs){l.at=m;l.live=null;l.dep=l.shut=null;if(l.mode!=='walk'){const lv=o.fixed||trafficAt(m),est=mins(l.sm,l.km,lv,l.xkm),lt=o.fixed?null:liveMin(l,m,est);l.min=(lt?lt.min:est)+(lateNight(m)&&!RAIL.test(l.sm)?WAIT[l.sm]:0);l.late=!RAIL.test(l.sm)&&lateNight(m);
  // (off: the minutes the bus takes from its first stop to where you board, when that is along the way)
  // a bus with a timetable: the wait is the time to its next departure, not the usual guess; with no departure left it is shut
  const S=routes[l.route]&&routes[l.route].sch;if(S){const R=routes[l.route],off=l.b?R.cum[l.b]/SPEED.mod[l.sm]*60:0,D=schOn(S,m-off),x=(((m-off)%1440)+1440)%1440,d0=nextDep(S,m-off),dep=d0==null?null:d0+off;l.late=false;
   if(D&&!D.t){if(D.h&&(x<D.h[0]||x>D.h[1]))l.shut=true}   // only its hours are known: the usual guess for the wait
   else if(dep==null)l.shut=true;else{l.dep=dep;l.min=dep-m+Math.max(1,(lt?lt.min:est)-WAIT[l.sm]-XWAIT[lv])}}
  if(lt){l.live=lt.r;j.live=j.live||{km:0,slow:0};j.live.km+=l.km*lt.f;j.live.slow+=l.km*lt.f/lt.r}}m+=l.min}
 j.dep=start;j.arr=m;j.min=m-start;j.tr=o.fixed||trafficAt(start);
 if(j.live){j.live.r=j.live.km/j.live.slow;j.tr=window.CommuteTraffic.level(j.live.r)}
}
// Live traffic (assets/commute-traffic.js): a road ride that starts within the hour is timed with TomTom's speeds on its
// roads now. The points of a ride as [lat, lng]: its street path, else its stops.
const legPts=l=>l.path||(l.route!=null&&routes[l.route]?routes[l.route].s.slice(l.b,l.i+1).map(s=>[stops[s].lat,stops[s].lng]):null);
function liveMin(l,m,est){const T=window.CommuteTraffic;
 if(!T||RAIL.test(l.sm)||l.sm==='cr'||l.sm==='ferry'||Math.abs(m-nowWall())>60)return null; // trains, the busway and the ferry don't sit in traffic
 return T.minutes(legPts(l),mins(l.sm,l.km,'light',l.xkm),mins(l.sm,l.km,'mod',l.xkm),mins(l.sm,l.km,'heavy',l.xkm),est)}
// fetch the traffic on the shown trips' roads, then time them again
function liveRefresh(o,tok){const T=window.CommuteTraffic;if(!T||o.fixed||!RES.length||Math.abs(o.at-nowWall())>60)return null;
 return T.load(RES.flatMap(r=>r.j.legs.filter(l=>l.mode!=='walk'&&!RAIL.test(l.sm)&&l.sm!=='cr'&&l.sm!=='ferry').map(legPts))).then(n=>{
  if(!n||tok!==REF||!RES.length)return;const keep=RES[cur]&&RES[cur].j;RES.forEach(r=>fitTime(r.j,o));RES=alive(RES);
  if((!o.pref||o.pref==='fast')&&LATE!==tok)RES=retag(RES.map(r=>r.j));else tagFast(RES,!o.pref||o.pref==='fast');show(keep)}).catch(()=>{})}
// timing a trip again can find that a timetabled bus has no departure left: such trips go when others remain
const alive=res=>{const ok=res.filter(r=>!r.j.legs.some(l=>l.shut));return ok.length?ok:res};
const shutLeg=l=>{const R=l.route!=null?routes[l.route]:null;return R&&R.line&&HOURS[R.line]&&!trainRuns(R,l.b,l.at)?R.line:l.shut?R.name:null};
// Plan, then time every trip from the departure (or back from the arrival). If a train turns out to be closed when
// you would board it, plan again without that line.
// time a trip from the departure, or back from the arrival
function fitTime(j,o){if(o.when!=='arr'){retime(j,o.at,o);return}
 // with a timetabled bus the arrival jumps from one departure to the next: leave earlier until an earlier bus gets you there in
 // time, then as late as still catches that bus
 if(j.legs.some(l=>l.route!=null&&routes[l.route].sch)){let d=Math.floor((o.at-j.min)/5)*5;
  for(let n=0;n<12;n++){retime(j,d,o);if(j.legs.some(l=>l.shut)||j.arr<=o.at)break;
   // too late: be at the stop in time for the bus before this one; with no earlier bus that day, this trip cannot make it
   const l=j.legs.find(l=>l.dep!=null);if(!l){d-=Math.ceil((j.arr-o.at)/5)*5;continue}
   const S=schOn(routes[l.route].sch,l.dep),x=((l.dep%1440)+1440)%1440,prev=S.t.filter(y=>y<x).pop();
   if(prev==null){l.shut=true;break}
   d-=Math.ceil((l.at-(l.dep-x+prev-LEAD))/5)*5}
  const l=j.legs.find(l=>l.dep!=null);if(l&&!j.legs.some(l=>l.shut)){const slack=Math.floor((l.dep-LEAD-l.at)/5)*5;if(slack>0)retime(j,d+slack,o)}
  return}
 let d=o.at-j.min;for(let n=0;n<4;n++){retime(j,d,o);d-=j.arr-o.at}
 retime(j,Math.floor(d/5)*5,o)}
// no trip of this timetable within 6 hours after the departure (or before the arrival)
function noTrip(S,at,arr){
 const a=arr?at-360:at,z=a+360;
 for(const m of [a,z]){const D=schOn(S,m),d0=m-((m%1440)+1440)%1440;if(!D)continue;
  if(D.t?D.t.some(x=>d0+x>=a&&d0+x<=z):!D.h||d0+D.h[0]<=z&&d0+D.h[1]>=a)return false}
 return true;
}
// does a route of this name pass within 2 km of the start, and after that of the destination?
const goesWay=(n,A,B)=>routes.some(R=>{if(R.name!==n)return false;const i=R.s.findIndex(x=>hav(stops[x],A)<=2);return i>=0&&R.s.some((x,k)=>k>i&&hav(stops[x],B)<=2)});
function timePlan(A,B,o){
 const fit=j=>fitTime(j,o);
 // leave out from the start the timetabled buses with no trip left (or none at all that day), in either direction
 const closed=new Set(),run=new Set(),seen=new Set();let res=[];
 if(o.at!=null)for(const R of routes)if(R.sch&&!R.line){seen.add(R.name);if(!noTrip(R.sch,o.at,o.when==='arr'))run.add(R.name)}
 for(const n of seen)if(!run.has(n))closed.add(n);
 closed.pre=new Set(closed);   // not found while planning this trip: the page names them only when they go its way (goesWay)
 for(let n=0;n<6;n++){
  res=plan(A,B,{...o,closed});res.forEach(r=>fit(r.j));
  const shut=new Set();for(const r of res)for(const l of r.j.legs){const x=shutLeg(l);if(x)shut.add(x)}
  if(!shut.size)break;shut.forEach(x=>closed.add(x));
 }
 res=res.filter(r=>!r.j.legs.some(shutLeg));
 // a long wait for a timetabled bus can make that trip slower than the others: tag and order the trips again
 if((!o.pref||o.pref==='fast')&&res.some(r=>r.j.legs.some(l=>l.dep!=null)))res=retag(res.map(r=>r.j));
 return {res,closed};
}
const wallInput=m=>wallDate(m).toISOString().slice(0,16);
function readOpts(){
 const v=$('traffic').value,fixed=v==='auto'?null:v,when=$('when').value;let at=nowWall();
 const m=$('at').value.match(/^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)/);
 if(when!=='now'&&m)at=Date.UTC(+m[1],m[2]-1,+m[3],+m[4],+m[5])/60000;
 const avoid=new Set([...document.querySelectorAll('[data-cm-avoid]')].filter(c=>c.checked).map(c=>c.value));
 return {disc:$('pax').value==='disc',fixed,when,at,pref:$('pref').value,avoid,tr:fixed||trafficAt(when==='arr'?at-60:at)};
}
// unnamed stops: say which town or landmark they are near
const nearTown=p=>{let best=null,bd=4;for(const q of [...PLACES,...PROV_PLACES,...TOWNS]){const d=hav(p,{lat:q[1],lng:q[2]});if(d<bd){bd=d;best=q[0]}}return best?t('isang hintuan malapit sa ','a stop near ')+best:t('isang hintuan sa daang ito','a stop on this road')};
const termName=S=>{const m=nearTown(S),n=/^(isang hintuan malapit sa |a stop near )/.test(m)?m.replace(/^(isang hintuan malapit sa |a stop near )/,''):'';return t(`bus terminal sa ${S.name}${n?` (malapit sa ${n})`:''}`,`${S.name} bus terminal${n?` (near ${n})`:''}`)};
// A stop's name in two parts: the landmark people know it by, then the street (small). See "Landmarks" above.
const street=n=>{const p=n.replace(/ Intersection\b/i,'').split(', ');if(p.length>1&&/ City$|^Lungsod ng |^(Manila|San Pedro|Avenue)$/.test(p.at(-1)))p.pop();return p.join(', ')};
// two names for one place ("SM Fairview" and "SM City Fairview"): every word of the shorter one is in the longer one
const nameWords=n=>n.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\([^)]*\)/g,' ').split(/[^a-z0-9]+/).filter(w=>w&&!/^(the|of|ng|sa|city|station|terminal|bus|stop)$/.test(w));
const sameName=(a,b)=>{let x=nameWords(a),y=nameWords(b);if(x.length>y.length)[x,y]=[y,x];return !x.length||x.every(w=>y.includes(w))};
const LBL_MAX=60;
// a shorter name for the same landmark: another entry within 150 m whose words are all in this one's name ("SM Marikina" for "SM City Marikina")
const shortOf=m=>{if(m.sh!==undefined)return m.sh;let best=null;const a=Math.floor(m.lat/0.005),b=Math.floor(m.lng/0.005);
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(const q of marks.get((a+i)+':'+(b+j))||[]){
  if(q===m||q.name.length>=(best||m.name).length||nameWords(q.name).length<2||hav(m,q)>0.15||!sameName(q.name,m.name))continue;best=q.name}
 return m.sh=best};
const whereP=i=>{const S=stops[i];
 if(S.term&&S.name&&!/\s/.test(S.name))return[termName(S),''];
 if(S.line)return[S.name+(S.line==='CR'?t(' (Carousel stop)',' Carousel stop'):t(' station',' station')),''];
 if(S.term&&S.name)return[S.name,''];
 if(S.hub)return[t(S.hub[0],S.hub[1]),''];
 if(S.lm===undefined)S.lm=markNear(S);
 if(!S.lm)return[S.name||nearTown(S),''];
 // old stop names that begin with a shop or building ("Mercury Drug Store, MacArthur Highway") keep only the street part
 const st=street(S.name).split(', ').at(-1);
 // kind 0 is a train station or Carousel stop: this stop is the street beside it, not the platform
 const say=([m,d],n)=>(m.kind===0?t('tapat ng ','by '):d>0.12?t('malapit sa ','near '):'')+(n||m.name);
 // a mapped bus stop and a landmark both beside the stop: the bus stop's name, then the landmark in parentheses
 if(S.lm2===undefined)S.lm2=(S.lm[0].bs?markNear(S,m=>!m.bs):markNear(S,m=>m.bs))||null;
 const bus=S.lm[0].bs?S.lm:S.lm2,land=S.lm[0].bs?S.lm2:S.lm;
 // the same place under two names: keep the one that was nearer or better known
 const both=bus&&land&&!sameName(bus[0].name,land[0].name),one=both?bus:S.lm;
 // both names together must stay short on a phone (LBL_MAX letters): else a shorter name of the same landmark, else the bus stop alone
 let par='';
 if(both){const fit=n=>{const p=' ('+say(land,n).replace(/\s*\([^)]*\)/g,'')+')';return (say(bus)+p).length<=LBL_MAX?p:''};
  par=fit()||(shortOf(land[0])?fit(shortOf(land[0])):'')}
 return[say(one)+par,st.toLowerCase().includes(one[0].name.toLowerCase())?'':st]};
const where=i=>i===-1?A.name:i===-2?B.name:whereP(i).filter(Boolean).join(', ');
// Route names as shown: OSM's "(inbound)" and "Jeepney:" prefixes only confuse people
const rname=R=>R.name.replace(/^(Jeepney|Jeep|Bus Route|Bus):\s*/i,'').replace(/\s*\((inbound|outbound|northbound|southbound|eastbound|westbound|[a-z]+-bound)\)$/i,'');
const townOf=p=>{let best='',bd=6;for(const q of [...PROV_PLACES,...TOWNS,...PLACES]){const d=hav(p,{lat:q[1],lng:q[2]});if(d<bd){bd=d;best=q[0]}}
 return best.split(', ')[0]};
// ---------- Which way a ride is heading ----------
// A route's name lists both of its ends ("EDSA Shaw–Kalentong/JRC") and is the same in both directions, so the label for a
// ride names only the end it is going to. The ends are placed on the map from our place list, and from where the routes
// that share an end's name start and stop ("Pier South" is in 40 route names).
const END_FIX=[[/^rancisco\b/i,'Francisco'],[/\s*\((?:TP|ABC|LRT)\)/gi,''],[/\bEDSA\s*[\/.]?\s*Shaw(?:[\s.]+Central)?\b/i,'EDSA Shaw'],[/\bKalentong[\s\/]+JR[CU]\b/i,'Kalentong/JRC'],[/\bVito Cruz\b/i,'Vito Cruz'],
 [/^(?:EDSA\s*\/\s*(?:SM North|North Ave\.?)|EDSA North Ave|SM North|North EDSA)$/i,'North EDSA'],[/\bProj(?:ect|\.)?\s*(\d)/i,'Project $1'],[/\bPasay Rt?(?:o[tn]u?n?)?da\.?/i,'Pasay Rotonda'],
 [/\bSta\.?\s/i,'Santa '],[/\bSto\.?\s/i,'Santo '],[/^L\.?\s*Guinto$/i,'L. Guinto'],[/^Stop\s*(?:&|n'?)\s*Shop$/i,"Stop n' Shop"],[/^(?:Parañaque Integrated Terminal Exchange)$/i,'PITX'],[/^Munoz$/i,'Muñoz'],[/^Binan$/i,'Biñan'],[/^Las Pinas$/i,'Las Piñas']];
const ACR=/^(?:PITX|SM|UP|MCU|FTI|EDSA|NLET|SSS|PUC|PRC|LRT|MRT|MOA|BGC|VGC|QMC|NAIA|JR[CU]|GMA|SJDM|TP|II|III|IV|AFP|PNP|SSH|CCP|DBB|EPZA|SRITT|SMDC|NCC|CAA|CDO)$/;
// one end as shown: known spellings made the same, and no shouting ("BINANGONAN")
function endName(x){
 x=x.replace(/\s+/g,' ').replace(/^[\s,.–-]+|[\s,–-]+$/g,'');
 if(x.length>3&&x===x.toUpperCase())x=x.replace(/[^\s\/().-]+/g,w=>ACR.test(w)?w:w[0]+w.slice(1).toLowerCase());
 for(const [a,b] of END_FIX)x=x.replace(a,b);
 return x.trim();
}
const endKey=x=>x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
// the places a route's name lists, in the order written
function routeEnds(R){
 if(R.ends)return R.ends;
 let n=rname(R).replace(/^[^:–→]{1,40}:\s*/,'').replace(/\s*\((?:[a-z]+-?bound|e-jeep|via |Baguio\))[^)]*\)?/ig,'').replace(/\s*\bv[iv]+a\b.*$/i,'').replace(/\s+(?:UV Express|P2P|Loop)$/i,'');
 let a=n.split(/\s*(?:–|—|→|->|\s-\s)\s*/);
 // the 2015 list also writes "CUBAO-ROSARIO" and "Boni- Kalentong"; not "C-5" or "R-10", and not "Balic-Balic"
 if(a.length<2)a=n.replace(/\b([A-Z])-(\d)/gi,'$1\u2011$2').replace(/\b(Balic)-(Balic)\b/i,'$1\u2011$2').replace(/\b(Dagat)-(Dagatan)\b/i,'$1\u2011$2').split(/\s*-\s*/).map(x=>x.replace(/\u2011/g,'-'));
 return R.ends=a.map(endName).filter(x=>x.length>1);
}
// a name with nothing between its ends ("EDSA Shaw Quiapo"): split where both halves are places at opposite ends of the route
function splitEnds(R){
 const e=routeEnds(R);if(e.length!==1||R.split)return e;R.split=1;
 const w=e[0].split(' '),p=stops[R.s[0]],q=stops[R.s[R.s.length-1]],at=(x,c,km)=>endPoints(x).some(z=>hav(z,c)<km);
 for(let i=1;i<w.length;i++){const a=endName(w.slice(0,i).join(' ')),b=endName(w.slice(i).join(' '));
  if((at(a,p,2)&&at(b,q,5))||(at(a,p,5)&&at(b,q,2))||(at(a,q,2)&&at(b,p,5))||(at(a,q,5)&&at(b,p,2)))return R.ends=[a,b]}
 return e;
}
// name of an end -> the points it may stand for (made again when a regional pack adds routes)
let ENDS=null,endsN=-1;
function endPoints(name){
 if(endsN!==routes.length){
  endsN=routes.length;ENDS=new Map();const add=(k,p)=>{if(!ENDS.has(k))ENDS.set(k,[]);ENDS.get(k).push(p)};
  for(const [n,p] of places){const q=n.replace(/ \([^()]*\)$/,'').split(', ')[0],k=endKey(q);if(k.length<3)continue;add(k,p);if(/ city$/.test(k))add(k.slice(0,-5),p)}
  // where routes with this end meet: a point near the first or last stop of routes to two or more different other ends
  const by=new Map();
  for(const R of routes){if(R.line)continue;const e=routeEnds(R);if(e.length!==2)continue;
   e.forEach((x,i)=>{const k=endKey(x);if(!by.has(k))by.set(k,[]);by.get(k).push([endKey(e[1-i]),stops[R.s[0]],stops[R.s[R.s.length-1]]])})}
  for(const [k,L] of by){
   let best=null,bn=1;for(const [,p,q] of L)for(const c of [p,q]){const o=new Set();for(const [y,u,v] of L)if(hav(c,u)<0.8||hav(c,v)<0.8)o.add(y);if(o.size>bn){bn=o.size;best=c}}
   if(best)add(k,best)}
 }
 return ENDS.get(endKey(name))||[];
}
// the name shown, and the point it stands for (for tools/commute/check.py)
function headTo(l){return headAt(l)[0]}
function headAt(l){
 const R=routes[l.route],first=stops[R.s[0]],last=R.s[R.s.length-1],b=stops[R.s[l.b]];let to=last;
 // a loop, or a route that ends back near where you board: it goes out and comes back, so take the farthest point ahead
 const loop=hav(first,stops[last])<2;
 if(loop||hav(b,stops[last])<2){let bd=-1;for(let k=l.i;k<R.s.length;k++){const d=hav(b,stops[R.s[k]]);if(d>bd){bd=d;to=R.s[k]}}}
 const S=stops[to];if(S.line)return [S.name,S];
 const ends=splitEnds(R),dist=ends.map(x=>endPoints(x).reduce((m,p)=>{const d=hav(S,p);return d<m[0]?[d,p]:m},[Infinity,null]));
 let bi=-1;
 // only a place the ride does get closer to (a "Cubao–Parang" jeep boarded near Cubao is not heading to Cubao)
 dist.forEach(([d,p],i)=>{if(p&&d<8&&d<hav(b,p)-0.5&&(loop||d<hav(first,p))&&(bi<0||d<dist[bi][0]))bi=i});
 // one end is clearly the one behind you: the ride goes to the other
 if(ends.length===2){
  const back=i=>{const L=endPoints(ends[i]);return L.some(p=>hav(first,p)<1.5&&hav(S,p)>Math.max(0.6,2*hav(first,p)))},x=back(0),y=back(1);
  // (unless you board past that other end already: a "Marikina - SM Fairview" jeep boarded beyond Marikina is not heading to Marikina)
  if(x!==y){const o=x?1:0,po=dist[o][1];if(bi!==o&&(bi<0||dist[bi][0]>1.5)&&!(po&&dist[o][0]>=hav(b,po)))return [ends[o],dist[o][0]<3?dist[o][1]:S]}}
 if(bi>=0)return [ends[bi],dist[bi][1]];
 // "A → B" is written in the direction of travel
 if(to===last&&!R.back&&ends.length>1&&/→|->/.test(R.name))return [ends[ends.length-1],S];
 // otherwise: a long-haul bus's last terminal, or the town a provincial jeep is heading to
 if(R.lh&&S.name)return [endName(S.name.split(', ')[0]),S];
 if(R.lh||!inMM(S))return [townOf(S),S];
 // in Metro Manila, a landmark or train station by the last stop; the name of the street there would only confuse
 let nm='',bd=1;for(const q of PLACES){const d=hav(S,{lat:q[1],lng:q[2]});if(d<bd){bd=d;nm=q[0].replace(/ \(.*/,'')}}
 for(const [s,d] of near(S,bd))if(stops[s].line&&d<bd){bd=d;nm=stops[s].name}
 return [nm,S];
}
// Other routes of the same kind that also run from near where you board to near where you get off
function alsoRides(l){
 const R=routes[l.route],on=new Map(),seen=new Set([rname(R)]),out=[],r0=R.lh?1:0.3,r1=R.lh?1.5:0.3;
 for(const [s] of near(stops[l.from],r0))for(const [r,k] of byStop[s]){const Q=routes[r];if(Q.mode===R.mode&&canStop(s,Q)&&(!on.has(r)||k<on.get(r)))on.set(r,k)}
 for(const [s] of near(stops[l.to],r1))for(const [r,k] of byStop[s]){const Q=routes[r];if(!on.has(r)||k<=on.get(r)||!canStop(s,Q))continue;
  if(Q.mode==='prov'&&Q.cum[k]-Q.cum[on.get(r)]<MIN_PROV)continue;
  const n=rname(Q).replace(/^Route \S+:\s*/,'');if(!seen.has(n)&&!(Q.ref&&Q.ref===R.ref)){seen.add(n);out.push({ref:Q.ref||'',name:n})}}
 return out;
}
function legHTML(l){
 const [mn,c]=MODE[l.mode];
 // jeep, bus and tricycle legs outside Metro Manila: fare and time are rougher there
 const est=l.mode!=='walk'&&!(l.route!=null&&routes[l.route].line)&&[l.from,l.to].some(i=>i>=0&&!inMM(stops[i]));let what,detail,tag='';
 // a walk between two stops that go by one name (the two sides of the Bicutan stop, after a tricycle): say it is to where you board
 if(l.mode==='walk'){const same=l.from>=0&&l.to>=0&&where(l.from)===where(l.to);what=t(same?'Maglakad papunta sa sakayan sa ':'Maglakad papunta sa ',same?'Walk to the boarding point at ':'Walk to ')+esc(where(l.to));detail=t('mga ','about ')+Math.max(50,Math.round(l.km*1000/50)*50)+' m · '+fmtMin(l.min);
  if(l.steps&&l.steps.length>1)tag=`<details class="cm-steps"><summary>${t('Paano maglakad','Walking directions')} (${l.steps.length})</summary><ol>${l.steps.map(x=>`<li>${esc(t(x.tl,x.en))} <span>${x.m>=1000?(x.m/1000).toFixed(1)+' km':x.m+' m'}</span></li>`).join('')}<li>${t('Dumating sa ','Arrive at ')+esc(where(l.to))}</li></ol></details>`}
 else if(l.mode==='tri'){what=t(`Tricycle mula ${esc(where(l.from))} papunta sa ${esc(where(l.to))}`,`Tricycle from ${esc(where(l.from))} to ${esc(where(l.to))}`);detail=`${t('mga','about')} ${l.km.toFixed(1)} km${l.via&&l.via.length?' · '+t('dadaan sa ','via ')+l.via.map(esc).join(', '):''} · ${fmtMin(l.min)}`;tag='<div><span class="cm-tag">'+t('Bawat lungsod ang nagtatakda ng pamasahe sa tricycle. Tantiya lang ito.','Tricycle fares are set by each city. This is a guess.')+'</span></div>'}
 else if(!routes[l.route].line){const R=routes[l.route],kind=l.mode==='jeep'?(R.jt==='mod'?'Modern jeep':R.jt==='trad'?t('Tradisyonal na jeep','Traditional jeep'):'Jeep'):l.mode==='uv'?'UV Express':l.mode==='p2p'?'P2P bus':l.mode==='prov'?'Provincial bus':R.free?t('Libreng city bus','Free city bus'):'Bus';
  const hd=headTo(l);
  what=`${kind}${R.ref?' '+esc(R.ref):''}${hd?t(' papuntang ',' to ')+esc(hd):''}`;
  const on=where(l.from),off=where(l.to);
  const also=alsoRides(l);
  const two0=x=>{const k=x.lastIndexOf(', ');return k>0&&!/\/|^isang |^a stop /.test(x.slice(k+2))?`${esc(x.slice(0,k))} <small>${esc(x.slice(k+2))}</small>`:esc(x)};
  const two=(i,x)=>{if(i<0)return two0(x);const [m,s]=whereP(i),S=stops[i];return s?`${esc(m)} <small>${esc(s)}</small>`:S.hub||S.lm?esc(m):two0(m)};
  detail=`<span class="cm-bo"><b>${t('Sakay:','Board:')}</b> ${two(l.from,on)}</span><i class="cm-sep"> · </i>${off?`<span class="cm-bo"><b>${t('Baba:','Get off:')}</b> ${two(l.to,off)}</span><i class="cm-sep"> · </i>`:''}<span class="cm-km">${l.km.toFixed(1)} km · ${fmtMin(l.min)}</span>`;
  const D=R.sch?schOn(R.sch,l.dep!=null?l.dep:l.at!=null?l.at:nowWall()):null,schT=(D&&D.t&&l.dep!=null?'<span class="cm-tag">'+t(`Alis: mga ${fmtClock(l.dep)} (hintay mga ${fmtMin(l.dep-l.at)}). Dumating sa terminal ${LEAD} minuto bago umalis. Mga alis: ${D.t.map(x=>fmtClock(x+Math.round(l.b?R.cum[l.b]/SPEED.mod[l.sm]*60:0))).join(', ')}, ${dayNames(D.d)}. Puwedeng magbago; tingnan sa terminal.`,`Leaves about ${fmtClock(l.dep)} (about ${fmtMin(l.dep-l.at)} wait). Be at the terminal ${LEAD} minutes before it leaves. Departures: ${D.t.map(x=>fmtClock(x+Math.round(l.b?R.cum[l.b]/SPEED.mod[l.sm]*60:0))).join(', ')}, ${dayNames(D.d)}. Times can change; check at the terminal.`)+'</span> ':
   D&&!D.t&&D.h?'<span class="cm-tag">'+t(`Bumibiyahe mga ${fmtClock(D.h[0])} hanggang ${fmtClock(D.h[1])}, ${dayNames(D.d)}. Wala kaming eksaktong oras ng alis; hula lang ang hintay. Magtanong muna sa terminal.`,`Runs about ${fmtClock(D.h[0])} to ${fmtClock(D.h[1])}, ${dayNames(D.d)}. We have no exact departure times, so the wait is a guess. Ask at the terminal first.`)+'</span> ':
   l.mode==='p2p'&&!(R.sch&&l.dep!=null)?'<span class="cm-tag">'+t('Wala kaming nahanap na oras ng alis ng P2P na ito; hula lang ang hintay. Magtanong muna sa terminal.','We found no departure times for this P2P, so the wait is a guess. Ask at the terminal first.')+'</span> ':'');
  tag=R.src==='manual'?'<div>'+schT+'<span class="cm-tag">'+t('Idinagdag namin mula sa Google Maps (Dis. 2026). Tingnan ang signboard.','Added by us from Google Maps (Dec 2026). Check the signboard.')+'</span>'+(R.est?' <span class="cm-tag">'+estT(R)+'</span>':'')+(l.mode==='p2p'?' <span class="cm-tag">'+t('Sa terminal at itinakdang hintuan lang sumasakay','Boards only at terminals and set stops')+'</span>':l.mode==='prov'?' <span class="cm-tag">'+t('Sa Metro Manila, sa terminal lang sumasakay; sa probinsya, puwedeng pumara sa daan','In Metro Manila it boards only at terminals; in the provinces you can flag it down on the road')+'</span>':'')+'</div>':R.src==='osm'?'<div>'+schT+'<span class="cm-tag ok">'+t('Kasalukuyang ruta (OpenStreetMap, Dis. 2026)','Current route (OpenStreetMap, Dec 2026)')+'</span>'+(l.mode==='p2p'&&(!R.charge||R.est)?' <span class="cm-tag">'+estT(R)+'</span>':'')+(l.mode==='p2p'?' <span class="cm-tag">'+t('Sa terminal at itinakdang hintuan lang sumasakay','Boards only at terminals and set stops')+'</span>':l.mode==='prov'?' <span class="cm-tag">'+t('Sa Metro Manila, sa terminal lang sumasakay; sa probinsya, puwedeng pumara sa daan','In Metro Manila it boards only at terminals; in the provinces you can flag it down on the road')+'</span>':'')+'</div>':'<div><span class="cm-tag">'+t('Nasa 2015 route list lang. Tingnan ang signboard.','Only in the 2015 route list. Check the signboard.')+'</span></div>';
  if(R.src==='parasol')tag='<div><span class="cm-tag">'+t('Mula sa SafeTravelPH (sinundan gamit ang GPS, 2026). Tingnan ang signboard.','From SafeTravelPH (traced by GPS, 2026). Check the signboard.')+'</span></div>';
  else if(R.src==='lgu')tag='<div><span class="cm-tag">'+t('Mula sa listahan ng ruta ng LTFRB o ng LGU. Tantiya namin ang dinadaanan; tingnan ang signboard.','From an LTFRB or LGU route list. The path is our estimate; check the signboard.')+'</span></div>';
  else if(R.src==='rider')tag='<div><span class="cm-tag">'+t('Mula sa isang commuter (Dis. 2026). Tantiya namin ang dinadaanan; tingnan ang signboard.','From a commuter (Dec 2026). The path is our estimate; check the signboard.')+'</span></div>';
  else if(R.src==='lugar')tag='<div><span class="cm-tag">'+t('Mula sa route plan ng lungsod (Lugar.ph). Tantiya ang dinadaanan; tingnan ang signboard.','From the city\'s route plan (Lugar.ph). The path is estimated; check the signboard.')+'</span></div>';
  if(R.cum[R.s.length-1]-R.cum[l.i]>5&&!inMM(stops[l.to]))tag+='<div><span class="cm-tag ok">'+t('Hindi mo ito sasakyan hanggang dulo ng ruta.','You get off before the end of the route.')+'</span></div>';
  // route numbers as chips; routes with no number are only counted (their names are in "Detalye ng ruta")
  const withRef=also.filter(x=>x.ref),noRef=also.length-withRef.length,KIND=l.mode==='prov'?t('bus','buses'):l.mode==='jeep'?t('jeep','jeeps'):l.mode==='uv'?'UV Express':t('sasakyan','rides');
  const many=l.nfq>=5?`<div><span class="cm-tag ok">${t('Madalas ang dumadaan: maraming ruta ang puwede mong sakyan dito','Rides come often: many routes you can take pass here')}</span></div>`:'';
  const alsoH=many+(also.length?`<div class="cm-also"><span>${t('Puwede rin:','Also:')}</span> ${withRef.slice(0,6).map(x=>`<span class="cm-chip" title="${esc(x.name)}">${esc(x.ref)}</span>`).join('')}${withRef.length>6||noRef?`<span class="cm-more">${withRef.length?'+ ':''}${withRef.length>6?withRef.length-6+noRef:noRef} ${withRef.length?t('pa','more'):t('iba pang '+KIND,'other '+KIND)}</span>`:''}</div>`:'');
  if(l.mode==='jeep'&&!R.jt)tag+='<div><span class="cm-tag">'+t('Hindi nakalista kung tradisyonal o modern. Pamasahe ng tradisyonal ang ginamit; '+peso(fareR({...R,jt:'mod'},l.km,O))+' kung modern.','Not listed as traditional or modern. Traditional fare used; '+peso(fareR({...R,jt:'mod'},l.km,O))+' if it is a modern jeep.')+'</span></div>'
  // the departure, or that we have none, is said outside the details, where everybody sees it
  const depT=schT&&(D&&D.t&&l.dep!=null?`<div><span class="cm-tag ok">${t('Alis mga','Leaves about')} ${fmtClock(l.dep)} · ${t('hintay mga','wait about')} ${fmtMin(l.dep-l.at)}</span></div>`:`<div><span class="cm-tag">${t('Walang eksaktong oras ng alis. Magtanong muna sa terminal','No exact departure times. Ask at the terminal first')}</span></div>`);
  tag=depT+alsoH+`<details class="cm-rd"><summary>${t('Detalye ng ruta','Route details')}</summary><p class="cm-rn">${t('Ruta','Route')}: <q>${esc(rname(R))}</q></p>${also.length?`<p class="cm-rn">${t('Iba pang sakay','Other rides')}: ${also.map(x=>esc((x.ref?x.ref+' ':'')+x.name)).join(', ')}</p>`:''}${tag}</details>`;}
 else{const R=routes[l.route];what=esc(R.name);detail=`<span class="cm-bo"><b>${t('Sakay:','Board:')}</b> ${esc(where(l.from))}</span><i class="cm-sep"> · </i><span class="cm-bo"><b>${t('Baba:','Get off:')}</b> ${esc(where(l.to))}</span><i class="cm-sep"> · </i><span class="cm-km">${l.n} ${t('istasyon',l.n>1?'stops':'stop')} · ${l.km.toFixed(1)} km · ${fmtMin(l.min)}</span>`;
  if(l.mode==='l1'||l.mode==='l2'){const sj=FARE[l.mode](l.km,{...O,ticket:'sjt'});if(sj!==l.fare)tag='<div><span class="cm-tag ok">'+t(`Beep ${peso(l.fare)} · single journey ticket ${peso(sj)}`,`Beep card ${peso(l.fare)} · single journey ticket ${peso(sj)}`)+'</span></div>'}
  if(l.mode==='l1'||l.mode==='l2'||l.mode==='m3')tag=advLeg(l)+tag
  if(l.mode==='ferry')tag='<div><span class="cm-tag">'+t('Libre. Lunes hanggang Sabado, mga bawat oras mula 7 AM hanggang hapon; walang biyahe tuwing Linggo. Minsang naaantala o kinakansela (MMDA Pasig River Ferry sa Facebook).','Free. Monday to Saturday, about hourly from 7 AM to late afternoon; no Sunday trips. Trips are sometimes delayed or cancelled (MMDA Pasig River Ferry on Facebook).')+'</span></div>'}
 return `<li class="cm-leg ${l.mode}" style="--c:${c}"><div class="cm-rail"><i></i></div><div><span class="cm-mode">${l.mode==='walk'?t('Lakad','Walk'):mn}</span>${l.at!=null?`<span class="cm-at">${fmtClock(l.at)}</span>`:''}<h3>${what}</h3><p>${detail}</p>${tag}</div><div class="cm-fare">${l.fare?peso(l.fare):t('Libre','Free')}<small>${fmtMin(l.min)}</small>${est?`<em class="cm-est" title="${t('Tantiya: mas kaunti ang datos namin sa labas ng Metro Manila','Estimate: we have less data outside Metro Manila')}">${t('Tantiya','Estimate')}</em>`:''}</div></li>`;
}
function tripHTML(r,i){
 const j=r.j,TL=TRL(),L=LBL();
 const guess=j.legs.some(l=>l.mode==='tri'||(l.mode==='p2p'&&(!routes[l.route]?.charge||routes[l.route]?.est))||(l.mode==='jeep'&&!routes[l.route]?.jt));
 const T=['light','mod','heavy'].map(x=>[x,j.legs.reduce((s,l)=>s+(l.mode==='walk'?l.min:mins(l.sm,l.km,x,l.xkm)),0)]),mx=Math.max(...T.map(x=>x[1]));
 const on=j.tr||O.tr,lv=j.live&&j.dep!=null,mx2=Math.max(mx,lv?j.min:0),bars=(lv?`<div class="cm-tr on live"><span>${t('Ngayon (live)','Now (live)')}</span><b>${fmtMin(j.min)}</b><i style="width:${(j.min/mx2*100).toFixed(1)}%"></i></div>`:'')+T.map(([x,m])=>`<div class="cm-tr${x===on&&!lv?' on':''}"><span>${TL[x]}</span><b>${fmtMin(m)}</b><i style="width:${(m/mx2*100).toFixed(1)}%"></i></div>`).join('');
 const chips=j.legs.filter(l=>l.mode!=='walk').map(l=>{const R=routes[l.route];const nm=R&&R.line==='CR'?'Carousel':l.mode==='jeep'&&R&&R.jt==='mod'?'Modern jeep':l.mode==='jeep'&&R&&R.jt==='trad'?t('Tradisyonal na jeep','Traditional jeep'):MODE[l.mode][0];return `<span class="cm-mode" style="--c:${MODE[l.mode][1]}">${nm}</span>`}).join('<span class="cm-arr" aria-hidden="true">›</span>')||`<span class="cm-mode" style="--c:var(--walk)">${t('Lakad','Walk')}</span>`;
 const via=j.legs.filter(l=>l.route!=null&&!routes[l.route].line).map(l=>{const R=routes[l.route],hd=headTo(l);return esc((R.ref?R.ref+' ':'')+(hd?t((R.ref?'':MODE[l.mode][0]+' ')+'papuntang ',(R.ref?'':MODE[l.mode][0]+' ')+'to ')+hd:rname(R)))}).join(' › ');
 const tags=r.tags.map(k=>`<span class="cm-badge ${k}">${L[k]}</span>`).join('');
 return `<details class="cm-trip" data-i="${i}"${i===OPEN?' open':''}><summary>
  <div class="cm-sum"><div class="cm-sum-t">${i===0?'':`<span class="cm-alt">${t('Iba pang ruta','Other route')} ${i}</span>`}${tags}${advTrip(j)?`<span class="cm-badge warn">⚠ ${t('May aberya sa tren','Train disruption')}</span>`:''}</div>
  <div class="cm-sum-n"><b>${fmtMin(j.min)}</b><b>${peso(j.fare)}</b><span>${j.rides} ${t('sakay',j.rides===1?'ride':'rides')}</span>${j.dep!=null?`<span class="cm-when">${fmtClock(j.dep)} – ${fmtClock(j.arr)}</span>`:''}</div>
  <div class="cm-chips">${chips}</div>${via?`<div class="cm-via">${via}</div>`:''}</div></summary>
  <div class="cm-body"><p class="cm-sub">${lv?t(`Live na trapiko sa mga kalsada ng biyahe (${TL[on].toLowerCase()}), pag-alis nang ${fmtClock(j.dep)} · TomTom`,`Live traffic on this trip's roads (${TL[on].toLowerCase()}), leaving at ${fmtClock(j.dep)} · TomTom`):j.dep!=null?TL[on]+t(` sa pag-alis nang ${fmtClock(j.dep)}`,` when you leave at ${fmtClock(j.dep)}`):t('Oras sa','Time in')+' '+TL[on].toLowerCase()}${guess?t(' · may tantiya',' · includes estimates'):''}</p>
  <div class="cm-traffic" aria-label="${t('Oras ng biyahe ayon sa trapiko','Travel time by traffic')}">${bars}</div>
  <ol class="cm-legs">${j.legs.map(legHTML).join('')}</ol><div class="cm-end"><i></i><div>${esc(B.name)}</div></div>
  <div class="cm-share" role="group" aria-label="${t('Ibahagi ang biyaheng ito','Share this trip')}">${navigator.share?`<button type="button" data-share="native" data-i="${i}">${t('Ibahagi','Share')}</button>`:''}<button type="button" data-share="fb" data-i="${i}">Facebook</button><button type="button" data-share="copy" data-i="${i}">${t('Kopyahin ang link','Copy link')}</button><button type="button" data-share="text" data-i="${i}">${t('Kopyahin bilang comment','Copy as comment')}</button></div></div></details>`;
}
// ---------- Share a trip: link opens Commute Mo with the same start and destination ----------
const endParam=k=>{const p=pins[k];return p&&$(k).value===p.label?(p.share||'@'+p.lat.toFixed(5)+','+p.lng.toFixed(5)):$(k).value};
function shareURL(){const u=new URL(location.pathname,location.origin);u.searchParams.set('from',endParam('from'));u.searchParams.set('to',endParam('to'));return u.toString()}
function shareText(j){const sh=n=>n.replace(/^📍 /,'').split(/ \(|, /)[0];
 return t(`${sh(A.name)} papuntang ${sh(B.name)}: ${fmtMin(j.min)}, ${peso(j.fare)} (${j.legs.filter(l=>l.mode!=='walk').map(l=>MODE[l.mode][0]).join(' › ')||'lakad'}). Tingnan ang ruta sa Commute Mo:`,
  `${sh(A.name)} to ${sh(B.name)}: ${fmtMin(j.min)}, ${peso(j.fare)} (${j.legs.filter(l=>l.mode!=='walk').map(l=>MODE[l.mode][0]).join(' › ')||'walk'}). See the route on Commute Mo:`)}
// Share link: the report server keeps a short link for the trip (presyo-api.dunong.org/t/<id>) whose Facebook preview
// is a picture of this trip; tapping it opens Commute Mo with the same start and destination. If the server can't be
// reached in time, the plain Commute Mo link is shared instead.
const API=P.api||'https://presyo-api.dunong.org';
function tripGeo(j){
 const pt=i=>i===-1?[A.lat,A.lng]:i===-2?[B.lat,B.lng]:[stops[i].lat,stops[i].lng];
 const thin=a=>{if(a.length<=60)return a;const k=(a.length-1)/59,o=[];for(let n=0;n<60;n++)o.push(a[Math.round(n*k)]);return o};
 return j.legs.map(l=>[l.mode,thin(l.route!=null?routes[l.route].s.slice(l.b,l.i+1).map(s=>[stops[s].lat,stops[s].lng]):l.path||[pt(l.from),pt(l.to)]).map(q=>[+q[0].toFixed(5),+q[1].toFixed(5)])]);
}
const LINKS=new Map();
function shortLink(i){
 const j=RES[i].j,plain=shareURL();
 if(LINKS.has(j))return LINKS.get(j);
 const sh=n=>n.replace(/^📍 /,'').split(/ \(|, /)[0];
 const body={a:sh(A.name),b:sh(B.name),f:endParam('from'),t:endParam('to'),m:Math.round(j.min),p:j.fare,
  r:j.legs.filter(l=>l.mode!=='walk').map(l=>MODE[l.mode][0]).join(' › ')||t('Lakad','Walk'),l:t('tl','en'),g:tripGeo(j)};
 const ctl=new AbortController(),tm=setTimeout(()=>ctl.abort(),4000);
 const pr=fetch(API+'/api/trip',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:ctl.signal})
  .then(r=>r.ok?r.json():null).then(d=>{if(!d||!d.url)return plain;fetch(d.url+'.png',{mode:'no-cors'}).catch(()=>{});return d.url}).catch(()=>plain).finally(()=>clearTimeout(tm));
 pr.then(u=>{if(u===plain)LINKS.delete(j)});
 LINKS.set(j,pr);return pr;
}
// The whole route as plain text, for a Facebook comment where links get declined; the plain Commute Mo link goes last
function commentText(j){
 const sh=n=>n.replace(/^📍 /,'').split(/ \(|, /)[0],div=document.createElement('div');
 const steps=j.legs.map((l,k)=>{div.innerHTML='<ol>'+legHTML(l)+'</ol>';div.querySelectorAll('q').forEach(q=>q.replaceWith('“'+q.textContent+'”'));
  // a ride says where to board and where to get off ("Sakay: … · Baba: …"): without the stop to get off at, a reader
  // takes "Jeep 427 papuntang Baclaran" to mean riding all the way to Baclaran
  const what=div.querySelector('h3').textContent.trim(),bo=[...div.querySelectorAll('p .cm-bo')].map(x=>{x.querySelectorAll('small').forEach(m=>m.textContent=', '+m.textContent);return x.textContent.replace(/\s+/g,' ').replace(/ ,/g,',').trim()}).filter(Boolean);
  return `${k+1}. ${what}${bo.length?' ('+bo.join(' · ')+')':''} · ${fmtMin(l.min)}${l.fare?' · '+peso(l.fare):''}`});
 return [t(`${sh(A.name)} papuntang ${sh(B.name)}`,`${sh(A.name)} to ${sh(B.name)}`),
  t(`${fmtMin(j.min)} · ${peso(j.fare)} kabuuang pamasahe · ${j.rides} sakay`,`${fmtMin(j.min)} · ${peso(j.fare)} total fare · ${j.rides} ${j.rides===1?'ride':'rides'}`),'',
  ...steps,'',t('Tantiya lang ang oras at pamasahe. Ruta at mapa sa Commute Mo:','Times and fares are estimates. Route and map on Commute Mo:'),shareURL()].join('\n');
}
async function share(kind,i,btn){
 if(kind==='text'){const txt=commentText(RES[i].j),o=btn.textContent;
  try{await navigator.clipboard.writeText(txt);btn.textContent=t('Nakopya na. I-paste sa comment','Copied. Paste it in a comment');setTimeout(()=>btn.textContent=o,2500)}catch(e){window.prompt(t('Kopyahin:','Copy:'),txt)}return}
 const j=RES[i].j,text=shareText(j),link=shortLink(i);
 if(kind==='native'){const url=await link;try{await navigator.share({title:'Commute Mo',text,url})}catch(e){}return}
 if(kind==='fb'){const w=window.open('about:blank','_blank','width=640,height=560');const url=await link;const fb='https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(url);if(w){w.opener=null;w.location.href=fb}else location.href=fb;return}
 const done=()=>{const o=btn.textContent;btn.textContent=t('Nakopya na','Copied');setTimeout(()=>btn.textContent=o,2000)};
 // Safari only lets a page copy right after a tap, so the text is handed over as a promise while the link is made
 try{if(window.ClipboardItem&&navigator.clipboard.write){await navigator.clipboard.write([new ClipboardItem({'text/plain':link.then(u=>new Blob([text+' '+u],{type:'text/plain'}))})])}
  else{const url=await link;await navigator.clipboard.writeText(text+' '+url)}done()}
 catch(e){const url=await link;window.prompt(t('Kopyahin ang link:','Copy the link:'),text+' '+url)}
}
// Train lines left out because they are closed at that hour, and a late-night warning
function notes(){
 const out=[];
 const noBus=[...new Set([...CLOSED].filter(k=>!LINES[k]&&(!(CLOSED.pre&&CLOSED.pre.has(k))||A&&B&&goesWay(k,A,B))).map(k=>k.replace(/ \((in|out|north|south)bound\)$/,'')))],shutL=[...CLOSED].filter(k=>LINES[k]);
 if(noBus.length)out.push(t(`Wala nang biyahe ang ${noBus.join(', ')} sa araw o oras na iyan, kaya hindi ito isinama.`,`${noBus.join(', ')} has no more trips on that day or at that hour, so it is left out.`));
 if(shutL.length){const H=shutL.map(k=>LINES[k].name).join(', ');const tr=shutL.some(k=>k!=='PRF'),fe=CLOSED.has('PRF');out.push(t(`Sarado na ang ${H} sa oras na iyan, kaya hindi ito isinama.`+(tr?' Karaniwang tumatakbo ang tren mula mga 4:30 o 5 AM hanggang 9 o 11 PM.':'')+(fe?' Lunes hanggang Sabado lang ang Pasig River Ferry, mula 7 AM hanggang mga 5:30 PM.':''),`${H} ${shutL.length>1?'are':'is'} closed at that hour, so it is left out.`+(tr?' Trains usually run from about 4:30 or 5 AM to 9 to 11 PM.':'')+(fe?' The Pasig River Ferry runs Monday to Saturday only, from 7 AM to about 5:30 PM.':'')))}
 if(RES.some(r=>r.j.legs.some(l=>l.late)))out.push(t('Mula 11 PM hanggang 4 AM, kaunti ang jeep at bus kaya mas matagal ang hintay. Dinoble namin ang oras ng paghihintay.','From 11 PM to 4 AM fewer jeeps and buses run, so waits are longer. We doubled the waiting time.'));
 // outside Metro Manila our route data is thinner: say so on any trip that leaves it
 if(RES.length&&A&&B&&(!inMM(A)||!inMM(B)))out.push(t('Mas kaunti ang datos namin sa labas ng Metro Manila. Baka may kulang na jeep o bus, o luma na ang ruta, at tantiya lang ang oras at pamasahe. Magtanong sa terminal o sa driver, at tingnan ang signboard.','We have less route data outside Metro Manila. Some jeeps or buses may be missing or out of date, and times and fares are estimates. Ask at the terminal or the driver, and check the signboard.')+` <button type="button" class="cm-linkbtn" data-cm-missing>${t('Alam mo ang tamang ruta? I-report mo','Know the right route? Report it')}</button>`);
 return out.map(x=>`<p class="cm-note">${x}</p>`).join('');
}
// ---------- Train status and advisories: from the LRTA, LRMC and DOTr MRT-3 pages, read by the report server ----------
// the provincial note's report button opens the same form as "Kulang na ruta" under the results
document.addEventListener('click',e=>{if(e.target.closest('[data-cm-missing]')){const b=document.querySelector('.ct-missing button');if(b)b.click()}});
let ADV=null;
const mnlTime=ms=>new Date(ms).toLocaleTimeString(t('fil-PH','en-PH'),{timeZone:'Asia/Manila',hour:'numeric',minute:'2-digit'});
const mnlDate=ms=>new Date(ms).toLocaleDateString(t('fil-PH','en-PH'),{timeZone:'Asia/Manila',month:'short',day:'numeric'});
const ADV_LBL=()=>({ok:t('Walang abiso','No notices'),notice:t('May abiso','Notice'),alert:t('May aberya','Disruption'),unknown:t('Hindi ma-check ngayon','Can\'t check now'),
 off:t('Suspendido sa Metro Manila','Suspended in Metro Manila'),cr:t('Walang live na abiso','No live notices')});
function advOps(o){if(!o)return'';const b=[];
 if(o.trains!=null)b.push(t(`${o.trains} tren ang tumatakbo`,`${o.trains} trains running`));
 if(o.headway)b.push(t('bawat ','every ')+esc(o.headway));
 b.push(o.crowd?t('may crowd control ngayon','crowd control in effect'):t('walang crowd control','no crowd control'));
 return `<p class="cm-adv-ops">${b.join(' · ')} <a href="${esc(o.url)}" target="_blank" rel="noopener">(LRTA, ${mnlTime(o.at)})</a></p>`}
function advItemHTML(x){return `<li class="${x.kind}"><a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title)}</a> <small>${mnlDate(x.at)}</small>${x.text?`<br><span>${esc(x.text)}</span>`:''}</li>`}
function advPanel(){
 const el=$('status');if(!el)return;
 if(!ADV){el.innerHTML=`<p class="tiny">${t('Hindi ma-load ang lagay ng tren ngayon. Tingnan ang opisyal na page ng','Can\'t load train status right now. See the official pages of')} <a href="https://www.lrta.gov.ph/category/news/" target="_blank" rel="noopener">LRTA</a>, <a href="https://lrmc.ph/category/company-news/" target="_blank" rel="noopener">LRMC</a>, <a href="https://dotrmrt3.gov.ph/news" target="_blank" rel="noopener">MRT-3</a>.</p>`;return}
 const Lb=ADV_LBL(),L=ADV.lines;
 const row=k=>{const x=L[k];if(!x)return'';const st=k==='cr'&&x.status==='unknown'?'cr':x.status,cls=st==='cr'?'unknown':st;
  const body=k==='pnr'?`<p>${t('Walang biyahe ang PNR sa Metro Manila mula 2024 dahil sa paggawa ng NSCR. Hindi ito kasama sa mga ruta.','PNR has run no Metro Manila trains since 2024 because of NSCR construction. It is not used in routes.')} <a href="${esc(x.src)}" target="_blank" rel="noopener">pnr.gov.ph</a></p>`
   :k==='cr'?`<p>${t('Sa Facebook lang naglalabas ng abiso ang DOTr at MMDA para sa EDSA Carousel, kaya wala kaming live na status nito.','DOTr and MMDA post EDSA Carousel notices only on Facebook, so we have no live status for it.')} <a href="${esc(x.src)}" target="_blank" rel="noopener">dotr.gov.ph</a></p>`
   :advOps(x.ops)+(x.items.length?`<ul class="cm-adv-list">${x.items.map(advItemHTML).join('')}</ul>`:'')+`<p class="tiny">${x.checked?t('Na-check ','Checked ')+mnlTime(x.checked)+(x.stale?t(' (hindi ma-check ngayon; huling nakuha)',' (can\'t reach the page now; last copy)'):''):t('Hindi ma-check ang page ngayon.','Can\'t reach the page right now.')} · <a href="${esc(x.src)}" target="_blank" rel="noopener">${esc(x.by)}</a></p>`;
  return `<details class="cm-adv ${cls}" data-line="${k}"${x.status==='alert'?' open':''}><summary><span class="cm-mode" style="--c:${MODE[k]?MODE[k][1]:k==='cr'?'var(--bus)':'var(--walk)'}">${esc(x.name)}</span> <b class="cm-adv-st">${Lb[st]}</b>${x.ops&&x.ops.trains!=null?`<small class="cm-adv-n">${t(`${x.ops.trains} tren ang tumatakbo`,`${x.ops.trains} trains running`)}</small>`:''}</summary>${body}</details>`};
 el.innerHTML=['l1','l2','m3','cr','pnr'].map(row).join('')+`<p class="tiny">${t('Mula sa opisyal na website ng LRTA, LRMC at DOTr MRT-3, tuwing 10 minuto. Kadalasang sa Facebook unang lumalabas ang biglaang aberya, kaya puwedeng mahuli ito.','From the official LRTA, LRMC and DOTr MRT-3 websites, every 10 minutes. Sudden breakdowns are often posted first on Facebook, so this can lag behind.')}</p>`;
}
// on a train leg: the line's disruption, or a notice for today
function advLeg(l){
 const x=ADV&&ADV.lines[l.mode];if(!x)return'';
 const hit=x.items.filter(i=>i.kind==='alert'||(i.kind==='notice'&&i.today));
 let s=hit.map(i=>`<div><a class="cm-tag ${i.kind==='alert'?'bad':''}" href="${esc(i.url)}" target="_blank" rel="noopener">${i.kind==='alert'?'⚠ ':''}${esc(i.title)}</a></div>`).join('');
 if(x.ops&&x.ops.crowd)s+=`<div><a class="cm-tag" href="${esc(x.ops.url)}" target="_blank" rel="noopener">${t('May crowd control sa LRT-2 ngayon','LRT-2 crowd control in effect')}</a></div>`;
 return s}
const advTrip=j=>!!ADV&&j.legs.some(l=>ADV.lines[l.mode]&&ADV.lines[l.mode].items.some(i=>i.kind==='alert'));
function loadAdv(){
 const ctl=new AbortController(),tm=setTimeout(()=>ctl.abort(),12000);
 fetch(API+'/api/advisories',{signal:ctl.signal}).then(r=>r.ok?r.json():null).then(d=>{ADV=d&&d.lines?d:null;advPanel();if(RES.length&&ADV)show(RES[cur]&&RES[cur].j)})
  .catch(()=>{ADV=null;advPanel()}).finally(()=>clearTimeout(tm))}
let OPEN=0,REF=0,CHK=false,LATE=0;const CHK_MAX=5000;
function show(keep){
 OPEN=Math.max(0,RES.findIndex(r=>r.j===keep));
 $('out').classList.toggle('cm-checking',CHK);
 $('out').innerHTML=(CHK?`<p class="cm-chk" role="status">${t('Sinusuri pa ang lakad at trapiko sa totoong kalsada… Sandali lang bago magsimula.','Still checking the walks and traffic on real streets… One moment before you start.')}</p>`:'')+notes()+RES.map(tripHTML).join('')+`<p class="tiny">${t('Kasama sa oras ang paghihintay at paglalakad. Tantiya namin ang bilis sa trapiko; ang tren ay bumabagal lang dahil sa mas mahabang pila. Beep card ang pamasahe sa tren.','Times include waiting and walking. Traffic speeds are our estimates; trains are only slowed by longer queues. Train fares are for a beep card.')}</p>`;
$('out').querySelectorAll('[data-share]').forEach(b=>{b.addEventListener('pointerdown',()=>shortLink(+b.dataset.i),{passive:true});b.addEventListener('click',()=>share(b.dataset.share,+b.dataset.i,b))});
 $('out').querySelectorAll('details.cm-trip').forEach(d=>d.addEventListener('toggle',()=>{if(d.open){cur=+d.dataset.i;M.route(RES[cur].j)}}));
 // Every step can be tapped to see that part of the trip on the map (M.zoom); tapping it again, or "Buong biyahe" on the map,
 // shows the whole trip. The small "Mapa" button is added here, not in legHTML, so shared text and trip mode stay as they are.
 $('out').querySelectorAll('details.cm-trip').forEach(d=>d.querySelectorAll('ol.cm-legs>li.cm-leg').forEach((li,k)=>{
  const f=li.querySelector('.cm-fare');if(f)f.insertAdjacentHTML('beforeend',`<button type="button" class="cm-see" aria-label="${t('Ipakita ang hakbang na ito sa mapa','Show this step on the map')}">${t('Mapa','Map')}</button>`);
  li.addEventListener('click',e=>{const b=e.target.closest('button');
   if(b&&!b.classList.contains('cm-see')||e.target.closest('a,input,select')||e.target.closest('details')!==d||(!b&&String(getSelection())))return;
   const i=+d.dataset.i;if(cur!==i){cur=i;M.route(RES[i].j)}
   M.zoom(li.classList.contains('on')?null:k,li)})}));
 cur=OPEN;M.route(RES[cur]&&RES[cur].j);
}

// ---------- Map: tap to pin the start and destination, and see the route ----------
// Street map from OpenStreetMap's tiles (credit on the map). Leaflet is in /assets/leaflet/.
const pins={from:null,to:null};
const pick=id=>{unsure=0;const v=$(id).value,p=pins[id];if(p&&v===p.label)return[p.label,p];const m=v.match(/^@(-?\d+\.\d+),(-?\d+\.\d+)$/);if(m){M.pin(id,+m[1],+m[2]);return[pins[id].label,pins[id]]}return find(v)};
const HEX={walk:'#8a8f99',jeep:'#c0392b',tri:'#d26a00',bus:'#1d5aa6',uv:'#0f7f7f',p2p:'#5b4bb7',prov:'#8a5a14',l1:'#2a8a45',l2:'#7b3fa0',m3:'#b88a00',ferry:'#0a6fa8'};
const M=(()=>{
 const el=document.getElementById('c-map');const noop={set(){},fit(){},route(){},zoom(){},me(){},show(){},unask(){},ask(k,typed,r,alts,many,yes){yes(r)},pin(k,lat,lng){const label='📍 '+lat.toFixed(4)+', '+lng.toFixed(4);pins[k]={name:label.slice(3),label,lat,lng};$(k).value=label}};
 if(!el||!window.L)return noop;
 const L=window.L;let next='from';
 const map=L.map(el,{center:[14.58,121.02],zoom:11,minZoom:6,maxZoom:18,scrollWheelZoom:false,dragging:!(window.matchMedia&&matchMedia('(pointer:coarse)').matches)});
 // on touch screens one finger scrolls the page; two fingers pinch and move the map
 map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
 window.CmBasemap(map);
 const icon=k=>L.divIcon({className:'cm-pin-w',html:`<span class="cm-pin ${k}"><i>${k==='from'?'A':'B'}</i></span>`,iconSize:[34,34],iconAnchor:[17,34]});
 const mk={},layer=L.layerGroup().addTo(map);
 // the trip's lines, one per step, so a step can be shown alone (zoom); ends marks where the chosen step starts and stops
 let lines=[],all=[],back=null,shown=null;const ends=L.layerGroup().addTo(map),traced=new Map();
 // buttons on the map while one step is shown: the whole trip again, and back down to the step that was tapped
 const ctl=L.control({position:'topright'});
 ctl.onAdd=()=>{const d=L.DomUtil.create('div','cm-zoomctl');d.hidden=true;d.innerHTML='<button type="button" data-z="all"></button><button type="button" data-z="back"></button>';
  L.DomEvent.disableClickPropagation(d);   // a tap here must not drop a pin
  d.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const li=back;if(b.dataset.z==='all')zoom(null);if(b.dataset.z==='back'&&li)li.scrollIntoView({behavior:'smooth',block:'center'})});return d};
 ctl.addTo(map);
 function zoom(k,li){
  if(!lines.length)return;if(k!=null&&!lines[k])k=null;
  document.querySelectorAll('.cm-leg.on').forEach(x=>x.classList.remove('on'));ends.clearLayers();
  lines.forEach((p,i)=>p.setStyle({opacity:k==null||i===k?.9:.25,weight:p.options.w0+(i===k?3:0)}));
  const box=ctl.getContainer();box.hidden=k==null;back=k==null?null:li||null;
  if(k==null){if(all.length)map.fitBounds(L.latLngBounds(all).pad(.15),{maxZoom:16});return}
  const p=lines[k],ll=p.getLatLngs();p.bringToFront();if(li)li.classList.add('on');
  for(const q of [ll[0],ll.at(-1)])L.circleMarker(q,{radius:7,color:p.options.color,weight:4,fillColor:'#fff',fillOpacity:1,interactive:false}).addTo(ends);
  box.querySelector('[data-z=all]').textContent=t('Buong biyahe','Whole trip');const bk=box.querySelector('[data-z=back]');bk.textContent=t('↓ Balik sa hakbang','↓ Back to the step');bk.hidden=!li;
  map.fitBounds(L.latLngBounds(ll).pad(.05),{maxZoom:17,paddingTopLeft:[16,104],paddingBottomRight:[16,28]});   // room for the two buttons at the top
  // seen close up, a ride follows the real streets (ROADS.trace): the line is redrawn when the street tiles arrive
  const l=shown&&shown.legs[k],R=l&&l.route!=null?routes[l.route]:null,key=R&&!R.line?l.route+':'+l.b+':'+l.i:null;
  if(key&&!traced.has(key)){const j0=shown;
   const ids=R.s.slice(l.b,l.i+1);
   ROADS.trace(ids.map(s=>[stops[s].lat,stops[s].lng]),rideX(R,ids)).then(r=>{if(!r.n)return;traced.set(key,r.pts);if(shown===j0&&lines[k])lines[k].setLatLngs(r.pts)}).catch(()=>{})}
  const r=el.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)el.scrollIntoView({behavior:'smooth',block:'center'});
 }
 const btns=[...document.querySelectorAll('[data-cm-pin]')];
 const mode=k=>{next=k;btns.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.cmPin===k)))};
 btns.forEach(b=>b.addEventListener('click',()=>mode(b.dataset.cmPin)));
 // name a dropped pin after the closest landmark (within 400 m), else a named stop within 1.5 km; nearer than that a far stop's name misleads
 const nearName=ll=>{const p={lat:ll.lat,lng:ll.lng};let best=null,bd=0.4;for(const o of places){const q=o[1];if(q.lat==null||/^📍/.test(o[0]))continue;const d=hav(p,q);if(d<bd){bd=d;best=o[0]}}
  if(best)return best.split(', ')[0];if(!stops.length)return'';const n=near(p,1.5).find(([s])=>stops[s].name);return n?stops[n[0]].name:''};
 let meC=null,meD=null;
 const me=(lat,lng,acc,fit)=>{if(meC){meC.remove();meD.remove();meC=meD=null}if(lat==null)return;
  meC=L.circle([lat,lng],{radius:acc,color:'#1a73e8',weight:1,fillColor:'#1a73e8',fillOpacity:.12,interactive:false}).addTo(map);
  meD=L.marker([lat,lng],{icon:L.divIcon({className:'cm-pin-w',html:'<span class="cm-me"></span>',iconSize:[16,16],iconAnchor:[8,8]}),interactive:false,keyboard:false,zIndexOffset:-100}).addTo(map);
  if(fit)map.fitBounds(meC.getBounds(),{maxZoom:17})};
 // A guessed place: a card under the two boxes asks whether this is the place meant. The card has its own small map, zoomed in
 // on the pin, so the page does not have to jump down to the big map. Dragging the pin or tapping the small map answers it too
 // (the pin is then the person's own), and up to three other close matches can be picked with one tap.
 const card=document.createElement('div');card.className='cm-ask';card.hidden=true;card.setAttribute('role','group');card.setAttribute('aria-live','polite');
 const ft=$('from').closest('.cm-ft');ft.parentNode.insertBefore(card,ft.nextSibling);
 const mel=document.createElement('div');mel.className='cm-ask-map';
 let asking=null,mini=null,mpin=null,mk0=null;
 const unask=()=>{card.hidden=true;asking=null};
 function small(k,ll){
  if(!mini){mini=L.map(mel,{center:ll,zoom:17,minZoom:6,maxZoom:18,scrollWheelZoom:false,dragging:!(window.matchMedia&&matchMedia('(pointer:coarse)').matches)});
   mini.attributionControl.setPrefix('');window.CmBasemap(mini);
   mini.on('click',e=>{const q=mk0;drop(q,e.latlng);if(both())go()})}
  if(mpin)mpin.remove();mk0=k;
  mpin=L.marker(ll,{icon:icon(k),draggable:true,keyboard:false}).addTo(mini);
  mpin.on('dragend',()=>{const q=mk0;drop(q,mpin.getLatLng());if(both())go()});
  mini.invalidateSize();mini.setView(ll,17,{animate:false});
 }
 function ask(k,typed,r,alts,many,yes,no){
  const key=k+'|'+typed+'|'+r[0];if(asking===key)return;   // already on screen: the card is not drawn again under a finger about to tap it
  const p=r[1],ll=[p.lat,p.lng];put(k,ll);mode(k);map.setView(ll,16);asking=key;
  card.innerHTML=`<p class="cm-ask-q"><b class="cm-pin ${k}">${k==='from'?'A':'B'}</b> <span>${t('Ito ba ang','Is this')} “${esc(typed)}”?</span></p><p class="cm-ask-n">${esc(r[0])}</p>`+
   (many?`<p class="tiny">${t('Maraming lugar na ganito ang pangalan. Kung iba ang hanap mo, idagdag ang kalye, barangay o lungsod.','Many places have this name. If you meant another one, add the street, barangay or city.')}</p>`:'')+
   `<div class="cm-ask-slot"></div><p class="tiny">${t('Kung mali ang puwesto, i-drag ang pin o i-tap ang tamang lugar sa mapa.','If the spot is wrong, drag the pin or tap the right place on the map.')}</p>`+
   `<div class="cm-ask-b"><button type="button" class="y">${t('Oo, tama','Yes, correct')}</button><button type="button" class="n">${t('Hindi, iba ang hanap ko','No, I meant another place')}</button></div>`+
   (alts.length?`<div class="cm-ask-alt"><p class="tiny">${t('O baka ito:','Or maybe this:')}</p>${alts.map((o,i)=>`<button type="button" data-alt="${i}">${esc(o[0])}</button>`).join('')}</div>`:'');
  card.querySelector('.cm-ask-slot').replaceWith(mel);
  card.querySelector('.y').onclick=()=>{unask();yes(r)};
  card.querySelector('.n').onclick=()=>{unask();if(mk[k]){mk[k].remove();delete mk[k]}no()};
  card.querySelectorAll('[data-alt]').forEach(b=>b.onclick=()=>{const o=alts[+b.dataset.alt];unask();put(k,[o[1].lat,o[1].lng]);yes(o)});
  card.hidden=false;small(k,ll);card.scrollIntoView({behavior:'smooth',block:'nearest'});
 }
 // a place that needs no asking: its pin goes on the map, which moves to it (to both pins once there are two)
 function show(k,p){
  const at=mk[k]&&mk[k].getLatLng();if(at&&Math.abs(at.lat-p.lat)<1e-6&&Math.abs(at.lng-p.lng)<1e-6)return;
  put(k,[p.lat,p.lng]);if(mk.from&&mk.to)map.fitBounds(L.latLngBounds([mk.from.getLatLng(),mk.to.getLatLng()]).pad(.25),{maxZoom:15});else map.setView([p.lat,p.lng],16);
 }
 function drop(k,ll){
  unask();
  if(k==='from')me(null);
  const nm=nearName(ll);
  const label='📍 '+(nm?t('Malapit sa ','Near ')+nm:ll.lat.toFixed(4)+', '+ll.lng.toFixed(4));
  pins[k]={name:label.slice(3),label,lat:ll.lat,lng:ll.lng};
  $(k).value=label;put(k,ll);
 }
 function put(k,ll){
  if(mk[k])mk[k].setLatLng(ll);
  else{mk[k]=L.marker(ll,{icon:icon(k),draggable:true,keyboard:false,title:k==='from'?t('Mula','From'):t('Papunta','To')}).addTo(map);
   mk[k].on('dragend',()=>{drop(k,mk[k].getLatLng());if(both())go()})}
 }
 const both=()=>$('from').value.trim()&&$('to').value.trim();
 map.on('click',e=>{const k=next;drop(k,e.latlng);mode(k==='from'?'to':'from');if(both())go()});
 return{
  set(k,p){put(k,[p.lat,p.lng])},
  ask,unask,show,
  pin(k,lat,lng){drop(k,L.latLng(lat,lng))},
  me,
  fit(){const ms=Object.values(mk);if(ms.length)map.fitBounds(L.latLngBounds(ms.map(m=>m.getLatLng())).pad(.25),{maxZoom:15})},
  route(j){
   layer.clearLayers();ends.clearLayers();lines=[];all=[];back=null;ctl.getContainer().hidden=true;
   document.querySelectorAll('.cm-leg.on').forEach(x=>x.classList.remove('on'));shown=j||null;if(!j)return;
   const pt=i=>i===-1?[A.lat,A.lng]:i===-2?[B.lat,B.lng]:[stops[i].lat,stops[i].lng];
   for(const l of j.legs){
    let ll;
    if(l.route!=null){const R=routes[l.route];ll=traced.get(l.route+':'+l.b+':'+l.i)||R.s.slice(l.b,l.i+1).map(s=>[stops[s].lat,stops[s].lng])}
    else ll=l.path||[pt(l.from),pt(l.to)];
    all.push(...ll);
    const w0=l.mode==='walk'?4:6;
    lines.push(L.polyline(ll,{interactive:false,color:HEX[l.mode]||'#1d5aa6',weight:w0,w0,opacity:.9,dashArray:l.mode==='walk'?'4 8':null}).addTo(layer));
   }
   if(all.length)map.fitBounds(L.latLngBounds(all).pad(.15),{maxZoom:16});
  },
  zoom,
  inval(){map.invalidateSize()}
 };
})();

// ---------- "Use my location": fills A from the phone's GPS ----------
// Phones in Metro Manila get 5-20 m outdoors, 20-80 m between tall buildings (Makati, Ortigas, BGC)
// or inside malls, and a laptop without GPS can be off by kilometres (Wi-Fi or IP guess).
// So we watch for up to 15 s, keep the most accurate fix, stop early once it is good,
// and refuse fixes that are too vague to plan a commute from.
const ACC={good:25,ok:60,fair:150,max:2000};
const fmtAcc=m=>m<1000?Math.round(m)+' m':(m/1000).toFixed(1)+' km';
const nearPlace=(p,km)=>{let best=null,bd=km;for(const o of places){const q=o[1];if(q.lat==null||/^📍/.test(o[0]))continue;const d=hav(p,q);if(d<bd){bd=d;best=o}}return best?[best,bd]:null};
let locBusy=false;
function locate(quiet){
 const btn=$('loc'),msg=$('locmsg');if(!btn||locBusy)return;
 // on the automatic try at page load, failures stay silent and the sample trip stays
 const say=(s,c)=>{if(quiet&&c==='bad')s='';msg.textContent=s;msg.className='cm-loc-msg'+(c?' '+c:'')};
 if(!navigator.geolocation||!window.isSecureContext){say(t('Hindi makuha ng browser na ito ang lokasyon. I-type ang lugar o i-tap ang mapa.','This browser can\'t share your location. Type the place or tap the map.'),'bad');return}
 locBusy=true;btn.setAttribute('aria-busy','true');say(t('Hinahanap ang lokasyon mo…','Finding your location…'));
 let best=null,id=null,done=false,tm=null,ck=[];const t0=Date.now();
 const stop=()=>{done=true;if(id!=null)navigator.geolocation.clearWatch(id);clearTimeout(tm);ck.forEach(clearTimeout);locBusy=false;btn.removeAttribute('aria-busy')};
 const finish=()=>{if(done)return;stop();useFix(best,say,quiet)};
 tm=setTimeout(finish,15000);
 // a phone standing still may send no new fix, so look again at the 4 s and 9 s marks
 const enough=()=>{const el=Date.now()-t0;return best&&(best.acc<=ACC.good||(el>4000&&best.acc<=ACC.ok)||(el>9000&&best.acc<=ACC.fair))};
 ck=[4100,9100].map(ms=>setTimeout(()=>{if(enough())finish()},ms));
 id=navigator.geolocation.watchPosition(pos=>{
  if(done)return;const c=pos.coords;
  if(!(c.accuracy>0))return;
  if(!best||c.accuracy<best.acc)best={lat:c.latitude,lng:c.longitude,acc:c.accuracy};
  say(t('Hinahanap ang lokasyon mo… ±','Finding your location… ±')+fmtAcc(best.acc));
  if(best.acc<=ACC.max)M.me(best.lat,best.lng,best.acc,true);
  if(enough())finish();
 },err=>{
  if(done)return;
  if(err.code===1){stop();M.me(null);
   say(t('Hindi pinayagan ang lokasyon. Buksan ang Location sa phone at payagan ito para sa site na ito sa browser settings, o i-type ang lugar.','Location permission was blocked. Turn on Location on your phone and allow it for this site in the browser settings, or type the place.'),'bad');return}
  if(best)finish(); // keep waiting is pointless after a hard error; use what we have
  else if(err.code===2||err.code===3){stop();say(t('Hindi makuha ang lokasyon. Lumabas sa gusali o i-on ang GPS (High accuracy) at subukan ulit, o i-tap ang mapa.','Couldn\'t get your location. Step outside or turn on GPS (high accuracy) and try again, or tap the map.'),'bad')}
 },{enableHighAccuracy:true,maximumAge:0,timeout:15000});
}
async function useFix(f,say,quiet){
 if(!f){say(t('Hindi makuha ang lokasyon. Lumabas sa gusali o i-on ang GPS (High accuracy) at subukan ulit, o i-tap ang mapa.','Couldn\'t get your location. Step outside or turn on GPS (high accuracy) and try again, or tap the map.'),'bad');return}
 const p={lat:f.lat,lng:f.lng};
 if(f.acc>ACC.max){M.me(null);say(t('Masyadong malabo ang lokasyon (±','Your location is too rough (±')+fmtAcc(f.acc)+t('), malamang hula lang mula sa Wi-Fi o internet. I-on ang GPS (High accuracy) at subukan ulit, o i-tap ang mapa.','), probably a Wi-Fi or internet guess. Turn on GPS (high accuracy) and try again, or tap the map.'),'bad');return}
 // routes outside the core area come in regional packs, so load the one for this spot first
 if(PACKS.length)await loadPacks(p,p);
 if(stops.length&&!near(p,10).length){M.me(null);say(t('Mukhang nasa labas ka ng sakop ng Commute Mo. I-type ang lugar na pagsisimulan.','You seem to be outside the area Commute Mo covers. Type where you\'re starting from.'),'bad');return}
 // name the spot after the closest landmark, but keep the real coordinates for the walk to the first ride
 const np=nearPlace(p,Math.min(.5,Math.max(.15,f.acc/1000))),sn=near(p,1.5).find(([s])=>stops[s].name);
 const nm=(np?np[0][0].split(', ')[0]:sn?stops[sn[0]].name:'').replace(/ \((.+)\)$/,' $1');
 const label='📍 '+t('Lokasyon ko','My location')+(nm?t(' (malapit sa ',' (near ')+nm+')':'');
 // share links carry the nearby landmark (or a point rounded to about 100 m), never the exact GPS spot
 const share=np&&np[1]<=.3?np[0][0]:'@'+p.lat.toFixed(3)+','+p.lng.toFixed(3);
 pins.from={name:label.slice(3),label,lat:p.lat,lng:p.lng,gps:1,acc:f.acc,share};
 $('from').value=label;M.set('from',p);M.me(p.lat,p.lng,f.acc,false);
 const a=' (±'+fmtAcc(f.acc)+')';
 if(f.acc<=ACC.ok)say(t('Nakuha ang lokasyon mo','Got your location')+a+'.');
 else if(f.acc<=ACC.fair)say(t('Nakuha ang lokasyon mo','Got your location')+a+t('. Tingnan kung tama ang pin A, at i-drag kung hindi.','. Check that pin A is right, and drag it if not.'));
 else say(t('Hindi gaanong tumpak','Not very accurate')+a+t(': baka nasa loob ka ng gusali o naka-off ang GPS. I-drag ang pin A sa tamang lugar.',': you may be indoors or GPS may be off. Drag pin A to the right spot.'),'warn');
 if($('to').value.trim())go(quiet); // the automatic try isn't kept as a recent trip
}
$('loc')&&$('loc').addEventListener('click',()=>locate(false));
// A place the app had to guess (see unsure) is shown on the map and confirmed before it is used: [what was typed, the place]
const guess={from:null,to:null};let GEN=0;
const look=id=>{const v=$(id).value.trim(),r=pick(id);guess[id]=r&&unsure?[v,r,unsure===2]:null;return r};
function confirmPin(id){
 const [typed,r,many]=guess[id],other=id==='from'?'to':'from',alts=ranked(typed,8).filter(o=>o!==r&&o[0]!==r[0]).slice(0,3);
 M.ask(id,typed,r,alts,many,o=>{$(id).value=o[0];guess[id]=null;if($(other).value.trim())go();else{$(other).focus();$(other).scrollIntoView({behavior:'smooth',block:'nearest'})}},
  ()=>{guess[id]=null;$(id).focus();$(id).select();$(id).scrollIntoView({behavior:'smooth',block:'nearest'})});
}
// leaving a box with a place typed: the pin goes on the map straight away, and a guessed place is asked about
for(const id of['from','to'])$(id).addEventListener('change',async()=>{
 const v=$(id).value.trim(),g=GEN;if(!v||v.startsWith('📍')||v.startsWith('@')||!stops.length)return;
 await Promise.race([XP.load(v),new Promise(r=>setTimeout(r,8000))]);if(g!==GEN||$(id).value.trim()!==v)return;
 const r=look(id);if(!r)return;
 if(guess[id])confirmPin(id);else M.show(id,r[1]);
});
async function go(auto){
 if(!stops.length)return;GEN++;M.unask();
 // names not in the main list may be in the extra places files
 const need=['from','to'].map(id=>$(id).value.trim()).filter(v=>v&&!v.startsWith('📍')&&!v.startsWith('@')&&!nick(v)&&!places.some(o=>o[0]===v));
 if(need.length)await Promise.race([Promise.all(need.map(XP.load)),new Promise(r=>setTimeout(r,8000))]);
 const a=look('from'),b=look('to');
 if(!a||!b||a[0]===b[0]){$('out').innerHTML=`<div class="cm-empty">${!a||!b?t('Pumili ng dalawang lugar mula sa listahan: landmark, istasyon ng tren, o pangalan ng kalye o hintuan.','Pick both places from the list: a landmark, a train station, or a street or stop name.'):t('Iisang lugar ang pinanggalingan at pupuntahan.','Start and destination are the same place.')}</div>`;return}
 if(auto!==true)for(const id of['from','to'])if(guess[id]){confirmPin(id);return}
 $('from').value=a[0];$('to').value=b[0];A=a[1];B=b[1];M.set('from',A);M.set('to',B);M.fit();
 // commute-saved.js keeps this as a recent trip (not the sample trip filled in on first load)
 document.dispatchEvent(new CustomEvent('commute:trip',{detail:{f:endParam('from'),t:endParam('to'),fn:A.name,tn:B.name,auto:auto===true}}));
 const o=readOpts();O=o;
 $('out').innerHTML='<div class="cm-empty">'+t('Hinahanap ang ruta…','Finding a route…')+'</div>';
 const a0=A,b0=B;
 loadPacks(A,B).then(()=>setTimeout(()=>{if(A!==a0||B!==b0)return;const r=timePlan(A,B,o);RES=r.res;CLOSED=r.closed;o.closed=r.closed;cur=0;   // o.closed: the second look (refine) must not bring a closed line back
  // The trips show at once, then two checks may still re-order them: the walks on real streets (refine) and the live traffic
  // (liveRefresh). Until both are in, a line says the trips are still being checked and "Simulan ang biyahe" and the share
  // buttons stay off (CHK), so nobody sets out on a trip that is about to be replaced. After CHK_MAX ms the buttons open
  // anyway; a check that comes in later updates the numbers but no longer moves the trips (LATE).
  const tok=++REF;CHK=RES.length>0;LATE=0;let left=0;
  const fin=()=>{if(tok===REF&&--left<=0)unlock()};
  render();
  if(RES.length){left++;refine(RES,o,A,B).then(r=>{if(tok!==REF||!r.length)return;
   if(LATE===tok){show(RES[cur]&&RES[cur].j);return}
   // the trip the person opened stays open; if they are still on the first one, the fastest after the streets are known opens
   const keep=cur>0&&RES[cur]?RES[cur].j:null;RES=r;if(!keep)cur=0;show(keep||RES[0].j)}).catch(()=>{}).then(fin)}
  const lv=liveRefresh(o,tok);if(lv){left++;lv.then(fin)}
  if(!left)unlock();else setTimeout(()=>{if(tok===REF&&CHK){LATE=tok;unlock()}},CHK_MAX)},30));
}
// the trips are final: take the "still checking" line away and let the buttons work (without drawing the list again)
function unlock(){CHK=false;const o=$('out');o.classList.remove('cm-checking');const p=o.querySelector('.cm-chk');if(p)p.remove()}
$('out').addEventListener('click',e=>{if(CHK&&e.target.closest('[data-ct-start],[data-ct-log],[data-share]')){e.preventDefault();e.stopPropagation()}},true);
function render(){
 if(!RES.length){$('out').innerHTML='<div class="cm-empty">'+t('Walang nahanap na ruta na hanggang 4 na sakay. Subukan ang malapit na landmark o istasyon.','No route found with up to 4 rides. Try a nearby landmark or station.')+(O.avoid&&O.avoid.size?' '+t('O tanggalin ang check sa ilang sasakyang iniiwasan mo.','Or untick some of the rides you are avoiding.'):'')+'</div>'+notes();return}
 show(RES[cur]&&RES[cur].j);
}
$('form').addEventListener('submit',e=>{e.preventDefault();go()});
document.addEventListener('presyo:lang',()=>{advPanel();if(RES.length)render()});
for(const id of['from','to'])$(id).addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();go()}});
$('pax').addEventListener('change',()=>RES.length&&go());$('traffic').addEventListener('change',()=>RES.length&&go());
// Leave now / depart at / arrive by: the time box shows only for the last two, starting at the next 5 minutes
const showAt=()=>{const now=$('when').value==='now';$('atw').hidden=now;if(!now&&!$('at').value)$('at').value=wallInput(Math.ceil(nowWall()/5)*5)};
$('when').addEventListener('change',()=>{showAt();RES.length&&go()});$('at').addEventListener('change',()=>RES.length&&go());
$('pref').addEventListener('change',()=>RES.length&&go());
document.querySelectorAll('[data-cm-avoid]').forEach(c=>c.addEventListener('change',()=>RES.length&&go()));
// the × in the From and To fields: empties the field and puts the cursor there, ready to type (CSS hides it while the field is empty)
document.querySelectorAll('.cm-clr').forEach(b=>b.addEventListener('click',()=>{const k=b.dataset.clr,el=$(k);el.value='';pins[k]=null;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus()}));
$('swap').addEventListener('click',()=>{const t=$('from').value;$('from').value=$('to').value;$('to').value=t;const q=pins.from;pins.from=pins.to;pins.to=q;go()});
window.CommuteMo={nextDep,schOn,guessed:()=>unsure,plan,refine,ROADS,rideX,timePlan,retime,trafficAt,trainRuns,find,nicks:NICKS,fold,stops,routes,build,mins,FARE,nearTown,more:XP,loadPacks,addPack,addTowns,get PACKS(){return PACKS},set PACKS(v){PACKS=v},
 // for commute-saved.js: put a place (a name, or @lat,lng for a pin) in a box, plan, and read what the boxes hold now
 go:()=>go(),setEnd(k,q){$(k).value=q},
 current(){const o={};for(const k of['from','to']){const r=$(k).value.trim()&&pick(k);if(r){const e=endParam(k);o[k]={q:e.startsWith('@')?e:r[0],name:r[1].name||r[0]}}}return o}};
// for trip mode and route reports (assets/commute-trip.js): the shown trips and how they are written
Object.assign(window.CommuteMo,{at:i=>RES[i]&&{j:RES[i].j,A,B,O},legHTML,where,commentText,shareURL,MODE,HEX,fmtMin});
// for the trip checker (tools/commute/check.py)
Object.assign(window.CommuteMo,{needless,headTo,headAt,routeEnds,canStop,inMM,hav,near,byStop,whereP,markNear,fqN});

async function load(){
 try{
  const lmP=fetch('/data/commute/places.json').then(r=>r.json()).catch(()=>null);
  const exP=fetch('/data/commute/extra-routes.json').then(r=>r.json()).catch(()=>null);
  const pkP=fetch('/data/commute/packs/index.json').then(r=>r.json()).catch(()=>null);
  const twP=fetch('/data/commute/towns.json').then(r=>r.json()).catch(()=>null);
  const bsP=fetch('/data/commute/bus-stops.json').then(r=>r.json()).catch(()=>null);
  const osm=await (await fetch('/data/commute/osm-routes.json')).json();
  const res=await fetch('/data/commute/jeepney-routes.json');
  const reader=res.body.getReader();const parts=[];let got=0;
  for(;;){const {done,value}=await reader.read();if(done)break;parts.push(value);got+=value.length;$('loading').textContent=t('Nilo-load ang 2015 na ruta ng jeep… ','Loading 2015 jeepney routes… ')+Math.round(got/1024)+' KB'}
  const text=new TextDecoder().decode(await new Blob(parts).arrayBuffer());
  build(JSON.parse(text),osm,await lmP,await exP,await bsP);
  const pk=await pkP,tw=await twP;if(pk)PACKS=pk.packs;if(tw)addTowns(tw);
  // links like /commute/?from=Cubao&to=Makati open with the trip filled in
  const q=new URLSearchParams(location.search);if(q.get('from'))$('from').value=q.get('from');if(q.get('to'))$('to').value=q.get('to');
  const sample=!$('from').value&&!$('to').value;if(sample){$('from').value='SM North EDSA';$('to').value='Intramuros'}
  go(sample);
 }catch(e){$('out').innerHTML='<div class="cm-empty">'+t('Hindi ma-load ang mga ruta. I-reload ang page para subukan ulit.','Could not load the routes. Reload the page to try again.')+'</div>'}
}
if(!window.COMMUTE_NOLOAD){load();loadAdv()}
})();
