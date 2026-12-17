# Dunong Presyo tool pages: Utang Check, ₱20 na Bigas, Padala Check, Presyo ng Papeles.
# Built by tools/build.py. Tagalog text is the page text; English sits in data-en and is swapped in by assets/presyo.js.
# Facts as of December 17, 2026. Each page lists its official sources.
import html

def esc(s): return html.escape(s, quote=True)

def T(tl, en, tag='span', attrs=''):
    """Tagalog text with its English version in data-en (both may hold simple markup)."""
    return '<%s%s data-en="%s">%s</%s>' % (tag, (' ' + attrs) if attrs else '', esc(en), tl, tag)

CHECKED = 'Disyembre 17, 2026'
CHECKED_EN = 'December 17, 2026'

APPS = []

# ---------------------------------------------------------------- Utang Check
APPS.append(dict(
 slug='utang', icon='🧾', topic='utang',
 title=('Utang Check: legal ba ang patong ng utang mo?', 'Loan Check: is your loan within the legal limit?'),
 desc=('Libreng calculator: ikumpara ang utang mo sa lending company o loan app sa ceiling ng SEC simula Abril 2026: 6% interest, 12% effective kada buwan, 100% total cost.',
       'Free calculator: compare a loan from a lending company or loan app with the SEC ceilings from April 2026: 6% interest, 12% effective a month, 100% total cost.'),
 h1=('Utang Check', 'Loan Check'),
 lead=('Legal ba ang patong ng utang mo? Ikumpara sa ceiling ng SEC para sa maliliit na utang mula sa lending company at loan app. Sa phone mo lang ito kinukuwenta; walang ipinapadala.',
       'Is the interest on your loan legal? Compare it with the SEC ceilings for small loans from lending companies and loan apps. It is worked out on your phone only; nothing is sent.'),
 main='''
<section class="card tool" aria-labelledby="h-calc">
 <h2 class="sh" id="h-calc">''' + T('Ilagay ang detalye ng utang', 'Enter the loan details') + '''</h2>
 <form id="u-form" autocomplete="off">
  <label class="f"><span>''' + T('Saan ka nangutang?', 'Who did you borrow from?') + '''</span>
   <select class="in" id="u-type">
    <option value="lc" data-en="Lending or financing company, or a loan app">Lending o financing company, o loan app</option>
    <option value="person" data-en="A person (5-6, a neighbor, a friend)">Indibidwal (5-6, kapitbahay, kakilala)</option>
    <option value="card" data-en="Credit card">Credit card</option>
    <option value="bank" data-en="Bank (personal or salary loan)">Bangko (personal o salary loan)</option>
    <option value="pawn" data-en="Pawnshop">Pawnshop (sanla)</option>
    <option value="coop" data-en="Cooperative">Kooperatiba</option>
   </select></label>
  <div class="two">
   <label class="f"><span>''' + T('Halagang inutang (nasa kontrata)', 'Amount borrowed (in the contract)') + '''</span><input class="in" id="u-principal" inputmode="decimal" placeholder="3000"></label>
   <label class="f"><span>''' + T('Talagang natanggap mo <em>(kung may binawas agad)</em>', 'What you actually received <em>(if fees were taken out)</em>') + '''</span><input class="in" id="u-received" inputmode="decimal" data-en-ph="Same as borrowed if nothing was taken out" placeholder="Pareho sa inutang kung walang binawas"></label>
  </div>
  <label class="f"><span>''' + T('Kabuuang babayaran <em>(interest at fees, hindi kasama ang multa)</em>', 'Total you will pay back <em>(interest and fees, not penalties)</em>') + '''</span><input class="in" id="u-total" inputmode="decimal" placeholder="3600"></label>
  <div class="two">
   <label class="f"><span>''' + T('Gaano katagal ang utang?', 'How long is the loan?') + '''</span><input class="in" id="u-term" inputmode="decimal" placeholder="30"></label>
   <label class="f"><span>&nbsp;</span><select class="in" id="u-unit"><option value="d" data-en="days">araw</option><option value="w" data-en="weeks">linggo</option><option value="m" data-en="months">buwan</option></select></label>
  </div>
  <div class="two">
   <label class="f"><span>''' + T('Paano babayaran?', 'How is it paid back?') + '''</span><select class="in" id="u-pay"><option value="one" data-en="All at once at the end">Isang bagsakan sa dulo</option><option value="inst" data-en="Equal installments">Pantay-pantay na hulog</option></select></label>
   <label class="f" id="u-count-row" hidden><span>''' + T('Ilang hulog?', 'How many payments?') + '''</span><input class="in" id="u-count" inputmode="numeric" placeholder="4"></label>
  </div>
  <label class="f"><span>''' + T('Kailan ka nangutang o nag-renew?', 'When did you borrow or renew?') + '''</span><input class="in" id="u-date" type="date"></label>
  <details class="more-in"><summary>''' + T('Dagdag (kung nakasulat sa kontrata)', 'More (if written in the contract)') + '''</summary>
   <div class="two">
    <label class="f"><span>''' + T('Interest rate kada buwan (%)', 'Interest rate per month (%)') + '''</span><input class="in" id="u-nir" inputmode="decimal" placeholder="6"></label>
    <label class="f"><span>''' + T('Multa kapag late, kada buwan (%)', 'Late penalty per month (%)') + '''</span><input class="in" id="u-pen" inputmode="decimal" placeholder="5"></label>
   </div></details>
 </form>
 <div id="u-out" class="out" aria-live="polite"></div>
</section>

<h2 class="sh">''' + T('Ang ceiling ng SEC sa maliliit na utang', 'The SEC ceilings on small loans') + '''</h2>
<p>''' + T('Sa ilalim ng <b>SEC Memorandum Circular No. 14, Series of 2025</b>, ito ang pinakamataas na puwedeng singilin ng lending at financing company at ng kanilang online lending apps:', 'Under <b>SEC Memorandum Circular No. 14, Series of 2025</b>, these are the most that lending and financing companies and their online lending apps may charge:') + '''</p>
<table class="kv">
<tr><th>''' + T('Nominal interest rate', 'Nominal interest rate') + '''</th><td>''' + T('6% kada buwan (mga 0.2% kada araw)', '6% a month (about 0.2% a day)') + '''</td></tr>
<tr><th>''' + T('Effective interest rate (kasama ang processing, service, notarial at iba pang fees)', 'Effective interest rate (with processing, service, notarial and other fees)') + '''</th><td>''' + T('12% kada buwan (mga 0.4% kada araw)', '12% a month (about 0.4% a day)') + '''</td></tr>
<tr><th>''' + T('Multa kapag late o hindi nakabayad', 'Penalty for late or missed payment') + '''</th><td>''' + T('5% kada buwan ng halagang dapat bayaran', '5% a month of the amount due') + '''</td></tr>
<tr><th>''' + T('Kabuuang gastos (interest, fees at multa)', 'Total cost (interest, fees and penalties)') + '''</th><td>''' + T('Hindi lalampas sa 100% ng inutang, gaano man katagal', 'No more than 100% of the amount borrowed, however long it runs') + '''</td></tr>
</table>
<p class="muted">''' + T('Sakop: utang na walang collateral, pang-araw-araw na gamit, ₱10,000 pababa, at hanggang 4 na buwan ang haba, na ginawa, ni-renew o ni-restructure simula Abril 1, 2026.', 'Covered: unsecured, general-purpose loans of ₱10,000 or less, up to 4 months long, made, renewed or restructured from April 1, 2026.') + '''</p>

<h2 class="sh">''' + T('Bago mangutang', 'Before you borrow') + '''</h2>
<ol>
<li>''' + T('Tingnan kung nasa <a href="https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/" target="_blank" rel="noopener">listahan ng SEC ng recorded online lending platforms</a> ang app, at kung wala sa <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/" target="_blank" rel="noopener">listahan ng revoked at suspended</a>.', 'Check that the app is on the <a href="https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/" target="_blank" rel="noopener">SEC list of recorded online lending platforms</a>, and not on the <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/" target="_blank" rel="noopener">revoked and suspended list</a>.', 'span') + '''</li>
<li>''' + T('Hingin ang <b>Disclosure Statement</b> bago pumirma. Ayon sa Truth in Lending Act, dapat malinaw ang lahat ng singil bago matuloy ang utang.', 'Ask for the <b>Disclosure Statement</b> before you sign. Under the Truth in Lending Act, every charge must be made clear before the loan goes through.') + '''</li>
<li>''' + T('Huwag payagan ang app na makita ang contacts at photos mo.', "Don't let the app see your contacts and photos.") + '''</li>
</ol>
<div class="call blue"><span class="i">🛡️</span><div>''' + T('<b>Hina-harass ka ng naniningil?</b><p>Bawal sa ilalim ng SEC MC No. 18, s. 2019 ang pananakot, pagmumura, pagpapahiya at pagkontak sa mga nasa contacts mo na hindi mo guarantor o co-maker. Basahin ang <a href="/guides/legit-ba-ang-lending-app/">gabay</a> at kung <a href="https://bantay.dunong.org/saan-magreport">saan magre-report</a>.</p>', '<b>Is a collector harassing you?</b><p>SEC MC No. 18, s. 2019 bans threats, insults, shaming, and contacting people in your contacts who are not your guarantors or co-makers. Read the <a href="/en/guides/is-the-lending-app-legit/">guide</a> and <a href="https://bantay.dunong.org/en/report">where to report</a>.</p>', 'div') + '''</div></div>
''',
 sources=[
  ('SEC Memorandum Circular No. 14, Series of 2025 (Recalibrated Ceilings on Interest Rates and Other Fees), December 10, 2025', 'https://www.sec.gov.ph/mc-2025/sec-mc-no-14-series-of-2025/'),
  ('SEC, List of Recorded Online Lending Platforms', 'https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/'),
  ('SEC, List of Revoked and Suspended Lending Companies', 'https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/'),
  ('SEC Memorandum Circular No. 18, Series of 2019 (Unfair Debt Collection Practices)', 'https://sec.gov.ph/reportorial-requirements/corporations-with-secondary-licenses/financing-companies/www.sec.gov.ph/mc-2019/mc-no-18-s-2019-prohibition-on-unfair-debt-collection-practices-of-financing-companiesfc-and-lending-companieslc'),
  ('Republic Act No. 3765, Truth in Lending Act, Lawphil', 'https://lawphil.net/statutes/repacts/ra1963/ra_3765_1963.html'),
  ('Manila Bulletin, BSP keeps the 3% monthly cap on credit card interest (November 12, 2026)', 'https://mb.com.ph/2026/11/12/bsp-raises-credit-card-installment-interest-cap-to-15-cash-advance-fee-to-300'),
 ],
 script='/assets/utang.js'))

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
<link rel="canonical" href="{ctx['SITE']}{path}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><meta name="theme-color" content="#cfe2f7">
<meta property="og:type" content="website"><meta property="og:site_name" content="Dunong Presyo"><meta property="og:title" content="{esc(title[0])}"><meta property="og:description" content="{esc(desc[0])}"><meta property="og:url" content="{ctx['SITE']}{path}"><meta property="og:image" content="{ctx['SITE']}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{esc(h1[0])}","url":"{ctx['SITE']}{path}","applicationCategory":"FinanceApplication","operatingSystem":"Any","inLanguage":["fil","en"],"offers":{{"@type":"Offer","price":"0","priceCurrency":"PHP"}},"publisher":{{"@type":"Organization","name":"Dunong","url":"https://dunong.org"}}}}</script>
{ctx['HEAD_FONTS']}
<style>{APP_CSS}</style>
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
<h2 class="sh">{T('Mga gabay', 'Guides')}</h2>
<div class="gl" data-ab="tl">{tl_g}</div>
<div class="gl" data-ab="en" lang="en">{en_g}</div>
<h2 class="sh">{T('Pinagkunan', 'Sources')}</h2>
<ul class="srcs">{srcs}</ul>
<p class="tiny">{T('Hindi ito legal o financial advice. Impormasyon ito mula sa opisyal na pinagkunan, as of ' + CHECKED + '.', 'This is not legal or financial advice. It is information from official sources, as of ' + CHECKED_EN + '.')}</p>
</main>
<footer class="foot"><div class="in"><a href="/">Dunong Presyo</a><a href="/utang/">Utang Check</a><a href="/bigas/">{T('₱20 na Bigas', '₱20 Rice')}</a><a href="/padala/">Padala Check</a><a href="/papeles/">{T('Presyo ng Papeles', 'Document Fees')}</a><a href="/krudo/">Krudo</a><a href="/guides/" data-en="Guides">Mga gabay</a><span>Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a></span></div></footer>
{ctx['dfam_for'](path)}
<script src="/assets/presyo.js"></script>
<script src="{app['script']}"></script>
</body>
</html>
'''
