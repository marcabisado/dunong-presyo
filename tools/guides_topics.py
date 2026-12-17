# Dunong Presyo guides for Utang Check, ₱20 na Bigas, Padala Check and Presyo ng Papeles.
# Each guide has a Tagalog page (/guides/<tl slug>/) and an English page (/en/guides/<en slug>/). Built by tools/build.py.
# Facts as of December 17, 2026; every guide lists its sources, official ones first.

TOPICS = [
  # key, icon, Tagalog name, English name, tool url, tool button (tl, en)
  ('utang', '🧾', 'Utang at interest', 'Loans and interest', '/utang/', ('Buksan ang Utang Check ›', 'Open Loan Check ›')),
  ('bigas', '🍚', '₱20 na bigas', '₱20 rice', '/bigas/', ('Buksan ang ₱20 na Bigas ›', 'Open ₱20 Rice ›')),
  ('padala', '💸', 'Padala', 'Sending money', '/padala/', ('Buksan ang Padala Check ›', 'Open Padala Check ›')),
  ('papeles', '📄', 'Papeles sa gobyerno', 'Government documents', '/papeles/', ('Buksan ang Presyo ng Papeles ›', 'Open Document Fees ›')),
]

S_MC14 = ('SEC Memorandum Circular No. 14, Series of 2025, Recalibrated Ceilings on Interest Rates and Other Fees (signed December 10, 2025; effective April 1, 2026)', 'https://www.sec.gov.ph/mc-2025/sec-mc-no-14-series-of-2025/')
S_MC18 = ('SEC Memorandum Circular No. 18, Series of 2019, Prohibition on Unfair Debt Collection Practices', 'https://sec.gov.ph/reportorial-requirements/corporations-with-secondary-licenses/financing-companies/www.sec.gov.ph/mc-2019/mc-no-18-s-2019-prohibition-on-unfair-debt-collection-practices-of-financing-companiesfc-and-lending-companieslc')
S_OLP = ('SEC, List of Recorded Online Lending Platforms', 'https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/')
S_REV = ('SEC, List of Revoked and Suspended Lending Companies', 'https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/')
S_ADV = ('SEC, Advisories and Notices on lending and financing companies', 'https://www.sec.gov.ph/lending-companies-and-financing-companies-2/advisories-and-notices/')
S_LCL = ('SEC, List of Lending Companies (with Certificate of Authority numbers)', 'https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-lending-companies-2/')
S_TILA = ('Republic Act No. 3765, Truth in Lending Act, Lawphil', 'https://lawphil.net/statutes/repacts/ra1963/ra_3765_1963.html')
S_CONST = ('1987 Constitution, Article III, Section 20 (no imprisonment for debt), Lawphil', 'https://lawphil.net/consti/cons1987.html')
S_BWMC14 = ('BusinessWorld, SEC sets 6% nominal and 12% effective monthly caps for loans up to P10,000 (December 2025)', 'https://www.bworldonline.com/?p=718325')
S_GMAMC14 = ('GMA News, SEC lowers interest rate caps for loans up to P10,000; previous EIR ceiling was 15% a month (December 2025)', 'https://www.gmanetwork.com/news/money/economy/969232/sec-lowers-interest-rate-caps-for-loans-up-to-p10-000/story')
S_CC = ('Manila Bulletin, BSP keeps the 3% monthly cap on credit card interest (November 12, 2026)', 'https://mb.com.ph/2026/11/12/bsp-raises-credit-card-installment-interest-cap-to-15-cash-advance-fee-to-300')
S_INQ_OLA = ('Inquirer, SEC and government agencies boost crackdown on abusive lending practices', 'https://business.inquirer.net/581238/sec-govt-agencies-boost-crackdown-on-abusive-lending-practices')

S_DA_REG = ('DA, DA launches P20 Benteng Bigas Masterlist (PBBM) Registry System, November 24, 2025', 'https://www.da.gov.ph/da-launches-p20-benteng-bigas-masterlist-pbbm-registry-system-for-wider-affordable-rice-access/')
S_DA_APR = ('DA, President Marcos expands P20 rice program amid energy pressures, April 19, 2026', 'https://www.da.gov.ph/president-marcos-expands-p20-rice-program-amid-energy-pressures/')
S_DA_ONL = ('DA, DA assures rice supply amid rising P20 demand; online registration for orderly distribution, April 10, 2026', 'https://www.da.gov.ph/da-assures-rice-supply-amid-rising-p20-demand-online-registration-for-orderly-distribution/')
S_DA_FISH = ('DA, P20 rice now available for registered fisherfolk, August 29, 2025', 'https://www.da.gov.ph/p20-rice-now-available-for-registered-fisherfolk/')
S_DA_FARM = ('DA, 18 NFA warehouses start selling P20 rice to farmers, farm workers, August 13, 2025', 'https://www.da.gov.ph/18-nfa-warehouses-starts-selling-p20-rice-to-farmers-farm-workers/')
S_BENE = ('DA P20 Benefinder', 'https://p20.da.gov.ph/')
S_PCO = ('Presidential Communications Office, P20-per-kilo rice available in KADIWA sites including Levi Town and Barangay San Antonio, Parañaque (May 2025)', 'https://mirror.pco.gov.ph/?p=207431')
S_PNA_STOCK = ('Philippine News Agency, DA assures sufficient supply of P20/kilo rice in Kadiwa sites (April 2026)', 'https://www.pna.gov.ph/articles/1273791')
S_GMA_30 = ('GMA News, P20/kilo rice purchase limit raised to 30 kilos per transaction starting December (November 30, 2026)', 'https://www.gmanetwork.com/news/money/economy/1011185/p20-kilo-rice-purchase-limit-raised-to-30-kilos-per-transaction-starting-december/story/')
S_TRIB_QR = ('Daily Tribune, QR code required to buy P20 rice by March (November 25, 2025)', 'https://tribune.net.ph/2025/11/25/qr-code-required-to-buy-p20-rice-by-march')
S_TRIB_LIM = ('Daily Tribune, DA earmarks P23B for rice program expansion; purchase limits (December 29, 2025)', 'https://tribune.net.ph/2025/12/29/da-earmarks-p23b-for-rice-program-expansion')
S_GMA_APPT = ('GMA News, Guide: how to book an appointment for P20/kilo rice at the Kadiwa site in QC', 'https://www.gmanetwork.com/news/topstories/metro/982909/guide-how-to-book-an-appointment-for-p20-kilo-rice-at-kadiwa-site-in-qc/story')
S_SRP = ('SunStar, DA to set local rice SRP at P53 per kilo (May 19, 2026)', 'https://www.sunstar.com.ph/manila/da-to-set-local-rice-srp-at-p53-per-kilo')
S_DA_PRICE = ('DA, Daily Price Index for NCR wet markets (example: March 15, 2026)', 'https://www.da.gov.ph/wp-content/uploads/2026/03/Daily-Price-Index-March-15-2026.pdf')

S_CEB = ('Cebuana Lhuillier, Money Transfer: Domestic Rates and Charges (checked December 17, 2026)', 'https://cebuanalhuillier.com/money-transfer/')
S_PAL = ('Palawan Pawnshop, Pera Padala Rates (checked December 17, 2026)', 'https://palawanpawnshop.com/pera-padala')
S_LBC = ('LBC Express, Money Remittance rates (checked December 17, 2026)', 'https://www.lbcexpress.com/money-remittance')
S_WU = ('Western Union Philippines, Sulit Padala domestic transfer fees, effective August 20, 2025', 'https://www.westernunion.com/ph/en/sulit-padala-domestic-transfer.html')
S_GC = ('GCash, Fees (checked December 17, 2026)', 'https://gcash.com/terms-and-conditions/fees')
S_GC_IP = ('GCash Help Center, InstaPay transfers cost PHP 10 starting July 4, 2026', 'https://help.gcash.com/hc/articles/360017566414-Transfer-money-to-a-bank-digital-wallet-with-GCash')
S_ML = ('M Lhuillier, Kwarta Padala 101 (rates vary by branch)', 'https://mlhuillier.com/learn/kwarta-padala-101-a-guide-to-sending-money-quick-and-easy/')
S_BSP1238 = ('Inquirer, InstaPay and PESONet; BSP Circular No. 1238 took effect July 4, 2026 (December 1, 2026)', 'https://business.inquirer.net/623490/instapay-pesonet-handle-over-p28-t-transactions')
S_BSP_FEES = ('Inquirer, BSP Circular No. 1238: fees must be reasonable, transparent and proportionate to cost', 'https://business.inquirer.net/?p=595917')
S_GMA_MAYA = ('GMA News, Maya to lower InstaPay transfer fee to P10 effective July 6, 2026; BPI and RCBC remove fees', 'https://www.gmanetwork.com/news/money/companies/993724/maya-instapay-transfer-fee-bank-transfers/story/')
S_PS_RCBC = ('Philstar, More banks to cut, waive online transfer fees (July 5, 2026)', 'https://www.philstar.com/metro/2026/07/05/2539819/more-banks-cut-waive-online-transfer-fees-bsp')
S_GMA_LIST = ('GMA News, List: banks and e-wallets with zero or reduced transfer fees as of July 2026', 'https://www.gmanetwork.com/news/money/companies/994461/list-banks-e-wallets-with-zero-or-reduced-transfer-fees-as-of-july-2026/story/')

S_PSA = ("PSA Citizen's Charter, copy issuance of birth, death and marriage certificates and CENOMAR", 'https://psa.gov.ph/system/files/citizens-charter/CRS-CRSD-8.pdf')
S_PNA_NBI = ('Philippine News Agency, NBI clearance PHP130 and PSA birth certificate PHP155 when obtained personally (2022)', 'https://www.pna.gov.ph/articles/1180904')
S_PNP = ('GMA News, PNP proposes raising the national police clearance fee from P150 (June 2026)', 'https://www.gmanetwork.com/news/topstories/nation/989462/pnp-proposes-police-clearance-fee-p200/story/')
S_DFA = ('DFA, Passport reminders: processing fees', 'https://dfa.gov.ph/100-passport-information/249-reminders')
S_DFA_EXP = ('DFA Consular, expedited passport processing', 'https://consular.dfa.gov.ph/passport?id=75')
S_POST = ('PHLPost, Postal ID fee P550 regular and P650 rush', 'https://phlpost.gov.ph/?p=13478')
S_PHILSYS = ('PSA, Registration to PhilSys is free of charge', 'https://psa.gov.ph/content/beware-philsys-scammers')
S_PHILSYS_LAW = ('PSA notice: initial issuance and renewal of the PhilID are free under Section 7(c)(3) of RA 11055', 'https://psa.gov.ph/content/notice-public-3')
S_TIN = ('Manila Bulletin, BIR: the TIN ID is free and never for sale (April 29, 2026)', 'https://mb.com.ph/2026/04/29/get-your-digital-tin-id-in-the-egov-app')
S_COMELEC = ('Inquirer, Comelec: no fees for voter certifications (November 19, 2026)', 'https://www.inquirer.net/496354/comelec-reminds-public-no-fees-for-voter-certifications/')
S_RA11261 = ('Republic Act No. 11261, First Time Jobseekers Assistance Act, Lawphil', 'https://lawphil.net/statutes/repacts/ra2019/ra_11261_2019.html')
S_DOLE_FTJ = ('Manila Bulletin, DOLE: barangay certification of first-time jobseeker status and at least six months residency (September 2024)', 'https://mb.com.ph/2024/9/22/dole-urges-first-time-job-seekers-to-access-free-documentary-requirements-assistance')
S_RA11032 = ('Republic Act No. 11032, Ease of Doing Business and Efficient Government Service Delivery Act of 2018, Lawphil', 'https://lawphil.net/statutes/repacts/ra2018/ra_11032_2018.html')
S_DILG = ("DILG Citizen's Charter, contact information of ARTA, the 8888 complaint center and Contact Center ng Bayan", 'https://citcha.dilg.gov.ph/service/central')


GUIDES = [
# ================================================================ UTANG 1
dict(key='utang-limit', topic='utang', icon='⚖️', updated='2026-12-17',
 sources=[S_MC14, S_BWMC14, S_GMAMC14, S_CC, S_OLP],
 tl=dict(slug='limit-ng-interest-sa-maliit-na-utang',
  title='Limit ng interest sa maliit na utang: ang bagong ceiling ng SEC (2026)',
  desc='Simula Abril 1, 2026: 6% nominal, 12% effective kada buwan, 5% na multa, at hindi lalampas sa 100% ang kabuuang gastos ng utang na ₱10,000 pababa sa lending company at loan app.',
  h1='Hanggang magkano lang ang puwedeng ipatong sa maliit na utang?',
  lead='May limit na ang patong ng lending company at loan app sa maliliit na utang. Narito kung ano ang sakop, magkano ang limit, at ano ang parusa sa lalabag.',
  body='''
<h2>Ano ang SEC MC No. 14, s. 2025</h2>
<p>Noong Disyembre 10, 2025, naglabas ang Securities and Exchange Commission (SEC) ng <b>Memorandum Circular No. 14, Series of 2025</b>. Itinatakda nito ang pinakamataas na interest at fees na puwedeng singilin ng <b>lending company, financing company at ng kanilang online lending apps</b>. Ipinatupad ito simula <b>Abril 1, 2026</b>.</p>
<p>Dati, 15% kada buwan ang ceiling sa effective interest. Ibinaba ito sa 12%.</p>

<h2>Anong utang ang sakop</h2>
<ul>
<li>Utang na <b>walang collateral</b> at pang-araw-araw na gamit (general-purpose), gaya ng pambayad ng bills o gastusin.</li>
<li><b>₱10,000 pababa</b> ang halaga.</li>
<li><b>Hanggang 4 na buwan</b> ang haba.</li>
<li>Ginawa, ni-renew o ni-restructure <b>simula Abril 1, 2026</b>.</li>
</ul>

<h2>Ang apat na limit</h2>
<table>
<tr><th>Singil</th><th>Limit</th></tr>
<tr><td>Nominal interest rate (ang nakasulat na interest)</td><td>6% kada buwan, mga 0.2% kada araw</td></tr>
<tr><td>Effective interest rate (interest kasama ang processing, service, notarial, documentary stamp at iba pang fees)</td><td>12% kada buwan, mga 0.4% kada araw</td></tr>
<tr><td>Multa kapag late o hindi nakabayad</td><td>5% kada buwan ng halagang dapat bayaran</td></tr>
<tr><td>Kabuuang gastos: interest, fees at multa</td><td>Hindi lalampas sa 100% ng inutang, gaano man ito katagal hindi nababayaran</td></tr>
</table>
<p>Halimbawa: umutang ka ng ₱5,000 na babayaran sa loob ng isang buwan. Hanggang ₱600 lang ang puwedeng kabuuang interest at fees (12%), kaya hanggang ₱5,600 ang babayaran. At kahit ma-late ka nang matagal, hindi dapat lumampas sa ₱5,000 ang lahat ng interest, fees at multa.</p>

<h2>Bawal ang paikot</h2>
<p>Ayon sa circular, paglabag din ang pag-iwas sa limit sa pamamagitan ng paghahati ng utang, pag-restructure, pagpapalit ng tawag sa fees, paglilipat ng haba ng utang, pekeng collateral o pekeng guarantor, at iba pang nakatagong singil.</p>

<h2>Parusa sa lalabag</h2>
<ul>
<li><b>Unang paglabag:</b> multang ₱50,000.</li>
<li><b>Ikalawa:</b> multang hindi bababa sa doble nito at hanggang ₱1,000,000, at puwedeng suspindihin ang pagpapautang nang 60 araw.</li>
<li><b>Ikatlo:</b> pagbawi ng Certificate of Authority at Certificate of Incorporation ng kumpanya.</li>
</ul>

<h2>Hindi sakop</h2>
<p>Hindi sakop ng circular na ito ang bangko, pawnshop, kooperatiba at indibidwal na nagpapautang. Ang credit card ay may sariling limit mula sa BSP: <b>3% kada buwan</b> sa interest. Kahit hindi sakop, mabuting ikumpara ang tunay na interest bago mangutang. <a href="/utang/">Kuwentahin sa Utang Check</a>.</p>
<p class="note">Batay sa SEC MC No. 14, s. 2025, as of Disyembre 2026. Hindi ito legal advice. Para sa sarili mong kaso, sumangguni sa SEC o sa abogado.</p>
'''),
 en=dict(slug='interest-limits-on-small-loans',
  title='Interest limits on small loans: the new SEC ceilings (2026)',
  desc='From April 1, 2026: 6% nominal and 12% effective interest a month, a 5% penalty cap, and total costs capped at 100% for loans of ₱10,000 or less from lending companies and loan apps.',
  h1='How much can a lender charge on a small loan?',
  lead='Lending companies and loan apps now have a limit on what they can charge for small loans. Here is what is covered, what the limits are, and the penalties for breaking them.',
  body='''
<h2>What SEC MC No. 14, s. 2025 is</h2>
<p>On December 10, 2025, the Securities and Exchange Commission (SEC) issued <b>Memorandum Circular No. 14, Series of 2025</b>. It sets the most that <b>lending companies, financing companies and their online lending apps</b> may charge in interest and fees. It took effect on <b>April 1, 2026</b>.</p>
<p>The ceiling on effective interest used to be 15% a month. It is now 12%.</p>

<h2>Which loans are covered</h2>
<ul>
<li><b>Unsecured</b>, general-purpose loans, such as money for bills or daily expenses.</li>
<li>Amounts of <b>₱10,000 or less</b>.</li>
<li>Terms of <b>up to 4 months</b>.</li>
<li>Made, renewed or restructured <b>from April 1, 2026</b>.</li>
</ul>

<h2>The four limits</h2>
<table>
<tr><th>Charge</th><th>Limit</th></tr>
<tr><td>Nominal interest rate (the stated interest)</td><td>6% a month, about 0.2% a day</td></tr>
<tr><td>Effective interest rate (interest plus processing, service, notarial, documentary stamp and other fees)</td><td>12% a month, about 0.4% a day</td></tr>
<tr><td>Penalty for late or missed payment</td><td>5% a month of the amount due</td></tr>
<tr><td>Total cost: interest, fees and penalties</td><td>No more than 100% of the amount borrowed, however long it stays unpaid</td></tr>
</table>
<p>Example: you borrow ₱5,000 to pay back in one month. Interest and fees together can be at most ₱600 (12%), so you pay back at most ₱5,600. Even if you pay very late, all interest, fees and penalties together should not go above ₱5,000.</p>

<h2>Workarounds are banned</h2>
<p>The circular also counts as a violation any way around the limits, such as splitting a loan, restructuring it, renaming fees, shifting the loan term, fake collateral or guarantors, and other hidden charges.</p>

<h2>Penalties for lenders</h2>
<ul>
<li><b>First offense:</b> a ₱50,000 fine.</li>
<li><b>Second:</b> a fine of at least twice that, up to ₱1,000,000, and the lending business can be suspended for 60 days.</li>
<li><b>Third:</b> the company's Certificate of Authority and Certificate of Incorporation are revoked.</li>
</ul>

<h2>Not covered</h2>
<p>Banks, pawnshops, cooperatives and individual lenders are not covered by this circular. Credit cards have their own BSP limit: <b>3% a month</b> in interest. Even when a loan is not covered, it is worth working out the real interest before you borrow. <a href="/utang/">Try it in Loan Check</a>.</p>
<p class="note">Based on SEC MC No. 14, s. 2025, as of December 2026. This is not legal advice. For your own case, ask the SEC or a lawyer.</p>
''')),

# ================================================================ UTANG 2
dict(key='utang-compute', topic='utang', icon='🧮', updated='2026-12-17',
 sources=[S_MC14, S_TILA, S_BWMC14],
 tl=dict(slug='paano-kuwentahin-ang-totoong-interest',
  title='Paano kuwentahin ang totoong interest ng utang: 5-6, loan app at hulugan',
  desc='Bakit mas mataas ang tunay na interest kapag may binawas agad o araw-araw ang hulog. Simpleng formula at totoong halimbawa ng 5-6 at loan app.',
  h1='Paano kuwentahin ang totoong interest ng utang',
  lead='"20% lang" daw ang patong. Pero kapag binawasan agad ang pera mo o araw-araw kang naghuhulog, mas mataas ang tunay na interest. Ganito ito kuwentahin.',
  body='''
<h2>Nominal at effective interest</h2>
<ul>
<li><b>Nominal interest</b>: ang rate na nakasulat sa kontrata, batay sa halagang inutang.</li>
<li><b>Effective interest</b>: ang tunay na gastos ng utang. Kasama rito ang lahat ng fees, at ang epekto ng binawas agad at ng maagang paghuhulog.</li>
</ul>
<p>Sa ilalim ng Truth in Lending Act, dapat ipaalam ng nagpapautang ang lahat ng singil bago matuloy ang utang. Sa ceiling ng SEC para sa maliliit na utang, ang effective interest ang may limit na 12% kada buwan.</p>

<h2>Ang simpleng formula</h2>
<p><b>Flat na rate kada buwan = (kabuuang babayaran − talagang natanggap) ÷ talagang natanggap ÷ bilang ng buwan</b></p>
<p>Gamitin ang <b>talagang natanggap</b>, hindi ang nakasulat na inutang. Kung ₱3,000 ang inutang pero ₱2,400 lang ang pumasok sa GCash mo, ₱2,400 ang tunay na hiniram mo.</p>

<h2>Halimbawa 1: loan app na may binawas agad</h2>
<p>Inutang: ₱3,000. Natanggap: ₱2,400 (₱600 ang "service fee" na binawas). Babayaran: ₱3,000 pagkalipas ng 7 araw.</p>
<ul>
<li>Gastos ng utang: ₱3,000 − ₱2,400 = <b>₱600</b>.</li>
<li>Sa isang linggo, 25% na ito ng natanggap mo.</li>
<li>Katumbas ng mga <b>107% kada buwan</b> kung flat, at mas mataas pa kung effective. Malayo ito sa 12% na limit ng SEC.</li>
</ul>

<h2>Halimbawa 2: 5-6 na araw-araw ang hulog</h2>
<p>Inutang at natanggap: ₱1,000. Babayaran: ₱1,200, hinuhulugan ng ₱40 araw-araw nang 30 araw.</p>
<ul>
<li>Flat na rate: 20% kada buwan.</li>
<li>Pero simula ikalawang araw, nagbabalik ka na ng pera, kaya hindi mo nagagamit ang buong ₱1,000 nang isang buwan. Kapag isinama ito, ang effective interest ay mga <b>44% kada buwan</b>, ayon sa kuwenta ng Utang Check.</li>
</ul>

<h2>Halimbawa 3: pasok sa limit</h2>
<p>Inutang at natanggap: ₱5,000. Babayaran: ₱5,600 pagkalipas ng 30 araw. Gastos: ₱600, o 12% ng natanggap sa isang buwan. Eksaktong nasa ceiling ng SEC.</p>

<h2>Mga tanong bago pumirma</h2>
<ol>
<li>Magkano ang talagang matatanggap ko?</li>
<li>Magkano lahat ang babayaran ko, at kailan?</li>
<li>May fees bang binabawas agad o idinadagdag?</li>
<li>Magkano ang multa kapag late?</li>
<li>Puwede ko bang makita ang Disclosure Statement?</li>
</ol>
<p>Ilagay ang mga sagot sa <a href="/utang/">Utang Check</a> para makita ang flat at effective na rate.</p>
<p class="note">Ang effective rate sa mga halimbawa ay kinuwenta ng Utang Check, gamit ang 30 araw bilang isang buwan. Hindi ito legal o financial advice.</p>
'''),
 en=dict(slug='how-to-work-out-the-real-interest',
  title='How to work out the real interest on a loan: 5-6, loan apps and installments',
  desc='Why the real interest is higher when money is taken out up front or paid back daily. A simple formula and real examples for 5-6 and loan apps.',
  h1='How to work out the real interest on a loan',
  lead='The lender says it is "only 20%". But when money is taken out up front or you pay back every day, the real interest is higher. Here is how to work it out.',
  body='''
<h2>Nominal and effective interest</h2>
<ul>
<li><b>Nominal interest</b>: the rate written in the contract, based on the amount borrowed.</li>
<li><b>Effective interest</b>: the real cost of the loan. It includes every fee, and the effect of deductions up front and of paying back early.</li>
</ul>
<p>Under the Truth in Lending Act, the lender must disclose every charge before the loan goes through. In the SEC ceilings for small loans, it is the effective interest that is capped at 12% a month.</p>

<h2>The simple formula</h2>
<p><b>Flat rate per month = (total you pay back − what you actually received) ÷ what you actually received ÷ number of months</b></p>
<p>Use <b>what you actually received</b>, not the amount written in the contract. If you borrowed ₱3,000 but only ₱2,400 reached your GCash, you really borrowed ₱2,400.</p>

<h2>Example 1: a loan app that takes fees up front</h2>
<p>Borrowed: ₱3,000. Received: ₱2,400 (a ₱600 "service fee" was taken out). Pay back: ₱3,000 after 7 days.</p>
<ul>
<li>Cost of the loan: ₱3,000 − ₱2,400 = <b>₱600</b>.</li>
<li>That is 25% of what you received, in one week.</li>
<li>It works out to about <b>107% a month</b> flat, and more as an effective rate. That is far above the SEC's 12% limit.</li>
</ul>

<h2>Example 2: 5-6 paid daily</h2>
<p>Borrowed and received: ₱1,000. Pay back: ₱1,200, at ₱40 a day for 30 days.</p>
<ul>
<li>Flat rate: 20% a month.</li>
<li>But you start paying back on day two, so you never have the full ₱1,000 for the whole month. Counting that, the effective interest is about <b>44% a month</b>, as worked out by Loan Check.</li>
</ul>

<h2>Example 3: within the limit</h2>
<p>Borrowed and received: ₱5,000. Pay back: ₱5,600 after 30 days. Cost: ₱600, or 12% of what you received in one month. That is right at the SEC ceiling.</p>

<h2>Questions to ask before you sign</h2>
<ol>
<li>How much will I actually receive?</li>
<li>How much will I pay back in total, and when?</li>
<li>Are any fees taken out up front or added on?</li>
<li>What is the penalty if I pay late?</li>
<li>Can I see the Disclosure Statement?</li>
</ol>
<p>Put the answers into <a href="/utang/">Loan Check</a> to see the flat and effective rates.</p>
<p class="note">The effective rates in the examples were worked out by Loan Check, counting 30 days as one month. This is not legal or financial advice.</p>
''')),

# ================================================================ UTANG 3
dict(key='utang-legit', topic='utang', icon='🛡️', updated='2026-12-17',
 sources=[S_OLP, S_LCL, S_REV, S_ADV, S_MC18, S_MC14, S_INQ_OLA, S_CONST],
 tl=dict(slug='legit-ba-ang-lending-app',
  title='Legit ba ang lending app? Paano i-check sa SEC at ano ang karapatan mo sa paniningil',
  desc='Paano tingnan sa listahan ng SEC kung rehistrado o revoked ang lending app, at ano ang bawal sa paniningil ayon sa SEC MC No. 18, s. 2019. Saan magre-report.',
  h1='Legit ba ang lending app, at ano ang karapatan mo kapag sinisingil?',
  lead='Bago mangutang sa app, tingnan muna sa SEC. At kung hina-harass ka ng naniningil, may mga bawal na sila at may puwede kang gawin.',
  body='''
<h2>Paano i-check sa SEC</h2>
<ol>
<li><b>Hanapin ang app sa <a href="https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/" target="_blank" rel="noopener">List of Recorded Online Lending Platforms</a>.</b> Nakalista rito ang lending at financing company, ang SEC number nila, at ang pangalan ng apps nila. Pindutin ang Ctrl+F (o "Find in page" sa phone) at i-type ang pangalan ng app.</li>
<li><b>Tingnan ang kumpanya sa <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-lending-companies-2/" target="_blank" rel="noopener">List of Lending Companies</a></b>, kung saan nakalagay ang Certificate of Authority number nila.</li>
<li><b>Siguraduhing wala sa <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/" target="_blank" rel="noopener">List of Revoked and Suspended Lending Companies</a></b>.</li>
<li><b>Basahin ang <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/advisories-and-notices/" target="_blank" rel="noopener">Advisories and Notices</a></b> ng SEC tungkol sa lending companies.</li>
</ol>
<p>Kung wala ang app sa listahan, o revoked ang kumpanya, huwag mangutang dito.</p>

<h2>Ano ang bawal sa paniningil</h2>
<p>Sa ilalim ng <b>SEC Memorandum Circular No. 18, Series of 2019</b>, puwedeng maningil ang lending at financing company at ang collection agency nila sa makatwiran at legal na paraan. Pero bawal ang:</p>
<ul>
<li>Pananakot o paggamit ng dahas o krimen laban sa iyo, sa reputasyon mo o sa ari-arian mo.</li>
<li>Pagmumura, pang-iinsulto o bastos na salita.</li>
<li>Paglalathala ng pangalan mo at personal na impormasyon para ipahiya ka.</li>
<li>Pagsisinungaling o panlilinlang para maningil o makakuha ng impormasyon.</li>
<li><b>Pagkontak sa mga nasa contact list mo na hindi mo guarantor o co-maker</b>, kahit pumayag ka pa sa app.</li>
</ul>
<p>Pananagutan ng lending company ang ginagawa ng collection agency nila.</p>

<h2>Makukulong ba ako kapag hindi nakabayad?</h2>
<p>Ayon sa Saligang Batas (Article III, Section 20), walang makukulong dahil lang sa utang. Obligasyon pa rin ang utang at puwede kang kasuhan para singilin ito, pero ang banta na "ipapakulong ka bukas" dahil lang hindi ka nakabayad ay hindi totoo.</p>

<h2>Kung hina-harass ka</h2>
<ol>
<li><b>I-screenshot ang lahat</b>: text, chat, tawag, numero at pangalan ng app.</li>
<li><b>Sabihan ang pamilya at kaibigan</b> na huwag pansinin ang mga mensahe.</li>
<li><b>I-report sa SEC</b> ang abusadong paniningil. Ayon sa mga ahensya, ang reklamo sa unfair debt collection ay puwedeng isampa sa SEC, at ang harassment, fraud o scam ay puwede ring i-report sa NBI at PNP.</li>
<li><b>Kung ginamit ang contacts o personal data mo</b>, puwede ring magreklamo sa National Privacy Commission.</li>
</ol>
<p>Nasa <a href="https://bantay.dunong.org/saan-magreport">Dunong Bantay</a> ang mga contact ng SEC, NPC, PNP at NBI.</p>
<p class="note">Batay sa SEC MC No. 18, s. 2019, SEC MC No. 14, s. 2025, mga listahan ng SEC at sa Saligang Batas, as of Disyembre 2026. Hindi ito legal advice.</p>
'''),
 en=dict(slug='is-the-lending-app-legit',
  title='Is the lending app legit? How to check with the SEC and your rights when a collector calls',
  desc='How to check the SEC lists to see if a lending app is registered or revoked, and what collectors may not do under SEC MC No. 18, s. 2019. Where to report.',
  h1='Is the lending app legit, and what are your rights when you are being collected from?',
  lead='Before borrowing from an app, check with the SEC first. And if a collector is harassing you, there are things they are not allowed to do, and things you can do.',
  body='''
<h2>How to check with the SEC</h2>
<ol>
<li><b>Look for the app on the <a href="https://sec.gov.ph/lending-companies-and-financing-companies-2/list-of-recorded-online-lending-platforms/" target="_blank" rel="noopener">List of Recorded Online Lending Platforms</a>.</b> It lists lending and financing companies, their SEC numbers and the names of their apps. Press Ctrl+F (or "Find in page" on a phone) and type the app's name.</li>
<li><b>Check the company on the <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-lending-companies-2/" target="_blank" rel="noopener">List of Lending Companies</a></b>, which shows their Certificate of Authority number.</li>
<li><b>Make sure it is not on the <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/list-of-revoked-and-suspended-lending-companies/" target="_blank" rel="noopener">List of Revoked and Suspended Lending Companies</a></b>.</li>
<li><b>Read the SEC's <a href="https://www.sec.gov.ph/lending-companies-and-financing-companies-2/advisories-and-notices/" target="_blank" rel="noopener">Advisories and Notices</a></b> on lending companies.</li>
</ol>
<p>If the app is not on the list, or the company is revoked, don't borrow from it.</p>

<h2>What collectors may not do</h2>
<p>Under <b>SEC Memorandum Circular No. 18, Series of 2019</b>, lending and financing companies and their collection agencies may collect by reasonable and legal means. They may not:</p>
<ul>
<li>Threaten or use violence or criminal means against you, your reputation or your property.</li>
<li>Use obscene, insulting or profane language.</li>
<li>Publish your name and personal information to shame you.</li>
<li>Lie or use deception to collect or to get information.</li>
<li><b>Contact people in your contact list who are not your guarantors or co-makers</b>, even if you agreed to it in the app.</li>
</ul>
<p>The lending company is responsible for what its collection agency does.</p>

<h2>Can I go to jail for not paying?</h2>
<p>Under the Constitution (Article III, Section 20), no one may be imprisoned for debt. A debt is still an obligation and you can be sued to collect it, but a threat that you will be "jailed tomorrow" just for not paying is false.</p>

<h2>If you are being harassed</h2>
<ol>
<li><b>Screenshot everything</b>: texts, chats, calls, numbers and the app's name.</li>
<li><b>Tell your family and friends</b> to ignore the messages.</li>
<li><b>Report abusive collection to the SEC.</b> Government agencies say complaints about unfair debt collection can be filed with the SEC, and harassment, fraud or scams can also be reported to the NBI and PNP.</li>
<li><b>If your contacts or personal data were misused</b>, you can also complain to the National Privacy Commission.</li>
</ol>
<p><a href="https://bantay.dunong.org/en/report">Dunong Bantay</a> lists the contacts of the SEC, NPC, PNP and NBI.</p>
<p class="note">Based on SEC MC No. 18, s. 2019, SEC MC No. 14, s. 2025, SEC lists and the Constitution, as of December 2026. This is not legal advice.</p>
''')),

# ================================================================ BIGAS 1
dict(key='bigas-who', topic='bigas', icon='🪪', updated='2026-12-17',
 sources=[S_DA_REG, S_GMA_30, S_DA_FISH, S_DA_FARM, S_TRIB_QR, S_TRIB_LIM, S_BENE, S_DA_ONL],
 tl=dict(slug='sino-ang-puwede-sa-20-na-bigas',
  title='Sino ang puwedeng bumili ng ₱20 na bigas at paano mag-register (QR code)',
  desc='Mga sektor na kasama sa Benteng Bigas, Meron Na! ng DA, ano ang dadalhin, paano makuha ang QR code at P20 Benefinder, at ilang kilo ang puwede kada buwan.',
  h1='Sino ang puwedeng bumili ng ₱20 na bigas, at paano mag-register?',
  lead='Hindi lahat ay puwede pang bumili ng ₱20 kada kilong bigas. Narito kung sino ang kasama, ano ang dadalhin, at paano kumuha ng QR code.',
  body='''
<h2>Ano ang ₱20 na bigas</h2>
<p>Ang <b>"Benteng Bigas, Meron Na!"</b> ay programa ng Department of Agriculture (DA) na nagbebenta ng bigas sa ₱20 kada kilo sa piling sektor. Galing sa National Food Authority ang bigas. Ayon sa DA, tatakbo ang programa hanggang <b>Hunyo 2028</b>.</p>

<h2>Sino ang kasama</h2>
<p>Ayon sa DA, ang unang sakop ay:</p>
<ul><li>Senior citizens</li><li>Solo parents</li><li>Persons with disabilities (PWD)</li><li>Indigents</li><li>Indigenous peoples</li></ul>
<p>Idinagdag pagkatapos ang:</p>
<ul><li>Minimum wage earners</li><li>Magsasaka ng palay at mangingisda</li><li>Tricycle at jeepney drivers</li><li>Beneficiaries ng Walang Gutom program ng DSWD</li></ul>
<p>Sinabi rin ng DA na plano nilang isama ang mga guro, security guard, bus driver at delivery rider. Sa mga ulat noong Nobyembre 2026, nabanggit din ang public transport workers.</p>

<h2>Paano mag-register at kumuha ng QR</h2>
<ol>
<li><b>Pumunta sa itinalagang ₱20 outlet</b> at magdala ng <b>valid ID</b> para sa verification.</li>
<li>Pagkatapos ma-register, bibigyan ka ng <b>QR code</b>. Ito ang ipapakita mo tuwing bibili.</li>
<li>Kung naka-register ka na, buksan ang <a href="https://p20.da.gov.ph/" target="_blank" rel="noopener">P20 Benefinder</a> ng DA para tingnan ang status mo at i-generate ang QR bago bumili.</li>
<li>Hinihikayat din ng DA ang online registration para maiwasan ang siksikan at pang-aabuso sa programa.</li>
</ol>
<p>Ayon sa ulat noong Nobyembre 2025, sinabi ng DA na simula Marso 1, 2026, hindi na makakabili nang walang QR code.</p>
<p><b>Para sa magsasaka at mangingisda:</b> puwedeng ipakita ang RSBSA o FishR ID, o ang QR mula sa online registration.</p>

<h2>Ilang kilo ang puwede</h2>
<ul>
<li>Ayon sa ulat noong Disyembre 2025, hanggang <b>30 kilo kada buwan</b> ang senior citizens, at <b>10 kilo</b> ang ibang beneficiaries.</li>
<li>Simula <b>Disyembre 2026</b>, ayon sa advisory ng programa, puwede nang bilhin ang buong buwanang allocation sa isang transaksyon, hanggang 30 kilo.</li>
</ul>

<h2>Paalala</h2>
<ul>
<li>Iniulat ng DA na may mga gumagamit ng <b>pekeng ID</b>. Huwag gawin ito; para sa mga talagang nangangailangan ang programa.</li>
<li>Sa ₱20 outlet o sa opisyal na online channels ng DA lang mag-register. Huwag magbayad o magbigay ng personal na impormasyon sa sinumang nag-aalok na "ipa-register" ka.</li>
</ul>
<p><a href="/bigas/">Alamin sa ₱20 na Bigas kung kasama ka at magkano ang matitipid mo</a>.</p>
<p class="note">Batay sa mga anunsiyo ng DA at mga ulat ng balita, as of Disyembre 2026. Nagbabago ang sakop at patakaran; sundin ang pinakabagong advisory ng DA.</p>
'''),
 en=dict(slug='who-can-buy-p20-rice',
  title='Who can buy ₱20 rice and how to register (QR code)',
  desc="The sectors covered by the DA's Benteng Bigas, Meron Na!, what to bring, how to get your QR code from the P20 Benefinder, and how many kilos a month you can buy.",
  h1='Who can buy ₱20 rice, and how do you register?',
  lead='Not everyone can buy ₱20-a-kilo rice yet. Here is who is covered, what to bring, and how to get your QR code.',
  body='''
<h2>What the ₱20 rice is</h2>
<p><b>"Benteng Bigas, Meron Na!"</b> is a Department of Agriculture (DA) program that sells rice at ₱20 a kilo to certain sectors. The rice comes from the National Food Authority. The DA says the program will run until <b>June 2028</b>.</p>

<h2>Who is covered</h2>
<p>According to the DA, the program first covered:</p>
<ul><li>Senior citizens</li><li>Solo parents</li><li>Persons with disabilities (PWDs)</li><li>Indigents</li><li>Indigenous peoples</li></ul>
<p>It later added:</p>
<ul><li>Minimum wage earners</li><li>Rice farmers and fisherfolk</li><li>Tricycle and jeepney drivers</li><li>Beneficiaries of the DSWD's Walang Gutom program</li></ul>
<p>The DA also said it plans to include teachers, security guards, bus drivers and delivery riders. Reports in November 2026 also mention public transport workers.</p>

<h2>How to register and get your QR</h2>
<ol>
<li><b>Go to a designated ₱20 outlet</b> and bring a <b>valid ID</b> for verification.</li>
<li>Once registered, you get a <b>QR code</b>. You show it every time you buy.</li>
<li>If you are already registered, open the DA's <a href="https://p20.da.gov.ph/" target="_blank" rel="noopener">P20 Benefinder</a> to check your status and generate your QR before buying.</li>
<li>The DA also encourages online registration to avoid crowding and abuse of the program.</li>
</ol>
<p>According to a November 2025 report, the DA said that from March 1, 2026, you could no longer buy without a QR code.</p>
<p><b>For farmers and fisherfolk:</b> you can show your RSBSA or FishR ID, or the QR from the online registration.</p>

<h2>How many kilos</h2>
<ul>
<li>According to a December 2025 report, senior citizens can buy up to <b>30 kilos a month</b>, and other beneficiaries <b>10 kilos</b>.</li>
<li>From <b>December 2026</b>, according to the program's advisory, you can buy your whole monthly allocation in one transaction, up to 30 kilos.</li>
</ul>

<h2>Reminders</h2>
<ul>
<li>The DA reported buyers using <b>fake IDs</b>. Don't do this; the program is for people who really need it.</li>
<li>Register only at a ₱20 outlet or through the DA's official online channels. Don't pay or give personal details to anyone who offers to "register" you.</li>
</ul>
<p><a href="/bigas/">Check in ₱20 Rice whether you qualify and how much you save</a>.</p>
<p class="note">Based on DA announcements and news reports, as of December 2026. Coverage and rules change; follow the DA's latest advisory.</p>
''')),

# ================================================================ BIGAS 2
dict(key='bigas-where', topic='bigas', icon='📍', updated='2026-12-17',
 sources=[S_DA_APR, S_PCO, S_PNA_STOCK, S_GMA_APPT, S_GMA_30, S_DA_REG],
 tl=dict(slug='saan-mabibili-ang-20-na-bigas',
  title='Saan mabibili ang ₱20 na bigas sa Metro Manila at Parañaque',
  desc='Saan ibinebenta ang ₱20 na bigas: KADIWA, NFA warehouse, LGU at accredited sellers. Paano hanapin ang pinakamalapit na outlet, at mga site na binanggit sa Parañaque.',
  h1='Saan mabibili ang ₱20 na bigas?',
  lead='Daan-daan na ang ₱20 rice outlets sa buong bansa, pero walang iisang madaling mapa. Ganito hanapin ang pinakamalapit sa iyo.',
  body='''
<h2>Saan ito ibinebenta</h2>
<p>Ayon sa DA, ibinebenta ang ₱20 na bigas sa:</p>
<ul>
<li><b>KADIWA ng Pangulo</b> outlets</li>
<li><b>NFA warehouses</b></li>
<li><b>Local government units (LGU)</b> at iba pang ahensya ng gobyerno</li>
<li>Iba pang seller na accredited ng <b>Food Terminal Inc. (FTI)</b></li>
</ul>
<p>Noong unang quarter ng 2026, may <b>932</b> na selling sites sa buong bansa, at target ng DA na umabot sa <b>1,800</b> bago matapos ang 2026.</p>

<h2>Paano hanapin ang pinakamalapit</h2>
<ol>
<li><b>Magtanong sa barangay o city hall.</b> Ang LGU ang madalas na kasama ng DA sa pagbebenta, at alam nila ang schedule.</li>
<li><b>Sundan ang opisyal na page na "Benteng Bigas, Meron Na!"</b> sa Facebook at ang website ng DA. Dito inilalabas ang bagong sites at advisories.</li>
<li><b>Tingnan kung may appointment system.</b> Sa ilang site, gaya ng KADIWA sa Bureau of Animal Industry sa Quezon City, kailangang mag-book muna online.</li>
</ol>

<h2>Sa Parañaque</h2>
<p>Noong Mayo 2025, binanggit ng Presidential Communications Office ang mga site sa <b>Levi Town</b> at <b>Barangay San Antonio</b> sa Parañaque. Tiyakin muna sa barangay kung bukas pa ang mga ito at kung kailan, bago pumunta.</p>

<h2>Bago pumunta</h2>
<ul>
<li><b>Dalhin ang valid ID at QR code</b> mo.</li>
<li><b>Magsama ng kasama</b> na tutulong magbuhat, lalo na kung 30 kilo ang bibilhin. Ito mismo ang payo ng programa.</li>
<li><b>Magtanong muna kung may stock.</b> Noong Abril 2026, pansamantalang naubos ang ₱20 na bigas sa ilang KADIWA site dahil sa dami ng bumibili, bagaman sinabi ng DA na sapat ang supply.</li>
</ul>
<p><a href="/bigas/">Tingnan sa ₱20 na Bigas kung kasama ka</a>.</p>
<p class="note">Batay sa mga anunsiyo ng DA, PCO at PNA at mga ulat ng balita, as of Disyembre 2026. Nagbabago ang listahan ng sites; ang DA at ang LGU ninyo ang may pinakabagong impormasyon.</p>
'''),
 en=dict(slug='where-to-buy-p20-rice',
  title='Where to buy ₱20 rice in Metro Manila and Parañaque',
  desc='Where ₱20 rice is sold: KADIWA, NFA warehouses, LGUs and accredited sellers. How to find the nearest outlet, and sites named in Parañaque.',
  h1='Where can you buy ₱20 rice?',
  lead='There are hundreds of ₱20 rice outlets across the country, but no single easy map. Here is how to find the nearest one.',
  body='''
<h2>Where it is sold</h2>
<p>According to the DA, ₱20 rice is sold at:</p>
<ul>
<li><b>KADIWA ng Pangulo</b> outlets</li>
<li><b>NFA warehouses</b></li>
<li><b>Local government units (LGUs)</b> and other government agencies</li>
<li>Other sellers accredited by <b>Food Terminal Inc. (FTI)</b></li>
</ul>
<p>In the first quarter of 2026 there were <b>932</b> selling sites nationwide, and the DA aims to reach <b>1,800</b> by the end of 2026.</p>

<h2>How to find the nearest one</h2>
<ol>
<li><b>Ask your barangay or city hall.</b> LGUs often sell together with the DA and know the schedule.</li>
<li><b>Follow the official "Benteng Bigas, Meron Na!" page</b> on Facebook and the DA website. New sites and advisories are posted there.</li>
<li><b>Check whether there is an appointment system.</b> At some sites, such as the KADIWA at the Bureau of Animal Industry in Quezon City, you book online first.</li>
</ol>

<h2>In Parañaque</h2>
<p>In May 2025, the Presidential Communications Office named sites at <b>Levi Town</b> and <b>Barangay San Antonio</b> in Parañaque. Check with the barangay that they are still open, and when, before you go.</p>

<h2>Before you go</h2>
<ul>
<li><b>Bring your valid ID and QR code.</b></li>
<li><b>Bring someone</b> to help carry the rice, especially for 30 kilos. The program itself advises this.</li>
<li><b>Ask first whether there is stock.</b> In April 2026, ₱20 rice briefly ran out at some KADIWA sites because of high demand, though the DA said supply was enough.</li>
</ul>
<p><a href="/bigas/">Check in ₱20 Rice whether you qualify</a>.</p>
<p class="note">Based on DA, PCO and PNA announcements and news reports, as of December 2026. The list of sites changes; the DA and your LGU have the latest information.</p>
''')),

# ================================================================ BIGAS 3
dict(key='bigas-save', topic='bigas', icon='💰', updated='2026-12-17',
 sources=[S_DA_ONL, S_SRP, S_DA_PRICE, S_TRIB_LIM, S_GMA_30],
 tl=dict(slug='tipid-sa-bigas',
  title='Tipid sa bigas: magkano ang matitipid sa ₱20 na bigas, at kung hindi ka qualified',
  desc='Paano kuwentahin ang matitipid sa ₱20 na bigas, ang Rice-for-All para sa lahat, ang ₱53 na SRP ng DA sa local rice, at paano ikumpara ang presyo kada kilo.',
  h1='Tipid sa bigas: ₱20 na bigas, Rice-for-All at SRP',
  lead='Malaking gastos ang bigas sa bawat pamilya. Narito kung magkano ang matitipid sa ₱20 na bigas, at ano ang puwede kung hindi ka pa qualified.',
  body='''
<h2>Magkano ang matitipid</h2>
<p><b>Matitipid kada buwan = kilo kada buwan × (presyo mo ngayon − ₱20)</b></p>
<p>Halimbawa: kung 30 kilo ang konsumo ninyo at ₱50 kada kilo ang binibili mo ngayon, 30 × ₱30 = <b>₱900 kada buwan</b>, o mga <b>₱10,800 sa isang taon</b>. Kung 10 kilo lang ang puwede sa iyo, ₱300 kada buwan.</p>
<p>Ilagay ang sarili mong numero sa <a href="/bigas/">₱20 na Bigas</a>.</p>

<h2>Kung hindi ka qualified: Rice-for-All</h2>
<p>Ayon sa DA, para sa mga "kaya pang magbayad nang kaunti pa", may <b>Rice-for-All</b> ang Food Terminal Inc. na ibinebenta sa KADIWA. Bukas ito sa lahat, at may iba't ibang klase ayon sa dami ng durog na butil. Nagbabago ang presyo, kaya tingnan ang nakapaskil sa KADIWA.</p>

<h2>Gabay na presyo: ₱53 na SRP sa local rice</h2>
<p>Noong Mayo 2026, sinabi ng DA na magpapatupad sila ng <b>₱53 kada kilo</b> na suggested retail price (SRP) para sa local rice. Ayon sa DA, hindi ito price ceiling kundi gabay sa patas na presyo. Kung mas mahal ang local rice sa tindahan mo, may dahilan para magtanong o maghanap ng iba.</p>

<h2>Paano ikumpara ang presyo</h2>
<ul>
<li><b>Ikumpara kada kilo</b>, hindi kada sako o kada salop.</li>
<li><b>Tingnan ang klase</b>: regular milled, well-milled, premium o special. Magkaiba ang presyo nila.</li>
<li><b>Tingnan ang Daily Price Index ng DA</b>, na naglalathala ng presyo ng bigas at iba pang bilihin sa mga palengke sa Metro Manila.</li>
</ul>

<h2>Kung ₱20 na bigas ang bibilhin</h2>
<ul>
<li>Simula Disyembre 2026, puwede nang bilhin nang minsanan ang buong buwanang allocation, hanggang 30 kilo. Makakatipid ka rin sa pamasahe.</li>
<li>Magdala ng matibay na lalagyan at ng kasama sa pagbuhat.</li>
</ul>
<p class="note">Ang halimbawang ₱50 kada kilo ay para lang sa kuwenta. Batay sa mga anunsiyo ng DA at ulat ng balita, as of Disyembre 2026.</p>
'''),
 en=dict(slug='saving-on-rice',
  title='Saving on rice: how much ₱20 rice saves, and options if you do not qualify',
  desc="How to work out what ₱20 rice saves you, Rice-for-All for everyone, the DA's ₱53 SRP on local rice, and how to compare prices per kilo.",
  h1='Saving on rice: ₱20 rice, Rice-for-All and the SRP',
  lead="Rice is a big expense for every family. Here is how much ₱20 rice saves, and what you can do if you don't qualify yet.",
  body='''
<h2>How much you save</h2>
<p><b>Savings per month = kilos per month × (your price now − ₱20)</b></p>
<p>Example: if your household eats 30 kilos a month and you pay ₱50 a kilo now, 30 × ₱30 = <b>₱900 a month</b>, or about <b>₱10,800 a year</b>. If you can buy only 10 kilos, it is ₱300 a month.</p>
<p>Put in your own numbers in <a href="/bigas/">₱20 Rice</a>.</p>

<h2>If you don't qualify: Rice-for-All</h2>
<p>According to the DA, for those "who can pay slightly more", Food Terminal Inc. sells <b>Rice-for-All</b> at KADIWA. It is open to everyone, in different grades by how much of the grain is broken. Prices change, so check what is posted at the KADIWA.</p>

<h2>A price guide: the ₱53 SRP on local rice</h2>
<p>In May 2026, the DA said it would set a <b>₱53 a kilo</b> suggested retail price (SRP) for local rice. The DA said it is not a price ceiling but a guide to a fair price. If local rice at your store costs more, you have reason to ask or shop elsewhere.</p>

<h2>How to compare prices</h2>
<ul>
<li><b>Compare per kilo</b>, not per sack or per salop.</li>
<li><b>Check the grade</b>: regular milled, well-milled, premium or special. They are priced differently.</li>
<li><b>Check the DA's Daily Price Index</b>, which publishes prices of rice and other goods in Metro Manila markets.</li>
</ul>

<h2>If you are buying ₱20 rice</h2>
<ul>
<li>From December 2026 you can buy your whole monthly allocation at once, up to 30 kilos. That saves on fares too.</li>
<li>Bring a sturdy bag or container and someone to help carry it.</li>
</ul>
<p class="note">The ₱50 a kilo example is only for the calculation. Based on DA announcements and news reports, as of December 2026.</p>
''')),

# ================================================================ PADALA 1
dict(key='padala-cheap', topic='padala', icon='🏆', updated='2026-12-17',
 sources=[S_CEB, S_PAL, S_LBC, S_WU, S_GC, S_GC_IP, S_ML],
 tl=dict(slug='pinakamurang-padala',
  title='Pinakamurang padala sa Pilipinas: Cebuana, Palawan, LBC, Western Union at GCash',
  desc='Paghahambing ng bayad sa padala sa ₱1,000, ₱3,000, ₱5,000 at ₱10,000 mula sa opisyal na rate tables ng Cebuana, Palawan Express, LBC, Western Union at GCash (Disyembre 2026).',
  h1='Saan pinakamura magpadala ng pera?',
  lead='Iba-iba ang bayad ng bawat padala center, at iba-iba rin kung sino ang mura depende sa halaga. Narito ang paghahambing mula sa kanilang opisyal na rate tables.',
  body='''
<h2>Paghahambing sa karaniwang halaga</h2>
<p>Bayad sa pagpapadala sa loob ng Pilipinas, ayon sa opisyal na rate table ng bawat kumpanya na tiningnan namin noong Disyembre 17, 2026:</p>
<table>
<tr><th>Halaga</th><th>Cebuana</th><th>Palawan</th><th>LBC</th><th>Western Union (agent)</th></tr>
<tr><td>₱1,000</td><td>₱10</td><td>₱15</td><td>₱30</td><td>₱5</td></tr>
<tr><td>₱3,000</td><td>₱30</td><td>₱50</td><td>₱90</td><td>₱5</td></tr>
<tr><td>₱5,000</td><td>₱50</td><td>₱90</td><td>₱125</td><td>₱5</td></tr>
<tr><td>₱10,000</td><td>₱100</td><td>₱140</td><td>₱125</td><td>₱125</td></tr>
</table>
<ul>
<li><b>GCash papuntang GCash:</b> walang bayad ayon sa GCash, pero kailangang may GCash ang tatanggap.</li>
<li><b>GCash papuntang bangko o ibang e-wallet (InstaPay):</b> ₱10 kada transfer simula Hulyo 4, 2026, hanggang ₱50,000 kada transfer.</li>
</ul>

<h2>Mga dapat tandaan sa bawat isa</h2>
<ul>
<li><b>Cebuana:</b> halos 1% ng halaga ang bayad, hanggang ₱50,000.</li>
<li><b>Palawan Express:</b> ang nasa table ay ang nationwide rate bago ang Suki Card discount. Mas mataas sa ilang isla, at puwedeng may dagdag na hanggang 1% sa ilang malalayong lugar sa Sulu, Tawi-Tawi at Palawan.</li>
<li><b>LBC Instant Peso Padala:</b> hanggang ₱15,000 kada padala. ₱125 lang mula ₱4,001 hanggang ₱15,000, kaya sulit sa mas malaking halaga.</li>
<li><b>Western Union:</b> ₱5 lang hanggang ₱5,000 sa agent locations, pero ₱115 na pagdating ng ₱5,001.</li>
<li><b>M Lhuillier:</b> hindi namin naisama dahil sinasabi ng kumpanya na iba-iba ang rate bawat branch. Itanong sa branch.</li>
</ul>

<h2>Bago magpadala</h2>
<ol>
<li><b>Ilagay ang halaga sa <a href="/padala/">Padala Check</a></b> para makita kung alin ang pinakamura sa eksaktong halaga mo.</li>
<li><b>Isipin ang tatanggap:</b> malapit ba siya sa branch? May GCash ba siya? May bayad ba ang pag-cash out niya?</li>
<li><b>Itanong ang promo.</b> Madalas may promo ang mga padala center, lalo na tuwing Pasko.</li>
<li><b>Ingatan ang control o reference number.</b> Sa tatanggap lang ito ibigay.</li>
</ol>
<p class="note">Mula sa opisyal na website ng bawat kumpanya, tiningnan noong Disyembre 17, 2026. Nagbabago ang rates at may promo, Suki o member discounts; ang nasa counter o app ang huling halaga.</p>
'''),
 en=dict(slug='cheapest-way-to-send-money',
  title='The cheapest padala in the Philippines: Cebuana, Palawan, LBC, Western Union and GCash',
  desc='Padala fees compared at ₱1,000, ₱3,000, ₱5,000 and ₱10,000 from the official rate tables of Cebuana, Palawan Express, LBC, Western Union and GCash (December 2026).',
  h1='Where is it cheapest to send money?',
  lead='Every padala center charges differently, and which one is cheapest depends on the amount. Here is a comparison from their official rate tables.',
  body='''
<h2>Comparison at common amounts</h2>
<p>Fees for sending within the Philippines, from each company's official rate table, checked on December 17, 2026:</p>
<table>
<tr><th>Amount</th><th>Cebuana</th><th>Palawan</th><th>LBC</th><th>Western Union (agent)</th></tr>
<tr><td>₱1,000</td><td>₱10</td><td>₱15</td><td>₱30</td><td>₱5</td></tr>
<tr><td>₱3,000</td><td>₱30</td><td>₱50</td><td>₱90</td><td>₱5</td></tr>
<tr><td>₱5,000</td><td>₱50</td><td>₱90</td><td>₱125</td><td>₱5</td></tr>
<tr><td>₱10,000</td><td>₱100</td><td>₱140</td><td>₱125</td><td>₱125</td></tr>
</table>
<ul>
<li><b>GCash to GCash:</b> free according to GCash, but the receiver needs GCash.</li>
<li><b>GCash to a bank or another e-wallet (InstaPay):</b> ₱10 per transfer since July 4, 2026, up to ₱50,000 per transfer.</li>
</ul>

<h2>What to know about each</h2>
<ul>
<li><b>Cebuana:</b> the fee is about 1% of the amount, up to ₱50,000.</li>
<li><b>Palawan Express:</b> the table shows the nationwide rate before the Suki Card discount. It is higher on some islands, and some far-flung agents in Sulu, Tawi-Tawi and Palawan may add up to 1%.</li>
<li><b>LBC Instant Peso Padala:</b> up to ₱15,000 per send. It is a flat ₱125 from ₱4,001 to ₱15,000, so it pays off for bigger amounts.</li>
<li><b>Western Union:</b> only ₱5 up to ₱5,000 at agent locations, but ₱115 from ₱5,001.</li>
<li><b>M Lhuillier:</b> not included, because the company says its rates vary by branch. Ask at the branch.</li>
</ul>

<h2>Before you send</h2>
<ol>
<li><b>Enter the amount in <a href="/padala/">Padala Check</a></b> to see which is cheapest for your exact amount.</li>
<li><b>Think about the receiver:</b> are they near a branch? Do they have GCash? Will cashing out cost them?</li>
<li><b>Ask about promos.</b> Padala centers often run promos, especially at Christmas.</li>
<li><b>Guard the control or reference number.</b> Give it only to the receiver.</li>
</ol>
<p class="note">From each company's official website, checked December 17, 2026. Rates change, and promos, Suki or member discounts apply; the counter or app has the final amount.</p>
''')),

# ================================================================ PADALA 2
dict(key='padala-split', topic='padala', icon='✂️', updated='2026-12-17',
 sources=[S_WU, S_CEB, S_PAL, S_LBC],
 tl=dict(slug='hatiin-ang-padala',
  title='Hatiin ba ang padala? Paano makatipid sa fee brackets',
  desc='Bakit minsan mas mura ang dalawang padala kaysa isa: ang hangganan ng fee brackets. Mga totoong halimbawa mula sa rate tables ng Western Union, Cebuana, Palawan at LBC.',
  h1='Mas mura bang hatiin ang padala?',
  lead='Hindi tumataas nang pantay ang bayad sa padala. May mga hangganan kung saan biglang tumataas ang singil. Minsan, makakatipid ka kung hahatiin; minsan, mas mahal.',
  body='''
<h2>Ano ang fee bracket</h2>
<p>Hindi porsiyento ang bayad sa karamihan ng padala center. Hinahati nila ang halaga sa mga bracket, at iisa ang bayad sa buong bracket. Kaya kapag lumampas ka nang kahit piso sa dulo ng bracket, puwedeng biglang tumaas ang bayad.</p>

<h2>Halimbawa kung saan sulit maghati: Western Union</h2>
<p>Sa rate table ng Western Union para sa padala sa loob ng bansa sa agent locations:</p>
<table>
<tr><th>Halaga</th><th>Bayad</th></tr>
<tr><td>₱0.01 hanggang ₱5,000</td><td>₱5</td></tr>
<tr><td>₱5,001 hanggang ₱7,000</td><td>₱115</td></tr>
<tr><td>₱7,001 hanggang ₱10,000</td><td>₱125</td></tr>
<tr><td>₱10,001 hanggang ₱15,000</td><td>₱540</td></tr>
<tr><td>₱15,000 hanggang ₱50,000</td><td>₱595</td></tr>
<tr><td>₱50,001 pataas</td><td>2%</td></tr>
</table>
<ul>
<li><b>₱10,000 sa isang padala:</b> ₱125. <b>Dalawang padala na ₱5,000:</b> ₱5 + ₱5 = <b>₱10</b>.</li>
<li><b>₱15,000 sa isang padala:</b> ₱540. <b>Tatlong padala na ₱5,000:</b> <b>₱15</b>.</li>
</ul>

<h2>Halimbawa kung saan hindi sulit</h2>
<ul>
<li><b>LBC:</b> ₱125 ang bayad mula ₱4,001 hanggang ₱15,000. Ang ₱10,000 sa isang padala ay ₱125, pero kung hahatiin sa dalawang ₱5,000, ₱250 na. Mas mura ang isang padala.</li>
<li><b>Cebuana:</b> halos 1% ang bayad sa bawat bracket, kaya halos pareho ang kabuuan kahit hatiin.</li>
<li><b>Palawan Express:</b> sa ₱10,000, ₱140 sa isang padala; kung hahatiin sa dalawang ₱5,000, ₱180. Mas mahal ang paghahati.</li>
</ul>

<h2>Bago maghati</h2>
<ul>
<li>Bawat padala ay may sariling control number at <b>kukunin nang hiwalay</b>. Isipin kung kaya ito ng tatanggap.</li>
<li>Puwedeng may limit ang kumpanya sa dami ng padala kada araw o sa iisang tatanggap. Itanong sa counter.</li>
<li>Gamitin ang <a href="/padala/">Padala Check</a>: kapag may mas murang paraan ng paghahati, ipapakita nito ang tipid.</li>
</ul>
<p class="note">Mula sa opisyal na rate tables, tiningnan noong Disyembre 17, 2026. Nagbabago ang rates; ang nasa counter o app ang huling halaga.</p>
'''),
 en=dict(slug='splitting-a-padala',
  title='Should you split a padala? How to save on fee brackets',
  desc='Why two sends are sometimes cheaper than one: fee bracket edges. Real examples from the Western Union, Cebuana, Palawan and LBC rate tables.',
  h1='Is it cheaper to split a padala?',
  lead='Padala fees do not rise smoothly. There are edges where the fee jumps. Sometimes splitting saves money; sometimes it costs more.',
  body='''
<h2>What a fee bracket is</h2>
<p>Most padala centers do not charge a percentage. They split amounts into brackets, and the whole bracket has one fee. So going even one peso past the end of a bracket can make the fee jump.</p>

<h2>An example where splitting pays: Western Union</h2>
<p>Western Union's rate table for sending within the country at agent locations:</p>
<table>
<tr><th>Amount</th><th>Fee</th></tr>
<tr><td>₱0.01 to ₱5,000</td><td>₱5</td></tr>
<tr><td>₱5,001 to ₱7,000</td><td>₱115</td></tr>
<tr><td>₱7,001 to ₱10,000</td><td>₱125</td></tr>
<tr><td>₱10,001 to ₱15,000</td><td>₱540</td></tr>
<tr><td>₱15,000 to ₱50,000</td><td>₱595</td></tr>
<tr><td>₱50,001 and above</td><td>2%</td></tr>
</table>
<ul>
<li><b>₱10,000 in one send:</b> ₱125. <b>Two sends of ₱5,000:</b> ₱5 + ₱5 = <b>₱10</b>.</li>
<li><b>₱15,000 in one send:</b> ₱540. <b>Three sends of ₱5,000:</b> <b>₱15</b>.</li>
</ul>

<h2>Examples where it doesn't pay</h2>
<ul>
<li><b>LBC:</b> the fee is ₱125 from ₱4,001 to ₱15,000. ₱10,000 in one send costs ₱125, but split into two ₱5,000 sends it costs ₱250. One send is cheaper.</li>
<li><b>Cebuana:</b> each bracket costs about 1%, so the total is about the same even if you split.</li>
<li><b>Palawan Express:</b> ₱10,000 costs ₱140 in one send; split into two ₱5,000 sends, ₱180. Splitting costs more.</li>
</ul>

<h2>Before you split</h2>
<ul>
<li>Each send has its own control number and is <b>claimed separately</b>. Think about whether that works for the receiver.</li>
<li>The company may limit the number of sends per day or to one receiver. Ask at the counter.</li>
<li>Use <a href="/padala/">Padala Check</a>: when there is a cheaper way to split, it shows you the saving.</li>
</ul>
<p class="note">From official rate tables, checked December 17, 2026. Rates change; the counter or app has the final amount.</p>
''')),

# ================================================================ PADALA 3
dict(key='padala-instapay', topic='padala', icon='🏦', updated='2026-12-17',
 sources=[S_BSP1238, S_BSP_FEES, S_GC_IP, S_GMA_MAYA, S_PS_RCBC, S_GMA_LIST],
 tl=dict(slug='instapay-pesonet-fees',
  title='InstaPay at PESONet: ang bagong bayad sa transfer simula Hulyo 2026',
  desc='Ano ang BSP Circular No. 1238, bakit ₱10 na ang InstaPay ng GCash at Maya, at aling mga bangko ang nag-alis ng transfer fee. Paano pumili ng pinakamurang paraan.',
  h1='InstaPay at PESONet: magkano na ang transfer fee?',
  lead='Simula Hulyo 2026, bumaba o naging libre ang transfer fee sa maraming bangko at e-wallet. Narito ang nagbago at paano ito gamitin.',
  body='''
<h2>InstaPay at PESONet</h2>
<ul>
<li><b>InstaPay</b>: halos agad na transfer sa pagitan ng bangko at e-wallet.</li>
<li><b>PESONet</b>: transfer na dumadaan nang batch at hindi agad-agad pumapasok, karaniwang ginagamit sa mas malalaking halaga.</li>
</ul>

<h2>Ano ang nagbago: BSP Circular No. 1238</h2>
<ul>
<li>Noong Hunyo 17, 2026, inalis ng Bangko Sentral ng Pilipinas (BSP) ang limang taong freeze sa pagtaas ng InstaPay at PESONet fees, kasabay ng bagong patakaran sa singil.</li>
<li>Sa ilalim ng <b>Circular No. 1238</b>, na umepekto noong <b>Hulyo 4, 2026</b>, dapat makatwiran, malinaw at naaayon sa aktuwal na gastos ang singil sa electronic payments.</li>
<li>Libre na rin ang pagtanggap ng digital payment para sa maliliit na negosyo.</li>
</ul>

<h2>Magkano na ngayon</h2>
<ul>
<li><b>GCash:</b> ₱10 kada InstaPay transfer simula Hulyo 4, 2026 (dati ₱15), hanggang ₱50,000 kada transfer.</li>
<li><b>Maya:</b> ₱10 kada InstaPay transfer simula Hulyo 6, 2026.</li>
<li><b>BPI:</b> inalis ang InstaPay at PESONet fees simula Hulyo 1, 2026.</li>
<li><b>RCBC Pulz:</b> libre ang InstaPay simula Hulyo 4, 2026, hanggang 30 transfer kada buwan, at hindi bababa sa ₱100 bawat isa.</li>
</ul>
<p>Marami pang bangko ang nagbaba o nag-alis ng fee. Tingnan ang fee page ng sarili mong bangko, dahil madalas magbago ang listahan.</p>

<h2>Paano pumili</h2>
<ol>
<li><b>Kung pareho kayo ng e-wallet o bangko</b>, kadalasan libre ang transfer sa loob nito, gaya ng GCash papuntang GCash.</li>
<li><b>Kung magkaiba</b>, tingnan kung libre ang InstaPay sa app mo. Kung hindi, ₱10 sa GCash at Maya.</li>
<li><b>Kung cash ang kailangan ng tatanggap</b>, ikumpara sa padala center gamit ang <a href="/padala/">Padala Check</a>. Isama ang bayad sa cash out.</li>
</ol>
<p class="note">Batay sa mga ulat tungkol sa BSP Circular No. 1238 at sa opisyal na help page ng GCash, as of Disyembre 2026. Nagbabago ang fees; ang nasa app ng bangko o e-wallet ang huling halaga.</p>
'''),
 en=dict(slug='instapay-pesonet-fees',
  title='InstaPay and PESONet: the new transfer fees since July 2026',
  desc='What BSP Circular No. 1238 is, why GCash and Maya InstaPay now costs ₱10, and which banks removed transfer fees. How to pick the cheapest way.',
  h1='InstaPay and PESONet: how much are transfer fees now?',
  lead='Since July 2026, transfer fees have dropped or become free at many banks and e-wallets. Here is what changed and how to use it.',
  body='''
<h2>InstaPay and PESONet</h2>
<ul>
<li><b>InstaPay</b>: near-instant transfers between banks and e-wallets.</li>
<li><b>PESONet</b>: transfers sent in batches that don't arrive instantly, often used for bigger amounts.</li>
</ul>

<h2>What changed: BSP Circular No. 1238</h2>
<ul>
<li>On June 17, 2026, the Bangko Sentral ng Pilipinas (BSP) lifted its five-year freeze on raising InstaPay and PESONet fees, together with new rules on charges.</li>
<li>Under <b>Circular No. 1238</b>, which took effect on <b>July 4, 2026</b>, fees for electronic payments must be reasonable, transparent and in line with actual costs.</li>
<li>Small merchants can now also receive digital payments for free.</li>
</ul>

<h2>What it costs now</h2>
<ul>
<li><b>GCash:</b> ₱10 per InstaPay transfer since July 4, 2026 (it was ₱15), up to ₱50,000 per transfer.</li>
<li><b>Maya:</b> ₱10 per InstaPay transfer since July 6, 2026.</li>
<li><b>BPI:</b> removed InstaPay and PESONet fees from July 1, 2026.</li>
<li><b>RCBC Pulz:</b> free InstaPay since July 4, 2026, for up to 30 transfers a month of at least ₱100 each.</li>
</ul>
<p>Many more banks have lowered or removed fees. Check your own bank's fee page, because the list changes often.</p>

<h2>How to choose</h2>
<ol>
<li><b>If you use the same e-wallet or bank</b>, transfers inside it are usually free, like GCash to GCash.</li>
<li><b>If you use different ones</b>, check whether InstaPay is free in your app. If not, it is ₱10 on GCash and Maya.</li>
<li><b>If the receiver needs cash</b>, compare with padala centers in <a href="/padala/">Padala Check</a>. Count the cash-out fee too.</li>
</ol>
<p class="note">Based on reports on BSP Circular No. 1238 and the official GCash help page, as of December 2026. Fees change; your bank's or e-wallet's app has the final amount.</p>
''')),

# ================================================================ PAPELES 1
dict(key='papeles-fees', topic='papeles', icon='💵', updated='2026-12-17',
 sources=[S_PSA, S_PNA_NBI, S_PNP, S_DFA, S_DFA_EXP, S_POST, S_PHILSYS, S_PHILSYS_LAW, S_TIN, S_COMELEC, S_RA11032],
 tl=dict(slug='magkano-ang-papeles-sa-gobyerno',
  title='Magkano ang papeles sa gobyerno (2026): PSA, NBI, police clearance, passport at iba pa',
  desc='Opisyal na bayad sa PSA birth certificate, CENOMAR, NBI at police clearance, passport, postal ID, at mga libreng papeles gaya ng national ID, TIN at voter certification.',
  h1='Magkano dapat ang bayad sa mga papeles sa gobyerno?',
  lead='Alamin ang opisyal na bayad bago pumila, para hindi ka mapagbayad nang sobra at hindi ka maloko ng fixer.',
  body='''
<h2>Opisyal na bayad (Disyembre 2026)</h2>
<table>
<tr><th>Papeles</th><th>Opisyal na bayad</th><th>Paalala</th></tr>
<tr><td>PSA birth, marriage o death certificate (walk-in)</td><td>₱155 kada kopya</td><td>Mas mahal kapag online at may delivery</td></tr>
<tr><td>CENOMAR (walk-in)</td><td>₱210 kada kopya</td><td></td></tr>
<tr><td>NBI clearance</td><td>₱130</td><td>May dagdag na e-payment fee</td></tr>
<tr><td>National police clearance</td><td>₱150</td><td>May transaction fee. Nagpanukala ang PNP noong Hunyo 2026 na itaas ito</td></tr>
<tr><td>Passport</td><td>₱950 regular, ₱1,200 expedited</td><td>₱350 na multa kung nawala o nasira ang luma</td></tr>
<tr><td>Postal ID</td><td>₱550 regular, ₱650 rush</td><td>Kasama na ang buwis at delivery</td></tr>
<tr><td>National ID (PhilID)</td><td>Libre</td><td>May bayad lang ang kapalit kung nawala o nasira</td></tr>
<tr><td>TIN at Digital TIN ID</td><td>Libre</td><td>Hindi ito ibinebenta</td></tr>
<tr><td>Voter's certification</td><td>Libre</td><td>Ayon sa COMELEC, Nobyembre 2026</td></tr>
<tr><td>Barangay clearance</td><td>Iba-iba bawat barangay</td><td>Humingi ng opisyal na resibo</td></tr>
</table>
<p>Kung first-time jobseeker ka, libre ang marami rito. Basahin ang <a href="/guides/libreng-papeles-first-time-jobseeker/">gabay sa RA 11261</a>.</p>

<h2>Paano hindi mapagbayad nang sobra</h2>
<ol>
<li><b>Gamitin ang opisyal na website</b>: clearance.nbi.gov.ph para sa NBI, pnpclearance.ph para sa police clearance, at passport.gov.ph para sa passport appointment.</li>
<li><b>Tingnan ang Citizen's Charter</b> ng ahensya. Sa ilalim ng RA 11032, dapat nakapaskil ang requirements, proseso, bayad at tagal ng bawat serbisyo.</li>
<li><b>Humingi ng official receipt</b> sa bawat bayad.</li>
<li><b>Huwag bumili ng "ID" sa online seller.</b> Libre ang national ID at TIN, at ang sinumang naniningil para rito ay lumalabag sa batas.</li>
</ol>
<p><a href="/papeles/">Kuwentahin sa Presyo ng Papeles ang kabuuan ng kailangan mo</a>.</p>
<p class="note">Batay sa opisyal na impormasyon ng PSA, DFA, PHLPost at iba pang ahensya, at sa mga ulat ng balita kung saan nakasaad, as of Disyembre 17, 2026. Puwedeng magbago ang bayad; ang nasa opisyal na website o resibo ang masusunod.</p>
'''),
 en=dict(slug='government-document-fees',
  title='Government document fees in 2026: PSA, NBI, police clearance, passport and more',
  desc='Official fees for a PSA birth certificate, CENOMAR, NBI and police clearance, passport and postal ID, and free documents like the national ID, TIN and voter certification.',
  h1='What should government documents cost?',
  lead="Know the official fee before you line up, so you don't overpay and a fixer can't fool you.",
  body='''
<h2>Official fees (December 2026)</h2>
<table>
<tr><th>Document</th><th>Official fee</th><th>Note</th></tr>
<tr><td>PSA birth, marriage or death certificate (walk-in)</td><td>₱155 per copy</td><td>Costs more online with delivery</td></tr>
<tr><td>CENOMAR (walk-in)</td><td>₱210 per copy</td><td></td></tr>
<tr><td>NBI clearance</td><td>₱130</td><td>Plus an e-payment fee</td></tr>
<tr><td>National police clearance</td><td>₱150</td><td>Plus a transaction fee. The PNP proposed raising it in June 2026</td></tr>
<tr><td>Passport</td><td>₱950 regular, ₱1,200 expedited</td><td>₱350 penalty if the old one was lost or damaged</td></tr>
<tr><td>Postal ID</td><td>₱550 regular, ₱650 rush</td><td>Tax and delivery included</td></tr>
<tr><td>National ID (PhilID)</td><td>Free</td><td>Only a replacement for a lost or damaged card is paid</td></tr>
<tr><td>TIN and Digital TIN ID</td><td>Free</td><td>Never for sale</td></tr>
<tr><td>Voter's certification</td><td>Free</td><td>According to COMELEC, November 2026</td></tr>
<tr><td>Barangay clearance</td><td>Varies by barangay</td><td>Ask for an official receipt</td></tr>
</table>
<p>If you are a first-time jobseeker, many of these are free. Read the <a href="/en/guides/free-documents-first-time-jobseekers/">guide to RA 11261</a>.</p>

<h2>How not to overpay</h2>
<ol>
<li><b>Use the official websites</b>: clearance.nbi.gov.ph for the NBI, pnpclearance.ph for police clearance, and passport.gov.ph for passport appointments.</li>
<li><b>Check the agency's Citizen's Charter.</b> Under RA 11032, the requirements, steps, fees and processing time of every service must be posted.</li>
<li><b>Ask for an official receipt</b> for every payment.</li>
<li><b>Don't buy an "ID" from an online seller.</b> The national ID and TIN are free, and anyone charging for them is breaking the law.</li>
</ol>
<p><a href="/papeles/">Add up what you need in Document Fees</a>.</p>
<p class="note">Based on official information from the PSA, DFA, PHLPost and other agencies, and news reports where noted, as of December 17, 2026. Fees can change; the official website or receipt prevails.</p>
''')),

# ================================================================ PAPELES 2
dict(key='papeles-ftj', topic='papeles', icon='🎓', updated='2026-12-17',
 sources=[S_RA11261, S_DOLE_FTJ, S_PNA_NBI],
 tl=dict(slug='libreng-papeles-first-time-jobseeker',
  title='Libreng papeles para sa first-time jobseeker (RA 11261): ano ang sakop at paano',
  desc='Sa ilalim ng RA 11261, libre ang NBI at police clearance, barangay clearance, PSA birth at marriage certificate, TIN, UMID at iba pa para sa first-time jobseeker. Paano ito makuha.',
  h1='Libreng papeles para sa first-time jobseeker',
  lead='Unang beses maghahanap ng trabaho? May batas na nagsasabing hindi ka dapat singilin sa mga papeles na kailangan mo. Narito ang sakop at ang mga hakbang.',
  body='''
<h2>Ano ang RA 11261</h2>
<p>Ang <b>Republic Act No. 11261</b>, o First Time Jobseekers Assistance Act, ay nagbabawal sa ahensya ng gobyerno, GOCC, LGU at government hospital na maningil sa first-time jobseeker para sa mga papeles na kailangan sa pag-aaplay ng trabaho, dito man o sa abroad. <b>Isang beses lang</b> ito magagamit.</p>

<h2>Mga papeles na libre</h2>
<ol>
<li>Police clearance</li>
<li>NBI clearance</li>
<li>Barangay clearance</li>
<li>Medical certificate mula sa pampublikong ospital (pero hindi libre ang laboratory tests at ibang procedure para rito)</li>
<li>Birth certificate</li>
<li>Marriage certificate</li>
<li>Transcript of records mula sa state college o university</li>
<li>Tax Identification Number (TIN)</li>
<li>UMID card</li>
<li>Iba pang papeles mula sa gobyerno na hinihingi ng employer</li>
</ol>

<h2>Hindi sakop</h2>
<ul>
<li>Application sa PRC licensure exam</li>
<li>Authentication ng passport at red ribbon sa DFA</li>
<li>Application sa Civil Service exam</li>
<li>Driver's license sa LTO</li>
</ul>
<p>Hindi rin puwede ang mga naging beneficiary na ng JobStart program (RA 10869) o ng ibang batas na may ganitong exemption.</p>

<h2>Paano ito makuha</h2>
<ol>
<li><b>Kumuha ng barangay certification</b> na nagsasabing first-time jobseeker ka. Ayon sa DOLE, nakasaad din dito na nakatira ka sa barangay nang hindi bababa sa anim na buwan.</li>
<li><b>Dalhin ang certification</b> sa bawat ahensya kapag kukuha ng papeles. Sa online application gaya ng NBI, hanapin ang opsyon para sa first-time jobseeker.</li>
<li><b>Lumapit sa PESO</b> (Public Employment Service Office) ng lungsod o munisipyo ninyo. Ayon sa batas, tutulungan ka nila sa pagkuha ng mga papeles.</li>
</ol>

<h2>Magkano ang matitipid</h2>
<p>Kung personal na kukunin, ₱130 ang NBI clearance at ₱155 ang PSA birth certificate. Kasama ang police clearance (₱150) at iba pa, ilang daang piso ang matitipid mo, bukod pa sa e-payment fees.</p>

<h2>Paalala</h2>
<p>Ayon sa batas, may pananagutan sa ilalim ng Revised Penal Code ang sinumang mameke o magsinungaling sa barangay certification.</p>
<p><a href="/papeles/">Tingnan sa Presyo ng Papeles kung alin ang libre para sa iyo</a>.</p>
<p class="note">Batay sa RA 11261 at sa paalala ng DOLE, as of Disyembre 2026. Hindi ito legal advice.</p>
'''),
 en=dict(slug='free-documents-first-time-jobseekers',
  title='Free documents for first-time jobseekers (RA 11261): what is covered and how',
  desc="Under RA 11261, NBI and police clearance, barangay clearance, PSA birth and marriage certificates, TIN, UMID and more are free for first-time jobseekers. Here's how to get them.",
  h1='Free documents for first-time jobseekers',
  lead="Looking for work for the first time? A law says you shouldn't be charged for the documents you need. Here is what is covered and the steps to take.",
  body='''
<h2>What RA 11261 is</h2>
<p><b>Republic Act No. 11261</b>, the First Time Jobseekers Assistance Act, bars government agencies, GOCCs, LGUs and government hospitals from charging first-time jobseekers for documents needed to apply for work, here or abroad. It can be used <b>only once</b>.</p>

<h2>Free documents</h2>
<ol>
<li>Police clearance</li>
<li>NBI clearance</li>
<li>Barangay clearance</li>
<li>Medical certificate from a public hospital (but the lab tests and other procedures for it are not free)</li>
<li>Birth certificate</li>
<li>Marriage certificate</li>
<li>Transcript of records from a state college or university</li>
<li>Tax Identification Number (TIN)</li>
<li>UMID card</li>
<li>Other government documents that employers require</li>
</ol>

<h2>Not covered</h2>
<ul>
<li>PRC licensure exam applications</li>
<li>DFA passport authentication and red ribbon</li>
<li>Civil Service exam applications</li>
<li>LTO driver's license</li>
</ul>
<p>People who already benefited from the JobStart program (RA 10869) or another law with a similar exemption cannot use it.</p>

<h2>How to get them</h2>
<ol>
<li><b>Get a barangay certification</b> that you are a first-time jobseeker. According to DOLE, it also states that you have lived in the barangay for at least six months.</li>
<li><b>Bring the certification</b> to each agency when you get a document. For online applications such as the NBI's, look for the first-time jobseeker option.</li>
<li><b>Go to your city or municipal PESO</b> (Public Employment Service Office). Under the law, it helps you get the documents.</li>
</ol>

<h2>How much you save</h2>
<p>Obtained in person, an NBI clearance costs ₱130 and a PSA birth certificate ₱155. With a police clearance (₱150) and the rest, you save a few hundred pesos, plus e-payment fees.</p>

<h2>A reminder</h2>
<p>Under the law, anyone who fakes or lies on the barangay certification is liable under the Revised Penal Code.</p>
<p><a href="/papeles/">See in Document Fees which ones are free for you</a>.</p>
<p class="note">Based on RA 11261 and a DOLE reminder, as of December 2026. This is not legal advice.</p>
''')),

# ================================================================ PAPELES 3
dict(key='papeles-fixer', topic='papeles', icon='🚫', updated='2026-12-17',
 sources=[S_RA11032, S_DILG, S_PHILSYS],
 tl=dict(slug='iwas-fixer',
  title='Iwas fixer: ang batas laban sa fixing (RA 11032) at paano mag-report',
  desc='Sino ang fixer ayon sa RA 11032, ang parusa na 1 hanggang 6 na taong kulong at ₱500,000 hanggang ₱2,000,000 na multa, ang 3-7-20 na patakaran, at paano mag-report sa ARTA at 8888.',
  h1='Iwas fixer: huwag magbayad para "mapabilis"',
  lead='Hindi mo kailangan ng fixer. May batas na nagtatakda kung gaano katagal at magkano ang bawat serbisyo ng gobyerno, at may lugar na pagre-reportan.',
  body='''
<h2>Sino ang fixer</h2>
<p>Ayon sa <b>RA 11032</b>, o Ease of Doing Business and Efficient Government Service Delivery Act of 2018, ang fixer ay sinumang tao, empleyado man ng gobyerno o hindi, na nag-aalok na pabilisin ang transaksyon mo kapalit ng pera o iba pang pakinabang.</p>

<h2>Gaano katagal dapat ang serbisyo: 3-7-20</h2>
<ul>
<li><b>Simpleng transaksyon:</b> hindi lalampas sa 3 working days.</li>
<li><b>Complex na transaksyon:</b> hindi lalampas sa 7 working days.</li>
<li><b>Highly technical na application:</b> hindi lalampas sa 20 working days.</li>
</ul>
<p>Dapat ding nakapaskil sa <b>Citizen's Charter</b> ng bawat ahensya ang listahan ng requirements, ang proseso, ang taong responsable, ang tagal, ang bayad at ang paraan ng pagrereklamo.</p>

<h2>Ang parusa</h2>
<p>Bawal sa ilalim ng batas ang fixing at ang pakikipagsabwatan sa fixer. Ang parusa ay <b>1 hanggang 6 na taong pagkakakulong</b> at multang <b>₱500,000 hanggang ₱2,000,000</b>. Para sa empleyado ng gobyerno, kasama rin ang pagkatanggal sa trabaho at habambuhay na diskuwalipikasyon sa serbisyo publiko.</p>

<h2>Mga senyales ng fixer</h2>
<ul>
<li>Nag-aalok sa labas ng opisina na "ako na ang bahala" o "may kakilala ako sa loob".</li>
<li>Humihingi ng bayad na mas mataas sa nakapaskil, o walang resibo.</li>
<li>Nag-aalok ng "ID" o papeles na libre naman, gaya ng national ID. Ayon sa PSA, libre ang PhilSys registration at bawal maningil para rito.</li>
</ul>

<h2>Saan magre-report</h2>
<ul>
<li><b>Anti-Red Tape Authority (ARTA):</b> 1-ARTA (12782) o (02) 8246-7940, complaints@arta.gov.ph, arta.gov.ph</li>
<li><b>8888 Citizens' Complaint Center</b></li>
<li><b>Contact Center ng Bayan:</b> 0908-881-6565, email@contactcenterngbayan.gov.ph</li>
</ul>
<p>Isulat ang petsa, oras, lugar, ang hiningi sa iyo, at kung kaya, ang pangalan o itsura ng tao.</p>
<p><a href="/papeles/">Alamin sa Presyo ng Papeles ang opisyal na bayad</a>.</p>
<p class="note">Batay sa RA 11032 at sa contact list sa Citizen's Charter ng DILG, as of Disyembre 2026. Hindi ito legal advice.</p>
'''),
 en=dict(slug='avoid-fixers',
  title='Avoid fixers: the law against fixing (RA 11032) and how to report',
  desc='Who counts as a fixer under RA 11032, the penalty of 1 to 6 years in prison and a ₱500,000 to ₱2,000,000 fine, the 3-7-20 rule, and how to report to ARTA and 8888.',
  h1='Avoid fixers: don\'t pay to "speed it up"',
  lead='You do not need a fixer. The law sets how long and how much each government service takes, and there is a place to report.',
  body='''
<h2>Who a fixer is</h2>
<p>Under <b>RA 11032</b>, the Ease of Doing Business and Efficient Government Service Delivery Act of 2018, a fixer is anyone, government employee or not, who offers to speed up your transaction in exchange for money or another advantage.</p>

<h2>How long a service should take: 3-7-20</h2>
<ul>
<li><b>Simple transactions:</b> no longer than 3 working days.</li>
<li><b>Complex transactions:</b> no longer than 7 working days.</li>
<li><b>Highly technical applications:</b> no longer than 20 working days.</li>
</ul>
<p>Every agency's <b>Citizen's Charter</b> must also post the list of requirements, the steps, the person responsible, the time it takes, the fees and how to complain.</p>

<h2>The penalty</h2>
<p>The law prohibits fixing and colluding with fixers. The penalty is <b>1 to 6 years in prison</b> and a fine of <b>₱500,000 to ₱2,000,000</b>. For government employees, it also means dismissal and perpetual disqualification from public service.</p>

<h2>Signs of a fixer</h2>
<ul>
<li>Someone outside the office offers "I'll take care of it" or "I know someone inside".</li>
<li>They ask for more than the posted fee, or give no receipt.</li>
<li>They offer an "ID" or document that is free, like the national ID. According to the PSA, PhilSys registration is free and charging for it is not allowed.</li>
</ul>

<h2>Where to report</h2>
<ul>
<li><b>Anti-Red Tape Authority (ARTA):</b> 1-ARTA (12782) or (02) 8246-7940, complaints@arta.gov.ph, arta.gov.ph</li>
<li><b>8888 Citizens' Complaint Center</b></li>
<li><b>Contact Center ng Bayan:</b> 0908-881-6565, email@contactcenterngbayan.gov.ph</li>
</ul>
<p>Write down the date, time, place, what you were asked for and, if you can, the person's name or appearance.</p>
<p><a href="/papeles/">See the official fees in Document Fees</a>.</p>
<p class="note">Based on RA 11032 and the contact list in the DILG's Citizen's Charter, as of December 2026. This is not legal advice.</p>
''')),
]
