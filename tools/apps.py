# Dunong Presyo tool pages: ₱20 na Bigas, Padala Check, Presyo ng Papeles. (Utang Check moved into Dunong Asenso's Hiram.)
# Built by tools/build.py. Tagalog text is the page text; English sits in data-en and is swapped in by assets/presyo.js.
# Facts as of December 17, 2026. Each page lists its official sources.
import html
import json
import re

def esc(s): return html.escape(s, quote=True)

def T(tl, en, tag='span', attrs=''):
    """Tagalog text with its English version in data-en (both may hold simple markup)."""
    return '<%s%s data-en="%s">%s</%s>' % (tag, (' ' + attrs) if attrs else '', esc(en), tl, tag)

CHECKED = 'Disyembre 17, 2026'
CHECKED_EN = 'December 17, 2026'

APPS = []

# ---------------------------------------------------------------- ₱20 na Bigas
SECTORS = [('senior', 'Senior citizen', 'Senior citizen'), ('pwd', 'Person with disability (PWD)', 'Person with disability (PWD)'), ('solo', 'Solo parent', 'Solo parent'),
           ('indigent', 'Indigent o 4Ps beneficiary', 'Indigent or 4Ps beneficiary'), ('ip', 'Indigenous people', 'Indigenous peoples'),
           ('mwe', 'Minimum wage earner', 'Minimum wage earner'), ('transport', 'Tricycle o jeepney driver, o iba pang public transport worker', 'Tricycle or jeepney driver, or another public transport worker'),
           ('farmer', 'Magsasaka o farm worker na nasa RSBSA', 'Rice farmer or farm worker listed in the RSBSA'), ('fisher', 'Mangingisda na rehistrado (FishR)', 'Registered fisherfolk (FishR)'),
           ('wg', 'Beneficiary ng Walang Gutom ng DSWD', "Beneficiary of DSWD's Walang Gutom")]
APPS.append(dict(
 slug='bigas', icon='🍚', topic='bigas',
 title=('₱20 na Bigas: qualified ka ba at magkano ang matitipid mo?', '₱20 Rice: do you qualify and how much will you save?'),
 desc=('Alamin kung kasama ang sektor mo sa ₱20 na bigas ng DA (Benteng Bigas, Meron Na!), ano ang dadalhin, paano kumuha ng QR, at magkano ang matitipid mo bawat buwan.',
       "Check if your sector is covered by the DA's ₱20 rice (Benteng Bigas, Meron Na!), what to bring, how to get your QR, and how much you save each month."),
 h1=('₱20 na Bigas', '₱20 Rice'),
 lead=('Qualified ka ba sa ₱20 kada kilong bigas ng gobyerno, ano ang dadalhin, at magkano ang matitipid ng pamilya mo?', "Do you qualify for the government's ₱20-a-kilo rice, what should you bring, and how much will your family save?"),
 main='''
<section class="card tool" aria-labelledby="h-elig">
 <h2 class="sh" id="h-elig">''' + T('1. Kasama ba ang sektor mo?', '1. Is your sector covered?') + '''</h2>
 <form id="b-form"><fieldset id="b-sectors" class="checks"><legend class="muted">''' + T('Piliin lahat ng tugma:', 'Pick all that fit:') + '''</legend>''' +
 ''.join('<label class="switch"><input type="checkbox" value="%s">%s</label>' % (k, T(tl, en)) for k, tl, en in SECTORS) + '''</fieldset>
 <label class="switch"><input type="checkbox" id="b-none">''' + T('Wala sa mga ito', 'None of these') + '''</label></form>
 <div id="b-elig" class="out" aria-live="polite"></div>
</section>

<section class="card tool" aria-labelledby="h-save">
 <h2 class="sh" id="h-save">''' + T('2. Magkano ang matitipid mo?', '2. How much will you save?') + '''</h2>
 <form id="b-calc" class="two">
  <label class="f"><span>''' + T('Ilang kilo kada buwan?', 'Kilos a month?') + '''</span><input class="in" id="b-kilo" inputmode="decimal" value="30"></label>
  <label class="f"><span>''' + T('Presyo ng bigas na binibili mo ngayon (kada kilo)', 'Price of the rice you buy now (per kilo)') + '''</span><input class="in" id="b-price" inputmode="decimal" placeholder="50"></label>
 </form>
 <div id="b-save" class="out" aria-live="polite"></div>
</section>

<h2 class="sh">''' + T('Paano hanapin ang pinakamalapit na outlet', 'How to find the nearest outlet') + '''</h2>
<ul>
<li>''' + T('Ibinebenta ang ₱20 na bigas sa <b>KADIWA outlets, NFA warehouses, LGU at iba pang seller</b> na accredited ng Food Terminal Inc. Ayon sa DA, 932 na ang selling sites sa buong bansa noong unang quarter ng 2026, at target nilang umabot sa 1,800 bago matapos ang 2026.', 'The ₱20 rice is sold at <b>KADIWA outlets, NFA warehouses, LGUs and other sellers</b> accredited by Food Terminal Inc. The DA says there were 932 selling sites nationwide in the first quarter of 2026, with a target of 1,800 by the end of 2026.') + '''</li>
<li>''' + T('Magtanong sa <b>barangay o city hall</b> ninyo kung saan ang pinakamalapit na outlet at kung kailan ito bukas.', 'Ask your <b>barangay or city hall</b> where the nearest outlet is and when it is open.') + '''</li>
<li>''' + T('Sundan ang opisyal na Facebook page na <b>Benteng Bigas, Meron Na!</b> at ang <a href="https://www.da.gov.ph/" target="_blank" rel="noopener">website ng DA</a> para sa bagong sites at advisories.', 'Follow the official <b>Benteng Bigas, Meron Na!</b> Facebook page and the <a href="https://www.da.gov.ph/" target="_blank" rel="noopener">DA website</a> for new sites and advisories.') + '''</li>
<li>''' + T('Sa Parañaque, binanggit ng Presidential Communications Office noong Mayo 2025 ang mga site sa <b>Levi Town</b> at <b>Barangay San Antonio</b>. Tiyakin muna sa barangay kung bukas pa ang mga ito bago pumunta.', 'In Parañaque, the Presidential Communications Office named sites at <b>Levi Town</b> and <b>Barangay San Antonio</b> in May 2025. Check with the barangay that they are still open before you go.') + '''</li>
</ul>
''',
 sources=[
  ('DA, DA launches P20 Benteng Bigas Masterlist (PBBM) Registry System, November 24, 2025', 'https://www.da.gov.ph/da-launches-p20-benteng-bigas-masterlist-pbbm-registry-system-for-wider-affordable-rice-access/'),
  ('DA, President Marcos expands P20 rice program amid energy pressures, April 19, 2026', 'https://www.da.gov.ph/president-marcos-expands-p20-rice-program-amid-energy-pressures/'),
  ('DA, online registration for orderly distribution, April 10, 2026', 'https://www.da.gov.ph/da-assures-rice-supply-amid-rising-p20-demand-online-registration-for-orderly-distribution/'),
  ('DA, P20 rice now available for registered fisherfolk, August 29, 2025', 'https://www.da.gov.ph/p20-rice-now-available-for-registered-fisherfolk/'),
  ('DA P20 Benefinder', 'https://p20.da.gov.ph/'),
  ('Presidential Communications Office, P20-per-kilo rice now available in several KADIWA stores (May 2025)', 'https://mirror.pco.gov.ph/?p=207431'),
  ('GMA News, P20/kilo rice purchase limit raised to 30 kilos per transaction starting December (November 30, 2026)', 'https://www.gmanetwork.com/news/money/economy/1011185/p20-kilo-rice-purchase-limit-raised-to-30-kilos-per-transaction-starting-december/story/'),
 ],
 script='/assets/bigas.js'))

# ---------------------------------------------------------------- Padala Check
APPS.append(dict(
 slug='padala', icon='💸', topic='padala',
 title=('Padala Check: saan pinakamura magpadala?', 'Padala Check: where is it cheapest to send money?'),
 desc=('Ikumpara ang bayad sa padala sa Cebuana, Palawan Express, LBC, Western Union at GCash mula sa kanilang opisyal na rate tables, at alamin kung makakatipid kung hahatiin.',
       "Compare padala fees at Cebuana, Palawan Express, LBC, Western Union and GCash from their official rate tables, and see if splitting saves money."),
 h1=('Padala Check', 'Padala Check'),
 lead=('Saan pinakamura magpadala ng pera sa loob ng Pilipinas? Ikumpara ang bayad mula sa opisyal na rate tables ng bawat kumpanya.', 'Where is it cheapest to send money within the Philippines? Compare fees from each company\'s official rate table.'),
 main='''
<section class="card tool" aria-labelledby="h-pad">
 <h2 class="sh" id="h-pad">''' + T('Magkano ang ipapadala?', 'How much are you sending?') + '''</h2>
 <form id="p-form" class="two" autocomplete="off">
  <label class="f"><span>''' + T('Halaga (₱)', 'Amount (₱)') + '''</span><input class="in" id="p-amt" inputmode="decimal" placeholder="5000"></label>
  <label class="f"><span>''' + T('Paano kukunin ng tatanggap?', 'How will the receiver get it?') + '''</span><select class="in" id="p-kind"><option value="all" data-en="Show all">Ipakita lahat</option><option value="cash" data-en="Cash pickup at a branch">Cash pickup sa branch</option><option value="wallet" data-en="GCash, Maya or a bank">GCash, Maya o bangko</option></select></label>
 </form>
 <div id="p-out" class="out" aria-live="polite"></div>
 <p class="tiny">''' + T('Rate tables na kinuha mula sa opisyal na website ng bawat kumpanya noong ' + CHECKED + '. Puwedeng iba sa promo, Suki o member card, island rate, at sa authorized agent. Ang nasa counter o app ang huling halaga. Hindi kasama ang M Lhuillier dahil sinasabi ng kumpanya na iba-iba ang rate bawat branch.', "Rate tables taken from each company's official website on " + CHECKED_EN + '. Promos, Suki or member cards, island rates and authorized agents can differ. The counter or app has the final amount. M Lhuillier is not included because the company says its rates vary by branch.', 'span') + '''</p>
</section>

<h2 class="sh">''' + T('Mga dapat tandaan', 'Things to keep in mind') + '''</h2>
<ul>
<li>''' + T('<b>Tingnan ang hangganan ng bracket.</b> Halimbawa, sa rate table ng Western Union para sa padala sa loob ng bansa, ₱5 ang bayad hanggang ₱5,000, pero ₱115 na sa ₱5,001. Kaya minsan mas mura ang dalawang padala kaysa isa.', "<b>Watch the bracket edges.</b> For example, Western Union's table for sending within the country charges ₱5 up to ₱5,000, but ₱115 from ₱5,001. So two sends are sometimes cheaper than one.") + '''</li>
<li>''' + T('<b>Libre ang GCash papuntang GCash</b>, pero may bayad ang ilang paraan ng cash in at cash out. Isama ito sa kuwenta.', '<b>GCash to GCash is free</b>, but some ways to cash in and cash out cost money. Count those too.') + '''</li>
<li>''' + T('<b>Ibigay lang ang control o reference number sa mismong tatanggap.</b> Ito ang ginagamit para makuha ang pera.', '<b>Give the control or reference number only to the receiver.</b> It is what is used to claim the money.') + '''</li>
</ul>
''',
 sources=[
  ('Cebuana Lhuillier, Money Transfer: Domestic Rates and Charges (checked December 17, 2026)', 'https://cebuanalhuillier.com/money-transfer/'),
  ('Palawan Pawnshop, Pera Padala Rates (checked December 17, 2026)', 'https://palawanpawnshop.com/pera-padala'),
  ('LBC Express, Money Remittance rates (checked December 17, 2026)', 'https://www.lbcexpress.com/money-remittance'),
  ('Western Union Philippines, Sulit Padala domestic transfer fees, effective August 20, 2025', 'https://www.westernunion.com/ph/en/sulit-padala-domestic-transfer.html'),
  ('GCash, Fees (checked December 17, 2026)', 'https://gcash.com/terms-and-conditions/fees'),
  ('GCash Help Center, InstaPay transfers cost PHP 10 starting July 4, 2026', 'https://help.gcash.com/hc/articles/360017566414-Transfer-money-to-a-bank-digital-wallet-with-GCash'),
  ('M Lhuillier, Kwarta Padala 101 (rates vary by branch)', 'https://mlhuillier.com/learn/kwarta-padala-101-a-guide-to-sending-money-quick-and-easy/'),
 ],
 script='/assets/padala.js'))

# ---------------------------------------------------------------- Presyo ng Papeles
APPS.append(dict(
 slug='papeles', icon='📄', topic='papeles',
 title=('Presyo ng Papeles: magkano dapat ang bayad sa gobyerno?', 'Document Fees: what should government papers cost?'),
 desc=('Opisyal na bayad sa PSA birth certificate, NBI at police clearance, passport, postal ID, TIN at iba pa, at alin ang libre para sa first-time jobseeker. Iwas fixer.',
       'Official fees for a PSA birth certificate, NBI and police clearance, passport, postal ID, TIN and more, and which are free for first-time jobseekers. Avoid fixers.'),
 h1=('Presyo ng Papeles', 'Document Fees'),
 lead=('Magkano dapat ang bayad sa mga karaniwang papeles sa gobyerno, at alin ang libre? Para alam mo kung sobra ang hinihingi sa iyo.', 'What should common government documents cost, and which are free? So you know when you are being asked to pay too much.'),
 main='''
<section class="card tool" aria-labelledby="h-doc">
 <h2 class="sh" id="h-doc">''' + T('Piliin ang papeles na kailangan mo', 'Pick the documents you need') + '''</h2>
 <form id="d-form">
  <label class="switch ftj"><input type="checkbox" id="d-ftj">''' + T('<b>First-time jobseeker ako</b> at may barangay certification (RA 11261)', "<b>I'm a first-time jobseeker</b> with a barangay certification (RA 11261)") + '''</label>
  <div id="d-list" class="docs"></div>
 </form>
 <p id="d-total" class="out" aria-live="polite"></p>
 <p class="tiny">''' + T('Opisyal na bayad ayon sa ahensya, as of ' + CHECKED + '. Puwedeng magbago; ang nasa opisyal na website o resibo ang masusunod.', 'Official fees from each agency, as of ' + CHECKED_EN + '. They can change; the official website or receipt prevails.', 'span') + '''</p>
</section>

<div class="call must"><span class="i">🚫</span><div>''' + T('<b>Huwag magbayad sa fixer.</b><p>Sa ilalim ng RA 11032, bawal ang fixing at ang pakikipagsabwatan sa fixer. Kung may humihingi ng dagdag para "mapabilis", i-report sa Anti-Red Tape Authority: 1-ARTA (12782), complaints@arta.gov.ph, o sa 8888. <a href="/guides/iwas-fixer/">Basahin ang gabay ›</a></p>', '<b>Don\'t pay a fixer.</b><p>Under RA 11032, fixing and colluding with fixers are prohibited. If someone asks for extra to "speed it up", report it to the Anti-Red Tape Authority: 1-ARTA (12782), complaints@arta.gov.ph, or 8888. <a href="/en/guides/avoid-fixers/">Read the guide ›</a></p>', 'div') + '''</div></div>
''',
 sources=[
  ('PSA Citizen\'s Charter, copy issuance of birth, death and marriage certificates and CENOMAR', 'https://psa.gov.ph/system/files/citizens-charter/CRS-CRSD-8.pdf'),
  ('Philippine News Agency, NBI clearance PHP130 and PSA birth certificate PHP155 (2022)', 'https://www.pna.gov.ph/articles/1180904'),
  ('GMA News, PNP proposes police clearance fee increase from P150 (June 2026)', 'https://www.gmanetwork.com/news/topstories/nation/989462/pnp-proposes-police-clearance-fee-p200/story/'),
  ('DFA, Passport reminders: processing fees', 'https://dfa.gov.ph/100-passport-information/249-reminders'),
  ('PHLPost, Postal ID fee P550 regular and P650 rush', 'https://phlpost.gov.ph/?p=13478'),
  ('PSA, Registration to PhilSys is free of charge', 'https://psa.gov.ph/content/beware-philsys-scammers'),
  ('Manila Bulletin, BIR: TIN ID is free and never for sale (April 29, 2026)', 'https://mb.com.ph/2026/04/29/get-your-digital-tin-id-in-the-egov-app'),
  ('Inquirer, Comelec: no fees for voter certifications (November 19, 2026)', 'https://www.inquirer.net/496354/comelec-reminds-public-no-fees-for-voter-certifications/'),
  ('Republic Act No. 11261, First Time Jobseekers Assistance Act, Lawphil', 'https://lawphil.net/statutes/repacts/ra2019/ra_11261_2019.html'),
  ('DILG Citizen\'s Charter, contact information of ARTA and the 8888 complaint center', 'https://citcha.dilg.gov.ph/service/central'),
 ],
 script='/assets/papeles.js'))

# ---------------------------------------------------------------- Commute Mo
# Trip mode and route reports (assets/commute-trip.js)
CM_TRIP_CSS = '''.ct-go{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-top:14px}.ct-go .btn{flex:0 1 auto}
.ct-replink{background:none;border:0;padding:6px 2px;color:var(--acd);font-weight:600;text-decoration:underline;cursor:pointer;font-size:15px}
.ct-missing{margin:14px 0 0}
html.ct-on{overflow:hidden}
dialog.ct{max-width:none;width:100%;height:100%;max-height:none;margin:0;border-radius:0;inset:0}
dialog.ct .ct-in{max-width:620px;margin:0 auto;padding:14px 16px 28px}
.ct-top{display:flex;gap:10px;align-items:flex-start;justify-content:space-between}.ct-top>div{min-width:0}.ct-top .btn{flex:none;white-space:nowrap}.ct-top h3{margin:0;font-size:19px;line-height:1.25}.ct-top small{color:var(--soft);font-weight:600}
.ct-gps{margin:10px 0 0;font-size:14px;font-weight:600;color:var(--soft)}.ct-gps.ok{color:var(--green)}.ct-gps.bad{color:var(--red)}
.ct-alert{margin:12px 0 0;padding:12px 14px;border-radius:14px;background:var(--mat);color:#13233a;font-size:17px;animation:ctp 1s ease-in-out 3}
.ct-alert.now{background:var(--red);color:#fff}.ct-alert b{display:block;font-size:22px}.ct-alert .btn{margin-top:8px;background:#13233a;border-color:#13233a;color:#fff}
@keyframes ctp{50%{transform:scale(1.02)}}@media(prefers-reduced-motion:reduce){.ct-alert{animation:none}}
.ct-now{margin:12px 0 0;padding:14px;border:2px solid var(--acd);border-radius:16px;background:var(--card)}
.ct-now h4{margin:6px 0 4px;font-size:19px;line-height:1.3}.ct-now p{margin:4px 0}.ct-step{display:block;font-size:13.5px;font-weight:700;color:var(--soft)}
.ct-now .cm-mode{display:inline-block;margin-top:4px;padding:1px 10px;border-radius:999px;background:var(--c);color:#fff;font-size:13.5px;font-weight:700}
.ct-off{font-size:16px}.ct-big{font-size:30px;font-weight:800;line-height:1.15;margin-top:10px!important}.ct-big small{font-size:16px;font-weight:600;color:var(--soft)}.ct-meta{color:var(--soft);font-weight:600}
.ct-nav{display:flex;gap:10px;margin:12px 0 0}.ct-nav .btn{flex:1 1 0}.ct-nav .btn:last-child{flex:2 1 0}
.ct-map{height:230px;margin:12px 0 0;border-radius:14px;border:1px solid var(--line);overflow:hidden}
ol.ct-steps{list-style:none;margin:12px 0 0;padding:0}ol.ct-steps li{padding:8px 0 8px 14px;border-left:4px solid var(--c,var(--line));margin:0 0 4px;font-size:15px}
ol.ct-steps li b{margin-right:4px}ol.ct-steps li.done{opacity:.5}ol.ct-steps li.on{background:var(--band);border-radius:0 10px 10px 0;font-weight:600}ol.ct-steps li.end{--c:var(--ink)}
.ct-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.ct-ctx{margin:12px 0 0;font-size:14px}.ct-ctx summary{cursor:pointer;color:var(--acd);font-weight:600}.ct-ctx pre{white-space:pre-wrap;font:13px/1.4 ui-monospace,monospace;background:var(--band);padding:8px 10px;border-radius:10px;max-height:180px;overflow:auto}
.ct-resume{margin:0 0 16px}
'''
CM_CSS = '''.cm-am .dbar,.cm-am .dfol,.cm-am .dfam,.cm-am .foot,.cm-am .hero small,.cm-am .hero p,.cm-am main.wrap>:not(#c-app):not(.cm-amk):not(.cm-amlinks){display:none!important}
.cm-am main.wrap{display:flex;flex-direction:column;padding-top:8px}.cm-am main.wrap>section.cm-amk{margin:0 0 12px}.cm-am #c-app{order:0}.cm-am .cm-amk-form{order:1}.cm-am .cm-amk-out{order:2}.cm-am .cm-amk-st{order:3}.cm-am .cm-amlinks{order:4}
.cm-am .hero{padding:10px 0 8px}.cm-am .hero-in{display:flex;align-items:center;gap:10px;flex-direction:row-reverse;justify-content:space-between}.cm-am .hero h1{font-size:24px;margin:0;display:flex;align-items:center;gap:8px}.cm-am .hero h1::before{content:"";width:30px;height:30px;border-radius:8px;background:url(/assets/commute-icon-192.png) center/cover}.cm-am .lsw{margin:0}
.cm-am .cm-amk-form .sh{display:none}.cm-am #c-form{display:flex;flex-direction:column}.cm-am #c-form>.cm-mapbox{order:9;margin-top:6px}.cm-am #c-form>.row{margin:10px 0}.cm-am #c-go{width:100%}
@media(max-width:700px){#c-form{display:flex;flex-direction:column}#c-form>.cm-mapbox{order:9;margin-top:6px}#c-form>.row{margin:10px 0}#c-go{width:100%}}
.cm-optd{margin:8px 0 4px;border:1px solid var(--line);border-radius:12px;background:var(--card)}.cm-optd>summary{cursor:pointer;padding:10px 12px;font-weight:700;color:var(--acd);font-size:15px;list-style-position:inside}.cm-optd[open]>summary{border-bottom:1px solid var(--line)}.cm-optd>.cm-opts,.cm-optd>.cm-avoid{padding:4px 10px 8px;margin:0}.cm-optd>.cm-avoid{border:0}
.cm-amlinks{display:flex;flex-wrap:wrap;gap:6px 16px;justify-content:center;margin:4px 0 28px;font-size:14.5px}.cm-amlinks a{color:var(--acd);font-weight:600}
.cm-app{margin:0}.cm-app .dinst{margin-top:14px}.cm-app p{margin:0 0 10px;padding:10px 14px;border-radius:12px;font-size:15px}.cm-app-off{background:#fff3d6;border:2px solid #f2b53a;color:#13233a}.cm-app-ok{background:var(--band);color:var(--ink)}
.cm-svd .cm-saved{margin:0;border-radius:0 0 12px 12px}.cm-svd[hidden]{display:none}
.cm-saved{margin-top:12px;padding:10px 12px;border-radius:14px;background:var(--band)}.cm-saved[hidden]{display:none}
.cm-sv-row{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;justify-content:space-between;margin:2px 0 6px}.cm-sv-h{font-weight:700;font-size:15px}
.cm-sv-tg{display:inline-flex;gap:6px;align-items:center;font-size:14px;color:var(--soft);font-weight:600}
.cm-sv-tg button{min-height:36px;min-width:40px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);cursor:pointer;display:inline-grid;place-items:center}
.cm-sv-tg button[aria-pressed=true]{border-color:var(--acd);box-shadow:0 0 0 2px var(--acd) inset}.cm-sv-tg .cm-pin,.cm-sv-opt .cm-pin{transform:none;border-radius:50%;width:22px;height:22px;box-shadow:none;border:0;font-size:12px}
.cm-sv-list{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.cm-sv-c{display:inline-flex;align-items:center}
.cm-sv-p{min-height:42px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--acd);background:var(--card);color:var(--ink);font-weight:700;cursor:pointer;max-width:16em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cm-sv-empty,.cm-sv-add{border-style:dashed;border-color:var(--soft);color:var(--soft);font-weight:600}.cm-sv-empty small{font-size:15px}
.cm-sv-x{min-height:36px;min-width:36px;margin-left:2px;border-radius:50%;border:0;background:var(--redbg);color:var(--red);font-size:20px;font-weight:700;cursor:pointer}
.cm-sv-ed,.cm-sv-link{background:none;border:0;padding:6px 2px;color:var(--acd);font-weight:700;font-size:15px;cursor:pointer;text-decoration:underline}
.cm-sv-rec{list-style:none;margin:0;padding:0}.cm-sv-rec li{display:flex;align-items:center;gap:4px;margin:4px 0}
.cm-sv-r{flex:1;display:flex;gap:8px;align-items:center;min-height:42px;padding:6px 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:15.5px;text-align:left;cursor:pointer;min-width:0}
.cm-sv-r span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}.cm-sv-r i{font-style:normal;color:var(--soft);flex:none}
.cm-sv-sync{margin:8px 0 0;font-size:14.5px;color:var(--soft)}.cm-sv-sync .cm-sv-link{font-size:14.5px;padding:2px 0;text-align:left}
.cm-sv-dlg{border:0;border-radius:16px;padding:18px 18px 8px;max-width:min(92vw,430px);width:100%;color:var(--ink);background:var(--card)}.cm-sv-dlg::backdrop{background:rgba(10,20,40,.45)}
.cm-sv-dlg h3{margin:0 0 8px}.cm-sv-dlg fieldset{border:0;padding:0;margin:10px 0}.cm-sv-dlg legend{font-weight:700;padding:0;margin-bottom:4px}
.cm-sv-opt{display:flex;gap:8px;align-items:center;min-height:40px;font-size:16px}.cm-sv-opt input{width:20px;height:20px;accent-color:#1d5aa6}.cm-sv-dlg .in{width:100%;margin-top:4px}
.cm-sv-btns{display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap}.cm-sv-btns .btn{min-height:44px;padding:8px 18px;font-size:16px}.cm-sv-msg{color:var(--red);font-weight:600;margin:4px 0;min-height:1em}.cm-sv-g{min-height:44px;margin:12px 0}
.cm-share{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}
.cm-share button{min-height:42px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--acd);background:var(--card);color:var(--acd);font-weight:700;cursor:pointer}
.cm-share button[data-share=fb]{background:#1877f2;border-color:#1877f2;color:#fff}
@media(max-width:520px){.cm-tr{grid-template-columns:minmax(0,1fr) auto;gap:2px 10px}.cm-tr i{grid-column:1/-1}.cm-tr b{white-space:nowrap;text-align:right}.cm-traffic{gap:8px}}
@media(max-width:600px){table.cm-rules thead{display:none}table.cm-rules,table.cm-rules tbody,table.cm-rules tr,table.cm-rules td{display:block;width:auto}table.cm-rules tr{padding:10px 0;border-top:1px solid var(--line)}table.cm-rules td{border:0;padding:2px 0}}
.cm-via{font-size:14px;color:var(--soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cm-trip{border:1.5px solid var(--line);border-radius:14px;margin:0 0 10px;background:var(--card)}
.cm-trip[open]{border-color:var(--acd);box-shadow:0 0 0 1px var(--acd)}
.cm-trip>summary{list-style:none;cursor:pointer;padding:12px 14px;position:relative}
.cm-trip>summary::-webkit-details-marker{display:none}
.cm-trip>summary::after{content:"▾";position:absolute;right:14px;top:12px;font-size:18px;color:var(--soft);transition:transform .15s}
.cm-trip[open]>summary::after{transform:rotate(180deg)}
.cm-sum{display:grid;gap:6px;padding-right:22px}.cm-sum-t{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.cm-sum-t:empty{display:none}
.cm-alt{font-weight:600;font-size:14px;color:var(--soft)}
.cm-badge{font-size:13px;font-weight:700;padding:1px 9px;border-radius:999px;background:var(--band);color:var(--acd)}.cm-badge.fast,.cm-badge.best{background:var(--acd);color:var(--bg)}.cm-badge.cheap{background:var(--greenbg);color:var(--green)}
.cm-sum-n{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline}.cm-sum-n b{font-size:22px;font-weight:800}.cm-sum-n span{color:var(--soft)}
.cm-chips{display:flex;flex-wrap:wrap;gap:4px;align-items:center}.cm-chips .cm-mode{margin:0}.cm-arr{color:var(--soft);font-weight:700}
.cm-body{padding:0 14px 12px;border-top:1px solid var(--line)}.cm-sub{margin:10px 0 4px;color:var(--soft);font-size:15px}
.cm-fare small{display:block;font-weight:600;font-size:13.5px;color:var(--soft)}
.cm-map{height:360px;border-radius:14px;border:1.5px solid var(--line);margin-top:6px;z-index:0}
@media(max-width:600px){.cm-map{height:300px}}
.cm-mapbox{margin-top:16px}.cm-ask{margin:12px 0 4px;padding:12px 14px;border:2px solid var(--acd);border-radius:14px;background:var(--card);scroll-margin-top:12px}.cm-ask[hidden]{display:none}
.cm-ask p{margin:0 0 6px}.cm-ask-q{display:flex;align-items:center;gap:8px;font-weight:700;font-size:17px}.cm-ask-q .cm-pin{transform:none;border-radius:50%;width:26px;height:26px;box-shadow:none;border:0;flex:none}.cm-ask-n{font-size:16px}
.cm-ask-b{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.cm-ask-b button{min-height:44px;padding:6px 16px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-weight:700;cursor:pointer}
.cm-ask-b .y{background:var(--acd);border-color:var(--acd);color:var(--card)}
.cm-ask-map{height:200px;margin:8px 0;border-radius:12px;overflow:hidden;border:1px solid var(--line);z-index:0}
.cm-ask-alt{margin-top:12px;padding-top:10px;border-top:1px solid var(--line);display:flex;flex-direction:column;align-items:flex-start;gap:6px}
.cm-ask-alt button{min-height:42px;padding:6px 14px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-weight:600;text-align:left;cursor:pointer}
.cm-pinbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-weight:600;font-size:15px}
.cm-pinbar button{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:4px 12px 4px 6px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-weight:700;cursor:pointer}
.cm-pinbar button[aria-pressed=true]{border-color:var(--acd);box-shadow:0 0 0 2px var(--acd) inset}
.cm-pin{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);color:#fff;font:700 13px/1 Outfit,system-ui,sans-serif;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.35)}
.cm-pin.from{background:#1f6b3a}.cm-pin.to{background:#a3202c}
.cm-pinbar .cm-pin{transform:none;border-radius:50%;width:24px;height:24px;box-shadow:none;border:0}
.cm-pin-w{background:none;border:0}.cm-pin-w .cm-pin{width:32px;height:32px;margin:0 0 0 1px;font-size:15px}
.cm-pin-w .cm-pin i{font-style:normal;transform:rotate(45deg)}
.cm .cm-ft{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:10px;align-items:end}
.cm label.f>span.cm-inw{position:relative;margin:0;font-weight:inherit;font-size:inherit}.cm-inw>.in{padding-right:50px}
.cm-inw>.in::-webkit-calendar-picker-indicator{display:none!important}
.cm-clr{position:absolute;right:4px;top:50%;transform:translateY(-50%);width:40px;height:40px;border:0;border-radius:10px;background:transparent;color:var(--soft);font-size:26px;line-height:1;cursor:pointer}
.cm-clr:hover,.cm-clr:focus-visible{background:var(--band);color:var(--ink)}.cm-inw>.in:placeholder-shown+.cm-clr{display:none}
.cm-swap{min-height:48px;width:48px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-size:20px;cursor:pointer}
.cm-opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:0 10px}
.cm [hidden]{display:none!important}
@media(max-width:600px){#c-atw{grid-column:1/-1}}
.cm-avoid{border:0;padding:0;margin:14px 0 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;min-width:0}
.cm-avoid legend{display:block;font-weight:600;font-size:15px;padding:0;margin-bottom:5px;float:left;width:100%}
.cm-avoid label{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:4px 13px 4px 10px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);font-weight:600;font-size:15px;cursor:pointer}
.cm-avoid input{width:18px;height:18px;margin:0;accent-color:var(--red)}
.cm-avoid label:has(input:checked){border-color:var(--red);color:var(--red)}
.cm-avoid label:has(input:checked) span{text-decoration:line-through}
.cm-note{margin:0 0 12px;padding:9px 12px;border-radius:10px;background:var(--band);font-size:15px}
.cm-at{font-size:13.5px;font-weight:700;color:var(--soft);margin-right:6px}
.cm-sum-n .cm-when{color:var(--ink);font-weight:600}
.cm-loc-row{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px}
.cm-loc{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--acd);background:var(--card);color:var(--ink);font-weight:700;font-size:15px;cursor:pointer}
.cm-loc[aria-busy=true]{opacity:.75;cursor:progress}
.cm-loc-i{width:14px;height:14px;border-radius:50%;background:#1a73e8;box-shadow:0 0 0 3px #fff,0 0 0 5px #1a73e8}
.cm-loc[aria-busy=true] .cm-loc-i{animation:cmpulse 1s ease-in-out infinite}
@keyframes cmpulse{50%{opacity:.3}}
.cm-loc-msg{font-size:14px;color:var(--soft)}.cm-loc-msg.warn{color:#8a5200;font-weight:600}.cm-loc-msg.bad{color:var(--red,#a3202c);font-weight:600}
@media (prefers-color-scheme:dark){.cm-loc-msg.warn{color:#f0b766}}
.cm-me{display:block;box-sizing:border-box;width:16px;height:16px;border-radius:50%;background:#1a73e8;border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.4)}
@media(max-width:600px){.cm .cm-ft{grid-template-columns:minmax(0,1fr)}.cm-ft>*{order:3}.cm-ft>label:first-child{order:1}.cm-ft>.cm-loc-row{order:2;margin-top:-4px}.cm-swap{justify-self:start}}
.cm{--walk:#8a8f99;--jeep:#c0392b;--tri:#d26a00;--bus:#1d5aa6;--uv:#0f7f7f;--p2p:#5b4bb7;--prov:#8a5a14;--l1:#2a8a45;--l2:#7b3fa0;--m3:#b88a00;--ferry:#0a6fa8}
.cm-tabs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}
.cm-tabs button{flex:1 1 150px;text-align:left;line-height:1.25;padding:9px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-weight:700;cursor:pointer}
.cm-tabs button[aria-selected=true]{background:var(--acd);border-color:var(--acd);color:var(--bg)}
.cm-tabs small{display:block;font-weight:400;font-size:13.5px}
.cm-total{display:flex;flex-wrap:wrap;gap:4px 22px;align-items:baseline;padding-bottom:10px;border-bottom:2px solid var(--line);margin-bottom:8px}
.cm-total .big{font-size:clamp(34px,6vw,46px);font-weight:800;line-height:1.1}.cm-total span{color:var(--soft)}
.cm-traffic{display:grid;gap:6px;margin:6px 0 10px}
.cm-tr{display:grid;grid-template-columns:9.5em 6em minmax(0,1fr);align-items:center;gap:10px;font-size:15px;color:var(--soft)}
.cm-tr i{display:block;height:10px;border-radius:5px;background:var(--line)}
.cm-tr.on{color:var(--ink);font-weight:600}.cm-tr.on i{background:var(--acd)}
.cm-tr.live span::before{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--red,#c62828);margin-right:6px;vertical-align:1px}
@media(max-width:480px){.cm-tr{grid-template-columns:8.5em 5.5em minmax(0,1fr);font-size:14px}}
ol.cm-legs{list-style:none;margin:0;padding:0}
.cm-leg{display:grid;grid-template-columns:26px minmax(0,1fr) auto;gap:4px 12px;padding:11px 0}
.cm-rail{position:relative;display:flex;justify-content:center}
.cm-rail::before{content:"";position:absolute;top:6px;bottom:-18px;width:7px;border-radius:4px;background:var(--c)}
.cm-leg.walk .cm-rail::before{background:repeating-linear-gradient(var(--c) 0 6px,transparent 6px 11px);width:4px}
.cm-rail i{position:relative;width:19px;height:19px;border-radius:50%;background:var(--card);border:4px solid var(--c);margin-top:2px}
.cm-leg:last-child .cm-rail::before{display:none}
.cm-mode{display:inline-block;background:var(--c);color:#fff;font-weight:700;font-size:13px;padding:1px 8px;border-radius:6px;margin-right:6px}
.cm-leg h3{margin:0;font-size:16.5px;line-height:1.3;display:inline}
.cm-leg p{margin:4px 0 0;color:var(--soft);font-size:15px}
.cm-bo{display:block;color:var(--ink);line-height:1.35;margin-top:2px}.cm-bo b{display:inline-block;min-width:3.6em;color:var(--soft);font-weight:700}.cm-bo small{color:var(--soft);font-size:13px}.cm-sep{display:none}.cm-km{display:block;font-size:14px;margin-top:3px}
.cm-also{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin-top:7px;font-size:14px;color:var(--soft)}.cm-chip{display:inline-block;padding:1px 9px;border-radius:999px;border:1.5px solid var(--c,var(--line));color:var(--ink);font-weight:700;font-size:13.5px;max-width:11em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.cm-more{font-size:13.5px}
.cm-est{display:block;margin-top:3px;font-style:normal;font-size:11.5px;font-weight:700;color:var(--tri);border:1.5px solid var(--tri);border-radius:6px;padding:0 5px;text-align:center}.cm-linkbtn{background:none;border:0;padding:0;font:inherit;font-weight:700;color:var(--acd);text-decoration:underline;cursor:pointer}
.cm-rd{margin-top:6px;font-size:14px}.cm-rd>summary{cursor:pointer;color:var(--acd);font-weight:600}.cm-rd .cm-rn{font-size:14px;margin:4px 0 0}
.cm-fare{font-weight:800;font-size:18px;text-align:right;white-space:nowrap}
.cm-legs .cm-leg{cursor:pointer;border-radius:10px}.cm-legs .cm-leg.on{background:rgba(127,127,127,.13);box-shadow:0 0 0 6px rgba(127,127,127,.13)}
.cm-see{display:block;margin:6px 0 0 auto;min-height:32px;padding:2px 11px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-size:13px;font-weight:700;cursor:pointer}
.cm-leg.on .cm-see{border-color:var(--acd);box-shadow:0 0 0 2px var(--acd) inset}
.cm-logd[hidden]{display:none}.cm-log{padding:4px 12px 12px}
.cm-log-tot,.cm-log-list{list-style:none;margin:0;padding:0}
.cm-log-tot li{display:grid;grid-template-columns:minmax(0,1.3fr) repeat(3,auto);gap:4px 12px;align-items:baseline;padding:6px 0;border-bottom:1px solid var(--line);font-size:15px}.cm-log-tot b{text-align:right;white-space:nowrap}
.cm-log-list li{display:flex;align-items:center;gap:4px;margin:6px 0}
.cm-log-e{flex:1;min-width:0;display:grid;gap:1px;padding:8px 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);text-decoration:none}
.cm-log-w{font-size:13px;color:var(--soft)}.cm-log-ab{font-weight:700;font-size:15.5px;overflow-wrap:anywhere}.cm-log-r{font-size:14px}
.cm-log-ask{margin:8px 0 10px;padding:10px 12px;border-radius:12px;border:1.5px solid var(--acd);background:var(--band)}.cm-log-ask p{margin:4px 0 0;font-size:14px}
.cm-log-sw{display:flex;gap:10px;align-items:flex-start;margin:12px 0 0;font-size:14px}.cm-log-sw input{width:22px;height:22px;margin-top:2px;flex:none}
.cm-log-act{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0}.cm-log-note{margin:10px 0 0;font-size:13.5px;color:var(--soft)}
.cm-chk{margin:0 0 10px;padding:8px 12px;border-radius:10px;border:1.5px dashed var(--line);font-size:14px;font-weight:700}
.cm-checking [data-ct-start],.cm-checking [data-ct-log],.cm-checking [data-share]{opacity:.45;cursor:progress}
.ct-log{min-height:44px;padding:6px 14px;border-radius:12px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-weight:700;font-size:15px;cursor:pointer}.ct-log:disabled{opacity:.7;cursor:default}
.cm-zoomctl{display:flex;flex-direction:column;gap:6px;align-items:flex-end}.cm-zoomctl[hidden]{display:none}
.cm-zoomctl button{min-height:40px;padding:4px 14px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-size:14.5px;font-weight:700;cursor:pointer;box-shadow:0 1px 5px rgba(0,0,0,.3)}
.cm-rn{display:block;font-size:14px;font-weight:600;color:var(--muted,#5b6577);margin-top:2px}
.cm-tag{display:inline-block;font-size:13px;font-weight:600;padding:0 7px;border-radius:6px;border:1.5px solid var(--tri);color:var(--tri);margin-top:4px}
.cm-tag.ok{border-color:var(--green);color:var(--green)}
.cm-steps{margin-top:6px;font-size:15px}.cm-steps summary{cursor:pointer;color:var(--ink);font-weight:600;min-height:32px;display:flex;align-items:center}.cm-steps ol{margin:4px 0 0;padding-left:22px;color:var(--soft)}.cm-steps li{padding:3px 0}.cm-steps li span{color:var(--soft);font-size:13.5px;white-space:nowrap}
.cm-tag.bad{border-color:var(--red);color:var(--red)}a.cm-tag{text-decoration:none}a.cm-tag:hover{text-decoration:underline}
.cm-badge.warn{background:var(--redbg);color:var(--red)}
.cm-status{display:grid;gap:6px}.cm-status>.tiny{margin:6px 0 0}
.cm-adv{border:1.5px solid var(--line);border-radius:12px;padding:0 12px}.cm-adv>summary{cursor:pointer;padding:9px 0;list-style:none;display:flex;flex-wrap:wrap;align-items:center;gap:4px;padding-right:18px;position:relative}.cm-adv .cm-mode{white-space:nowrap;flex:none}
.cm-adv>summary::-webkit-details-marker{display:none}.cm-adv>summary::after{content:"▾";position:absolute;right:0;top:9px;color:var(--soft)}.cm-adv[open]>summary::after{transform:rotate(180deg)}
.cm-adv-st{font-size:15px;white-space:nowrap}.cm-adv-n{color:var(--soft);font-size:14px;margin-left:6px}.cm-adv-st::before{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;background:var(--green)}
.cm-adv.notice .cm-adv-st::before{background:var(--acd)}.cm-adv.alert{border-color:var(--red)}.cm-adv.alert .cm-adv-st{color:var(--red)}.cm-adv.alert .cm-adv-st::before{background:var(--red)}
.cm-adv.unknown .cm-adv-st::before,.cm-adv.off .cm-adv-st::before{background:var(--soft)}.cm-adv.unknown .cm-adv-st,.cm-adv.off .cm-adv-st{color:var(--soft)}
.cm-adv p{margin:0 0 8px;font-size:15px}.cm-adv-ops{font-weight:600}.cm-adv-list{margin:0 0 8px;padding-left:1.1em;font-size:15px}.cm-adv-list li{margin:4px 0}.cm-adv-list small,.cm-adv-list span{color:var(--soft)}.cm-adv-list li.alert>a{color:var(--red);font-weight:700}
.cm-end{display:grid;grid-template-columns:26px minmax(0,1fr);gap:12px;padding-top:4px;font-weight:700}
.cm-end i{width:19px;height:19px;border-radius:4px;background:var(--ink);margin:3px auto 0}
.cm-empty{padding:22px;border:2px dashed var(--line);border-radius:12px}
.cm-scroll{overflow-x:auto}table.cm-rules th{width:auto}ul.cm-notes{margin:8px 0 0;padding-left:1.2em}ul.cm-notes li{margin:5px 0}
'''

CM_RULES = [
    (('Tradisyonal na jeep', 'Traditional jeep'), ('₱14 sa unang 4 km, tapos ₱2 kada km', '₱14 for the first 4 km, then ₱2 per km'), ('Opisyal (LTFRB, Set. 28, 2026)', 'Official (LTFRB, Sept 28, 2026)'), 1),
    (('Modern jeep', 'Modern jeep'), ('₱17 sa unang 4 km, tapos ₱2.40 kada km', '₱17 for the first 4 km, then ₱2.40 per km'), ('Opisyal (LTFRB, Set. 28, 2026)', 'Official (LTFRB, Sept 28, 2026)'), 1),
    (('EDSA Carousel', 'EDSA Carousel'), ('Pamasahe ng city aircon bus: ₱18 sa unang 5 km, tapos ₱2.98 kada km, rounded sa piso', 'City aircon bus fare: ₱18 for the first 5 km, then ₱2.98 per km, rounded to the peso'), ('Opisyal na rate; tantiya namin na ito rin sa Carousel', 'Official rate; applying it to Carousel is our guess'), 0),
    (('City bus', 'City bus'), ('Parehong aircon bus rate. Libre ang libreng city bus (Q City Bus, Pasig Bus).', 'Same aircon bus rate. Free city buses (Q City Bus, Pasig Bus) are ₱0.'), ('Opisyal', 'Official'), 1),
    (('UV Express', 'UV Express'), ('₱2.60 kada km. Hindi bababa sa 4 km ang singil namin, dahil bihira ang maikling biyahe ng van.', '₱2.60 per km. We charge at least 4 km, since vans rarely take short trips.'), ('Opisyal na rate kada km; tantiya ang minimum', 'Official per-km rate; minimum is our guess'), 0),
    (('Provincial bus (aircon)', 'Provincial bus (aircon)'), ('₱12.25 sa unang 5 km, tapos ₱2.45 kada km', '₱12.25 for the first 5 km, then ₱2.45 per km'), ('Opisyal (LTFRB, Marso 2026)', 'Official (LTFRB, March 2026)'), 1),
    (('P2P bus', 'P2P bus'), ('Fixed na pamasahe bawat ruta. Kung nakalista sa OpenStreetMap, iyon ang gamit; kung hindi, tantiya: ₱13.50 sa unang 5 km, tapos ₱2.70 kada km.', 'Fixed fare per route. Where OpenStreetMap lists it we use it, otherwise we estimate ₱13.50 for the first 5 km, then ₱2.70 per km.'), ('Mula sa OpenStreetMap kung meron; tantiya ang iba', 'Listed fares from OpenStreetMap; others estimated'), 0),
    (('Tricycle', 'Tricycle'), ('₱20 sa unang km, tapos ₱5 kada km, bawat pasahero. Bawat lungsod ang nagtatakda.', '₱20 for the first km, then ₱5 per km, per passenger. Each city sets its own.'), ('Tantiya', 'Guess'), 0),
    (('LRT-1', 'LRT-1'), ('₱16.25 pagsakay at ₱1.47 kada km sa beep, ₱52 dulo hanggang dulo. Single journey ₱20 hanggang ₱55. Wala sa 50% na bawas, pero 50% off ang estudyante, senior at PWD.', '₱16.25 boarding plus ₱1.47 per km on beep, ₱52 end to end. Single journey ticket ₱20 to ₱55. Not part of the 50% cut, but students, seniors and PWDs get 50% off.'), ('Opisyal (LRMC fare matrix, Abril 2025)', 'Official (LRMC fare matrix, April 2025)'), 1),
    (('LRT-2', 'LRT-2'), ('50% off para sa lahat mula March 23, 2026: ₱7 hanggang ₱16.50 sa beep, ₱8 hanggang ₱18 single journey. Ang nasa gitna ay mula sa per-km formula.', '50% off for everyone since March 23, 2026: ₱7 to ₱16.50 on beep, ₱8 to ₱18 single journey. In-between fares from the per-km formula.'), ('Opisyal ang dulo; tantiya ang nasa gitna', 'Official endpoints; in-between fares estimated'), 0),
    (('MRT-3', 'MRT-3'), ('50% off para sa lahat mula March 23, 2026: ₱6, ₱8, ₱10, ₱12 o ₱14 depende sa dami ng istasyon.', '50% off for everyone since March 23, 2026: ₱6, ₱8, ₱10, ₱12 or ₱14 depending on how many stations you ride.'), ('Opisyal na halaga; ang grupo ng istasyon ay mula sa lumang matrix', 'Official fare levels; station grouping from the earlier matrix'), 0),
    (('MRT-7, NSCR, Metro Manila Subway', 'MRT-7, NSCR, Metro Manila Subway'), ('Hindi pa bukas ngayong Disyembre 2026. Target buksan ang MRT-7 sa 2027; ang NSCR Valenzuela–Malolos ay inaasahan din sa 2027.', 'Not open yet as of December 2026. MRT-7 is set to open in 2027; NSCR Valenzuela–Malolos is also expected in 2027.'), ('Hindi kasama', 'Not included'), 0),
    (('PNR', 'PNR'), ('Suspendido ang biyahe sa Metro Manila mula 2024 dahil sa NSCR. Maikling biyahe lang sa probinsya (San Pablo–Lucena, Naga–Lupi Viejo), walang nailathalang pamasahe.', 'Metro Manila trains suspended since 2024 for NSCR construction. Only short provincial trips run (San Pablo–Lucena, Naga–Lupi Viejo), with no published fares.'), ('Hindi kasama', 'Not included'), 0),
]
CM_RULES_HTML = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (T(esc(a[0]), esc(a[1]), 'b'), T(esc(b[0]), esc(b[1])), T(esc(c[0]), esc(c[1]), 'span', 'class="cm-tag%s"' % (' ok' if ok else ''))) for a, b, c, ok in CM_RULES)

APPS.append(dict(
 slug='commute', icon='🚌', topic='commute', css=CM_CSS + CM_TRIP_CSS, category='TravelApplication', og='/assets/commute-og.png',
 head='<link rel="stylesheet" href="/assets/leaflet/leaflet.css">', pre=['/assets/config.js'], libs=['/assets/leaflet/leaflet.js', '/assets/commute-basemap.js', '/assets/commute-trip.js', '/assets/install-card.js', '/assets/commute-pwa.js', '/assets/commute-traffic.js'],
 # its own home screen icon, and the manifest that makes it installable (offline: commute/sw.js, registered by commute-pwa.js)
 icons=('<link rel="icon" href="/assets/commute-icon-48.png" type="image/png" sizes="48x48"><link rel="icon" href="/assets/commute-icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/assets/commute-icon-180.png">'
        '<link rel="manifest" href="/commute/manifest.webmanifest"><meta name="theme-color" content="#101f40">'
        '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="Commute Mo"><meta name="apple-mobile-web-app-status-bar-style" content="default">'
        # app mode: opened as the installed app (home screen, Play or App Store app), so the website's header, footer and
        # reading sections are hidden and the planner comes first (CSS in CM_CSS, layout in commute-pwa.js)
        '<script>(function(){try{var a=/[?&]app=/.test(location.search)||(window.matchMedia&&matchMedia("(display-mode: standalone)").matches)||navigator.standalone===true||/^android-app:\\/\\/org\\.dunong\\.commutemo/.test(document.referrer)||!!window.Capacitor;'
        'if(a)sessionStorage.setItem("cm.app","1");if(a||sessionStorage.getItem("cm.app"))document.documentElement.classList.add("cm-am")}catch(e){}})()</script>'),
 title=('Commute Mo: paano pumunta at magkano ang pamasahe', 'Commute Mo: how to get there and what the fare is'),
 desc=('Libreng commute planner: ruta sa jeep, bus, LRT at MRT sa Metro Manila, Bulacan, Pampanga, Cavite, Laguna at mga lungsod sa buong bansa, pamasahe, at oras ng biyahe ayon sa trapiko.',
       'Enter where you are and where you are going. Commute Mo shows the route by jeep, bus, P2P, provincial bus, LRT and MRT in Metro Manila, Bulacan, Pampanga, Cavite, Laguna and cities around the country, the fare for every ride, and the travel time in light, moderate and heavy traffic.'),
 h1=('Commute Mo', 'Commute Mo'),
 lead=('Saan ka galing, saan ka pupunta? Alamin ang pinakamabilis at pinakamurang paraan ng pag-commute, magkano ang kabuuang pamasahe, at gaano katagal ang biyahe depende sa trapiko.',
       'Where are you coming from, and where are you going? See the fastest and cheapest way to commute, the total fare, and how long the trip takes depending on traffic.'),
 main='''
<div id="c-app" class="cm-app" hidden></div>
<section class="card tool cm" aria-labelledby="h-cm">
 <h2 class="sh" id="h-cm">''' + T('Saan ka pupunta?', 'Where are you going?') + '''</h2>
 <form id="c-form" autocomplete="off">
  <div class="cm-ft">
   <label class="f"><span>''' + T('Mula sa', 'From') + '''</span><span class="cm-inw"><input class="in" id="c-from" list="c-places" placeholder="Landmark, istasyon o kalye" data-en-ph="Landmark, station or street"><button type="button" class="cm-clr" data-clr="from" aria-label="Burahin ang Mula sa" data-en-al="Clear From">×</button></span></label>
   <button type="button" class="cm-swap" id="c-swap" aria-label="Pagpalitin ang mula at papunta" data-en-al="Swap from and to">⇄</button>
   <label class="f"><span>''' + T('Papunta sa', 'To') + '''</span><span class="cm-inw"><input class="in" id="c-to" list="c-places" placeholder="Landmark, istasyon o kalye" data-en-ph="Landmark, station or street"><button type="button" class="cm-clr" data-clr="to" aria-label="Burahin ang Papunta sa" data-en-al="Clear To">×</button></span></label>
   <div class="cm-loc-row"><button type="button" class="cm-loc" id="c-loc"><span class="cm-loc-i" aria-hidden="true"></span>''' + T('Simulan sa lokasyon ko', 'Start from my location') + '''</button><span class="cm-loc-msg" id="c-locmsg" role="status" aria-live="polite"></span></div>
  </div>
  <details class="cm-optd cm-svd" id="c-svd" hidden><summary id="c-svsum">''' + T('Naka-save · Kamakailan', 'Saved · Recent') + '''</summary>
  <div id="c-saved" class="cm-saved" hidden></div>
  </details>
  <details class="cm-optd cm-logd" id="c-logd" hidden><summary id="c-logsum">''' + T('Mga biyahe ko', 'My trips') + '''</summary>
  <div id="c-log" class="cm-log"></div>
  </details>
  <details class="cm-optd"><summary id="c-optsum">''' + T('Mga opsyon (pasahero, oras, iwasan)', 'Options (passenger, time, avoid)') + '''</summary>
  <div class="cm-opts">
   <label class="f"><span>''' + T('Pasahero', 'Passenger') + '''</span><select class="in" id="c-pax"><option value="reg" data-en="Regular">Regular</option><option value="disc" data-en="Student, senior or PWD">Estudyante, senior o PWD</option></select></label>
   <label class="f"><span>''' + T('Kailan', 'When') + '''</span><select class="in" id="c-when"><option value="now" data-en="Leave now">Aalis ngayon</option><option value="dep" data-en="Depart at">Aalis nang</option><option value="arr" data-en="Arrive by">Darating bago</option></select></label>
   <label class="f" id="c-atw" hidden><span>''' + T('Oras at petsa', 'Time and date') + '''</span><input class="in" type="datetime-local" id="c-at" step="300"></label>
   <label class="f"><span>''' + T('Unahin', 'Show first') + '''</span><select class="in" id="c-pref"><option value="fast" data-en="Fastest">Pinakamabilis</option><option value="cheap" data-en="Cheapest">Pinakamura</option><option value="few" data-en="Fewest rides">Kaunting sakay</option><option value="walk" data-en="Least walking">Kaunting lakad</option></select></label>
   <label class="f"><span>''' + T('Trapiko', 'Traffic') + '''</span><select class="in" id="c-traffic"><option value="auto" data-en="Auto (by time)">Auto (ayon sa oras)</option><option value="light" data-en="Light">Light</option><option value="mod" data-en="Moderate">Moderate</option><option value="heavy" data-en="Heavy">Heavy</option></select></label>
  </div>
  <fieldset class="cm-avoid"><legend>''' + T('Iwasan', 'Avoid') + '''</legend>''' + ''.join('<label><input type="checkbox" data-cm-avoid value="%s"> %s</label>' % (v, T(tl, en)) for v, tl, en in [('jeep', 'Jeep', 'Jeepney'), ('tri', 'Tricycle', 'Tricycle'), ('bus', 'Bus', 'Bus'), ('uv', 'UV Express', 'UV Express'), ('rail', 'Tren (LRT/MRT)', 'Train (LRT/MRT)')]) + '''</fieldset></details>
  <div class="cm-mapbox">
   <div class="cm-pinbar" role="group" aria-label="Saan ilalagay ang pin" data-en-al="Where the pin goes"><span>''' + T('I-tap ang mapa para mag-pin:', 'Tap the map to pin:') + '''</span><button type="button" data-cm-pin="from" aria-pressed="true"><b class="cm-pin from">A</b> ''' + T('Mula', 'From') + '''</button><button type="button" data-cm-pin="to" aria-pressed="false"><b class="cm-pin to">B</b> ''' + T('Papunta', 'To') + '''</button></div>
   <div id="c-map" class="cm-map" role="application" aria-label="Mapa: i-tap para i-pin ang simula at pupuntahan" data-en-al="Map: tap to pin the start and destination"></div>
   <p class="tiny">''' + T('Puwedeng i-drag ang pin para ilipat. Ang route ng napiling biyahe ay lalabas sa mapa. I-tap ang isang hakbang ng biyahe para i-zoom ito sa mapa. Sa phone, gumamit ng dalawang daliri para igalaw ang mapa.', 'Drag a pin to move it. The route of the chosen trip shows on the map. Tap a step of the trip to zoom the map to it. On a phone, use two fingers to move the map.', 'span') + '''</p>
  </div>
  <p class="row"><button type="submit" class="btn" id="c-go">''' + T('Hanapin ang ruta', 'Find a route') + '''</button></p>
  <datalist id="c-places"></datalist>
 </form>
</section>


<section class="card tool cm" aria-labelledby="h-cm-r" aria-live="polite">
 <h2 class="sh" id="h-cm-r">''' + T('Mga ruta at pamasahe', 'Routes and fares') + '''</h2>
 <div id="c-out"><div class="cm-empty" id="c-loading">''' + T('Nilo-load ang mga ruta ng jeep at bus…', 'Loading jeepney and bus routes…') + '''</div></div>
</section>

<section class="card tool cm" aria-labelledby="h-cm-s">
 <h2 class="sh" id="h-cm-s">''' + T('Lagay ng tren ngayon', 'Train status now') + '''</h2>
 <div id="c-status" class="cm-status"><p class="tiny">''' + T('Tinitingnan ang abiso ng LRT-1, LRT-2 at MRT-3…', 'Checking LRT-1, LRT-2 and MRT-3 notices…', 'span') + '''</p></div>
</section>

<section class="card tool cm" aria-labelledby="h-cm-f">
 <h2 class="sh" id="h-cm-f">''' + T('Pamasaheng ginamit', 'Fares used') + '''</h2>
 <div class="cm-scroll"><table class="kv cm-rules"><thead><tr><th>''' + T('Sakay', 'Ride') + '''</th><th>''' + T('Pamasahe', 'Fare rule') + '''</th><th>''' + T('Status', 'Status') + '''</th></tr></thead><tbody id="c-rules">''' + CM_RULES_HTML + '''</tbody></table></div>
 <p class="tiny">''' + T('Discount: 20% sa jeep, bus, UV Express, P2P, provincial bus at tricycle para sa estudyante, senior at PWD. Sa LRT-1, 50%. Ang MRT-3 at LRT-2 ay 50% off na para sa lahat mula March 23, 2026, at hindi namin ipinagpapalagay na nagpapatong ang discount.', 'Discounts: 20% off jeep, bus, UV Express, P2P, provincial bus and tricycle for students, seniors and PWDs. On LRT-1 they get 50% off. MRT-3 and LRT-2 have been 50% off for everyone since March 23, 2026, and we assume the discounts don\'t stack.', 'span') + '''</p>
</section>

<div class="call"><span class="i">ℹ️</span><div>''' + T(
 '<b>Ano ang kaya at hindi kaya ng Commute Mo</b><ul class="cm-notes">'
 '<li>Sakop ang Metro Manila at ang Bulacan, Pampanga, Cavite at Laguna. Unang ginagamit ang kasalukuyang ruta mula sa OpenStreetMap (na-download Disyembre 20, 2026): 419 jeep, 156 city bus (kasama ang libreng Q City Bus at Pasig Bus), 25 UV Express, 58 P2P, 254 provincial bus at ilang ruta ng tricycle. Hindi pa kumpleto ang OpenStreetMap, lalo na sa probinsya.</li>'
 '<li>Kung wala pa sa OpenStreetMap, ginagamit ang 1,522 ruta ng jeep mula sa 2015 route list ng gobyerno (DOTC/LTFRB GTFS). May marka ang mga ito, at baka nagbago na. Tingnan palagi ang signboard.</li>'
 '<li>Sa ibang bahagi ng bansa: mga jeep sa Baguio, Bacolod, Iloilo at Puerto Princesa na sinundan ng GPS ng SafeTravelPH (2026); mga ruta mula sa route plan ng Cebu, Cagayan de Oro, Davao, Naga at Tacloban (Lugar.ph); at mga ruta sa Batangas, Quezon, Bataan at Bicol mula sa OpenStreetMap. Puwedeng hanapin ang mahigit 1,300 bayan at lungsod sa buong bansa, pero kulang pa ang ruta sa maraming probinsya.</li>'
 '<li>Ang P2P ay sumasakay lang sa terminal at itinakdang hintuan. Ang provincial bus ay sa terminal lang sa Metro Manila, pero puwedeng pumara sa daan sa probinsya. Puwedeng hanapin ang terminal, bayan, lungsod, barangay, mall, ospital, paaralan o simbahan sa pangalan.</li>'
 '<li>Habang nagta-type ka, hinahanap din ang mga 300,000 pang lugar: tindahan at convenience store, kainan, gusali, kalye, bangko, klinika at iba pa (mula sa Overture Maps at OpenStreetMap, Disyembre 2026). Iyong mga titik lang na tina-type mo ang dina-download. Puwedeng idagdag ang lungsod o kalye, gaya ng "Ministop Aurora".</li>'
 '<li>Kapag aalis ka na ngayon (o sa loob ng isang oras), ang oras ng jeep, bus, UV at tricycle ay ayon sa live na trapiko sa mga kalsadang dadaanan nito (TomTom). Kung walang live na datos, at para sa light, moderate at heavy, mula ito sa average na bilis na tantiya namin. Sa Auto, heavy tuwing rush hour sa weekday (6 hanggang 9:30 AM, 4:30 hanggang 8 PM) at light sa hatinggabi. Puwedeng piliin ang oras ng alis o ang oras na dapat nandoon ka na; bawat sakay ay tinatantiya ayon sa trapiko sa oras na sasakay ka. Hindi isinasama ang tren kapag sarado na (karaniwang oras, hindi holiday schedule), at mas matagal ang hintay sa jeep at bus mula 11 PM hanggang 4 AM.</li>'
 '<li>Tren: LRT-1 (hanggang Dr. Santos), LRT-2 (hanggang Antipolo) at MRT-3, ang mga linyang tumatakbo sa Metro Manila ngayong Disyembre 2026. Hindi pa bukas ang MRT-7, NSCR at Metro Manila Subway, at suspendido ang PNR sa Metro Manila.</li>'
 '<li>Lalabas ang tricycle sa una o huling bahagi kung walang hintuan na malalakad (hanggang 5 km sa mga bayan sa probinsya). Tantiya lang ang pamasahe nito, at tuwid na linya lang ang guhit nito sa mapa.</li>'
 '<li>Hindi ito app ng DOTr o LTFRB. Laging sundin ang pamasaheng nakapaskil sa sasakyan.</li></ul>',
 '<b>What Commute Mo can and can\'t do</b><ul class="cm-notes">'
 '<li>Covers Metro Manila plus Bulacan, Pampanga, Cavite and Laguna. Current routes from OpenStreetMap (downloaded December 20, 2026) come first: 419 jeepney, 156 city bus (including the free Q City Bus and Pasig Bus), 25 UV Express, 58 P2P and 254 provincial bus routes, plus a few tricycle routes. OpenStreetMap doesn\'t have every route yet, especially in the provinces.</li>'
 '<li>Where OpenStreetMap has no route yet, the app falls back on 1,522 jeepney routes from the government\'s 2015 route list (DOTC/LTFRB GTFS). Those are marked, and some may have changed. Always check the signboard.</li>'
 '<li>Elsewhere in the country: jeepney routes in Baguio, Bacolod, Iloilo and Puerto Princesa traced by GPS by SafeTravelPH (2026); routes from the route plans of Cebu, Cagayan de Oro, Davao, Naga and Tacloban (Lugar.ph); and routes in Batangas, Quezon, Bataan and Bicol from OpenStreetMap. You can search more than 1,300 towns and cities nationwide, but many provinces still have few or no routes.</li>'
 '<li>P2P buses only pick up at terminals and set stops. Provincial buses board only at terminals in Metro Manila, but can be flagged down on the road in the provinces. You can search for a terminal, town, city, barangay, mall, hospital, school or church by name.</li>'
 '<li>As you type, it also searches about 300,000 more places: shops and convenience stores, eateries, buildings, streets, banks, clinics and more (from Overture Maps and OpenStreetMap, December 2026). Only the letters you type are downloaded. Add a city or street to narrow it down, like "Ministop Aurora".</li>'
 '<li>When you leave now (or within the hour), jeep, bus, UV and tricycle times follow live traffic on the roads they take (TomTom). Where there is no live data, and for the light, moderate and heavy times, they use average speeds we estimated. On Auto, it is heavy on weekday rush hours (6 to 9:30 AM, 4:30 to 8 PM) and light late at night. You can pick when you leave or when you need to arrive; each ride is timed with the traffic at the hour you board it. Trains are left out when they are closed (regular hours, not holiday schedules), and jeep and bus waits are longer from 11 PM to 4 AM.</li>'
 '<li>Trains: LRT-1 (to Dr. Santos), LRT-2 (to Antipolo) and MRT-3, the lines running in Metro Manila as of December 2026. MRT-7, NSCR and the Metro Manila Subway aren\'t open yet, and PNR\'s Metro Manila trains are suspended.</li>'
 '<li>Tricycles appear for the first or last stretch when no stop is within walking distance (up to 5 km in provincial towns). Their fare is a guess, and they are drawn as straight lines on the map.</li>'
 '<li>This is not a DOTr or LTFRB app. The fare posted in the vehicle always prevails.</li></ul>', 'div') + '''</div></div>
<p class="tiny">''' + T('Datos ng ruta © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a> (ODbL), DOTC (2015 GTFS, ayon sa Sakay.ph), <a href="https://github.com/safetravelph-developer/parasol-gtfs-philippines-selected-cities" target="_blank" rel="noopener">SafeTravelPH</a> (MIT), <a href="https://github.com/lugarph/lugar-ph-routes" target="_blank" rel="noopener">Lugar.ph</a> (ODbL) at GeoNames (CC BY 4.0). Mga lugar mula rin sa <a href="https://overturemaps.org" target="_blank" rel="noopener">Overture Maps Foundation</a> (CDLA-Permissive-2.0). Hindi kaanib ng DOTr o DOTC ang app na ito.', 'Route data © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a> (ODbL), DOTC (2015 GTFS, as kept by Sakay.ph), <a href="https://github.com/safetravelph-developer/parasol-gtfs-philippines-selected-cities" target="_blank" rel="noopener">SafeTravelPH</a> (MIT), <a href="https://github.com/lugarph/lugar-ph-routes" target="_blank" rel="noopener">Lugar.ph</a> (ODbL) and GeoNames (CC BY 4.0). Places also from the <a href="https://overturemaps.org" target="_blank" rel="noopener">Overture Maps Foundation</a> (CDLA-Permissive-2.0). This app is not affiliated with DOTr or DOTC.', 'span') + '''</p>
''',
 sources=[
  ('SunStar, LTFRB sets new PUV rates effective Sept 28, 2026', 'https://www.sunstar.com.ph/manila/ltfrb-sets-new-puv-rates-effective-sept-28'),
  ('Philstar, DOTr lifts suspension of PUV fare hike (Sept 2026)', 'https://philstar.com/headlines/2026/09/26/2558947/dotr-lifts-suspension-puv-fare-hike'),
  ('Manila Bulletin, MRT-3 and LRT-2 50% fare discount starting March 23, 2026', 'https://mb.com.ph/2026/03/19/mrt-3-lrt-2-to-implement-50-fare-discount-starting-march-23'),
  ('LRTA, tickets and fares', 'https://www.lrta.gov.ph/tickets-and-fares/'),
  ('Philstar, DOTr approves LRT-1 fare increase (Feb 2025)', 'https://www.philstar.com/nation/2025/02/19/2422547/dotr-approves-lrt-1-fare-increase'),
  ('OpenStreetMap, routes in the Philippines (ODbL)', 'https://www.openstreetmap.org/copyright'),
  ('Sakay.ph, DOTC 2015 GTFS', 'https://github.com/sakayph/gtfs'),
  ('SafeTravelPH, PARASOL GTFS for selected cities (MIT)', 'https://github.com/safetravelph-developer/parasol-gtfs-philippines-selected-cities'),
  ('Lugar.ph routes, jeepney route plans by city (ODbL)', 'https://github.com/lugarph/lugar-ph-routes'),
  ('ph-geo, city and town points from GeoNames (CC BY 4.0)', 'https://github.com/kon2raya24/ph-geo'),
  ('Overture Maps Foundation, Places (CDLA-Permissive-2.0)', 'https://docs.overturemaps.org/attribution/'),
 ],
 script='/assets/commute.js', after=['/assets/commute-saved.js', '/assets/commute-log.js']))

APP_CSS = """
.tool{margin:22px 0}.tool h2.sh{margin-top:0}
.out{margin-top:16px}.out .big{font-size:20px;line-height:1.35;margin:0 0 10px}
table.kv{border-collapse:collapse;width:100%;font-size:15.5px;margin:10px 0}table.kv th,table.kv td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}table.kv th{background:var(--band);font-weight:600;width:52%}
ul.chk{list-style:none;padding:0;margin:8px 0}ul.chk li{display:grid;grid-template-columns:28px 1fr;gap:8px;padding:8px 0;border-top:1px solid var(--line)}ul.chk li>span{font-weight:700;font-size:18px}ul.chk .bad>span{color:var(--red)}ul.chk .ok>span{color:var(--green)}ul.chk .edge>span{color:var(--acd)}
details.more-in{margin-top:14px}details.more-in summary{cursor:pointer;font-weight:600;color:var(--acd)}
fieldset.checks{border:0;padding:0;margin:0}fieldset.checks legend{padding:0}
ol.bsteps{display:block;margin:8px 0 0;padding-left:1.2em}ol.bsteps li{margin:6px 0}
ol.pick{list-style:none;padding:0;margin:0}ol.pick li{display:grid;grid-template-columns:36px 1fr;gap:10px;padding:12px 0;border-top:1px solid var(--line)}ol.pick li:first-child{border-top:0}
ol.pick .rk{width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:var(--band);font-weight:700}ol.pick .best .rk{background:var(--acd);color:#fff}
ol.pick .fee{font-size:22px;font-weight:700}ol.pick .tip{margin:6px 0;padding:8px 10px;border-radius:10px;background:var(--greenbg);font-size:15px}
.docs{margin-top:12px}.doc{display:grid;grid-template-columns:24px 1fr auto;gap:10px;align-items:start;padding:12px 0;border-top:1px solid var(--line);cursor:pointer}.doc input{width:20px;height:20px;margin-top:3px;accent-color:#1d5aa6}
.doc .dn{display:flex;flex-direction:column;gap:2px}.doc .df{font-weight:700;white-space:nowrap}.doc .okf{color:var(--green);font-weight:600}
label.ftj{padding:12px;border-radius:12px;background:var(--band)}
.gl{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:12px}.gl a{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;text-decoration:none;color:inherit}.gl a b{display:block;font-size:16.5px;line-height:1.25}.gl a span{display:block;color:var(--soft);font-size:14.5px;margin-top:4px}
.srcs{font-size:14.5px}.srcs li{margin:6px 0}
"""


def render(app, ctx, topic_guides):
    """ctx: SITE, DBAR, BEACON, HEAD_FONTS, dfam_for; topic_guides: list of (lang, url, title, desc)."""
    path = '/%s/' % app['slug']
    tl_g = ''.join('<a href="%s"><b>%s</b><span>%s</span></a>' % (u, esc(t), esc(d)) for l, u, t, d in topic_guides if l == 'tl')
    en_g = ''.join('<a href="%s"><b>%s</b><span>%s</span></a>' % (u, esc(t), esc(d)) for l, u, t, d in topic_guides if l == 'en')
    srcs = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(u), esc(n)) for n, u in app['sources'])
    title, desc, h1, lead = app['title'], app['desc'], app['h1'], app['lead']
    # hreflang pair when the page also has an English twin at /en/<slug>/
    alt = ('<link rel="alternate" hreflang="fil" href="%s%s"><link rel="alternate" hreflang="en" href="%s/en%s">' % (ctx['SITE'], path, ctx['SITE'], path)) if app.get('en') else ''
    ld = app['ld'] if app.get('ld') else f'''<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{esc(h1[0])}","url":"{ctx['SITE']}{path}","applicationCategory":"{app.get('category', 'FinanceApplication')}","description":{json.dumps(desc[0], ensure_ascii=False)},"operatingSystem":"Any","inLanguage":["fil","en"],"offers":{{"@type":"Offer","price":"0","priceCurrency":"PHP"}},"publisher":{{"@type":"Organization","name":"Dunong","url":"https://dunong.org"}}}}</script>'''
    guides = ('<h2 class="sh">%s</h2>\n<div class="gl" data-ab="tl">%s</div>\n<div class="gl" data-ab="en" lang="en">%s</div>' % (T('Mga gabay', 'Guides'), tl_g, en_g)) if (tl_g or en_g) else ''
    return f'''<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="fil">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>/* Tagalog or English, chosen with the buttons at the top and kept on this browser */
(function(){{var l='tl';try{{l=localStorage.getItem('presyo.lang')==='en'?'en':'tl'}}catch(e){{}}document.documentElement.setAttribute('data-l',l);if(l==='en')document.documentElement.lang='en'}})()</script>
<title data-en="{esc(title[1])} · Dunong Presyo">{esc(title[0])} · Dunong Presyo</title>
<meta name="description" content="{esc(desc[0])}">
<link rel="canonical" href="{ctx['SITE']}{path}">{alt}
{app.get('icons', '<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><meta name="theme-color" content="#cfe2f7">')}
<meta property="og:type" content="website"><meta property="og:site_name" content="Dunong Presyo"><meta property="og:title" content="{esc(title[0])}"><meta property="og:description" content="{esc(desc[0])}"><meta property="og:url" content="{ctx['SITE']}{path}"><meta property="og:image" content="{ctx['SITE']}{app.get('og', '/assets/og.png')}"><meta name="twitter:card" content="summary_large_image">
{ld}
{ctx['HEAD_FONTS']}
{app.get('head', '')}<style>{APP_CSS}{app.get('css', '')}</style>
{ctx['BEACON']}
</head>
<body>
{ctx['DBAR']}
<header class="hero"><div class="hero-in">
 <div class="lsw" role="group" aria-label="Wika / Language"><button class="lgb" type="button" data-l="tl" lang="fil" aria-pressed="true">Tagalog</button><button class="lgb" type="button" data-l="en" lang="en" aria-pressed="false">English</button></div>
 <small><a href="/" style="color:inherit">Dunong Presyo</a> · {app['icon']}</small>
 {T(esc(h1[0]), esc(h1[1]), 'h1')}
 {T(esc(lead[0]), esc(lead[1]), 'p')}
</div></header>
<main class="wrap">
{app['main']}
{guides}
<h2 class="sh">{T('Pinagkunan', 'Sources')}</h2>
<ul class="srcs">{srcs}</ul>
<p class="tiny">{T('Hindi ito legal o financial advice. Impormasyon ito mula sa opisyal na pinagkunan, as of ' + CHECKED + '.', 'This is not legal or financial advice. It is information from official sources, as of ' + CHECKED_EN + '.')}</p>
</main>
<footer class="foot"><div class="in"><a href="/">Dunong Presyo</a><a href="/bigas/">{T('₱20 na Bigas', '₱20 Rice')}</a><a href="/padala/">Padala Check</a><a href="/papeles/">{T('Presyo ng Papeles', 'Document Fees')}</a><a href="/krudo/">Krudo</a><a href="/commute/">Commute Mo</a><a href="/guides/" data-en="Guides">Mga gabay</a><span>Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a></span></div></footer>
{ctx['dfam_for'](path)}
{''.join('<script src="%s"></script>' % u for u in app.get('pre', []))}<script src="/assets/presyo.js"></script>
{''.join('<script src="%s"></script>' % u for u in app.get('libs', []))}{('<script src="%s"></script>' % app['script']) if app.get('script') else ''}{''.join('<script src="%s"></script>' % u for u in app.get('after', []))}
</body>
</html>
'''


# ---------------------------------------------------------------- Commute Mo guide pages
import commute_pages
EXTRA_PAGES, _cm_links = commute_pages.build(T, esc, CM_RULES_HTML, CHECKED, CHECKED_EN)
for _a in APPS:
    if _a['slug'] == 'commute':
        _a['main'] += _cm_links
        _a['en'] = True


VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
_ATTR = {'data-en-ph': 'placeholder', 'data-en-al': 'aria-label', 'data-en-title': 'title'}


def to_english(page_html, app, site):
    """English twin of a page: every element with data-en gets its English text (Tagalog kept in data-tl, so the
    language buttons still work), html lang="en", English title and description, and /en/ in its own address."""
    path = '/%s/' % app['slug']
    out, i, cap = [], 0, None  # cap: [tag, depth, start index in out, open tag text, english]
    for m in re.finditer(r'<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<(/?)([a-zA-Z0-9]+)((?:[^>"\']|"[^"]*"|\'[^\']*\')*)>', page_html, re.S):
        text = page_html[i:m.start()]; i = m.end()
        tok = m.group(0)
        if cap is not None:
            cap[5].append(text)
            name = (m.group(2) or '').lower()
            if m.group(2) and name == cap[0]:
                if m.group(1):
                    cap[1] -= 1
                    if cap[1] == 0:
                        inner = ''.join(cap[5])
                        out.append(cap[3].replace(' data-en=', ' data-tl="%s" data-en=' % html.escape(inner, quote=True), 1) + html.unescape(cap[4]) + tok)
                        cap = None
                        continue
                elif not tok.endswith('/>'):
                    cap[1] += 1
            cap[5].append(tok)
            continue
        out.append(text)
        if not m.group(2) or m.group(1):
            out.append(tok); continue
        name = m.group(2).lower(); attrs = m.group(3)
        for a, real in _ATTR.items():
            am = re.search(r'\s%s="([^"]*)"' % a, attrs)
            if am:
                rm = re.search(r'\s%s="([^"]*)"' % real, attrs)
                old = rm.group(1) if rm else ''
                attrs = re.sub(r'\s%s="[^"]*"' % real, '', attrs)
                attrs += ' %s="%s" data-tl-%s="%s"' % (real, am.group(1), real, old)
        tok = '<%s%s>' % (m.group(2), attrs)
        em = re.search(r'\sdata-en="([^"]*)"', attrs)
        if em and name not in VOID and name != 'title':
            cap = [name, 1, len(out), tok, em.group(1), []]
            continue
        if em and name == 'title':
            j = page_html.index('</title>', i)
            out.append(tok + html.unescape(em.group(1)))
            i = j
            continue
        out.append(tok)
    out.append(page_html[i:])
    s = ''.join(out)
    title, desc = app['title'], app['desc']
    s = s.replace('<html lang="fil">', '<html lang="en">', 1)
    s = s.replace("var l='tl';try{l=localStorage.getItem('presyo.lang')==='en'?'en':'tl'}", "var l='en';try{l=localStorage.getItem('presyo.lang')==='tl'?'tl':'en'}", 1)
    s = s.replace('<link rel="canonical" href="%s%s">' % (site, path), '<link rel="canonical" href="%s/en%s">' % (site, path), 1)
    s = s.replace('<meta property="og:url" content="%s%s">' % (site, path), '<meta property="og:url" content="%s/en%s">' % (site, path), 1)
    for a, b in ((desc[0], desc[1]), (title[0], title[1])):
        s = s.replace('content="%s"' % esc(a), 'content="%s"' % esc(b))
    s = s.replace(json.dumps(desc[0], ensure_ascii=False), json.dumps(desc[1], ensure_ascii=False))
    # links between Commute Mo pages stay in English
    s = re.sub(r'href="/commute/', 'href="/en/commute/', s)
    return s
