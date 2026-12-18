# Dunong Presyo guides. Taglish. Built by tools/build.py. Facts as of December 2026; laws, prices and programs change.
GUIDES = [
# ---------------------------------------------------------------- 1. DOE price monitoring
dict(slug='paano-basahin-doe-price-monitoring', updated='2026-12-16', icon='📋',
 title="Paano basahin ang DOE price monitoring: common price at overall range",
 desc="Ano ang common price, overall range, #N/A at \"-\" sa lingguhang NCR price monitoring ng DOE, may totoong halimbawa mula sa Parañaque, Disyembre 2026.",
 h1="Paano basahin ang DOE price monitoring ng gas sa Metro Manila",
 lead="Bawat linggo, naglalabas ang DOE ng listahan ng presyo ng gasolina at diesel sa Metro Manila. Narito kung paano ito basahin, gamit ang totoong numero mula sa Parañaque.",
 body='''
<h2>Ano ang DOE price monitoring</h2>
<p>Bawat linggo, ang <b>Oil Industry Management Bureau (OIMB)</b> ng Department of Energy ay naglalabas ng PDF na may pamagat na <b>"Prevailing Retail Prices of Petroleum Products NCR"</b>. Nakalista rito ang presyo ng <b>RON 100, RON 97, RON 95, RON 91, Diesel, Diesel Plus at Kerosene</b> sa 12 lungsod ng Metro Manila, hati-hati ayon sa brand: Petron, Shell, Caltex, Phoenix, Total, Flying V, Unioil, Seaoil, PTT at "Independent".</p>
<p>Tandaan: <b>hindi DOE ang nagtatakda ng presyo.</b> Sa ilalim ng <b>RA 8479</b> (Downstream Oil Industry Deregulation Act of 1998), deregulated ang industriya ng langis, at ang trabaho ng DOE ay mag-monitor at maglathala. Ulat ito ng nakita nila sa stations, hindi utos kung magkano dapat.</p>

<h2>Paano kinukuha ang datos</h2>
<p>Ayon sa isang discussion paper ng <b>Philippine Competition Commission (PCC)</b> na nagsuri sa datos ng DOE, tinatawagan ng DOE ang isang <b>fixed na sample ng gas stations</b>, pinili ayon sa kumpanya at lungsod. Hindi inilalathala ang presyo ng bawat isang station. Sa halip, pinagsasama ito bilang <b>range</b> (pinakamababa hanggang pinakamataas) bawat lungsod at bawat brand. Ang brands na kulang sa limang na-monitor na station ay pinagsasama sa column na <b>"Independent"</b>.</p>
<p>Para sa linggo ng <b>Disyembre 8 hanggang 14, 2026</b>, ang monitoring ay ginawa mula <b>Disyembre 8 hanggang 11</b>.</p>

<h2>Ang tatlong bagay na babasahin</h2>
<ul>
<li><b>Range bawat brand.</b> Ang pinakamababa at pinakamataas na presyong nakita sa stations ng brand na iyon sa lungsod na iyon.</li>
<li><b>Common price.</b> Ayon sa paliwanag ng PCC, ito ang presyong <b>pinakamadalas lumabas, at lumabas nang higit sa isang beses, sa magkakaibang brand</b>. Ito ang pinakamalapit sa "karaniwang presyo" sa lungsod.</li>
<li><b>Overall range.</b> Ang pinakamababa at pinakamataas sa lahat ng brand para sa produktong iyon. Pagbasa namin ito sa ayos ng PDF, dahil walang hiwalay na depinisyon sa file mismo.</li>
</ul>

<h2>Halimbawa: Parañaque, linggo ng Disyembre 8 hanggang 14, 2026</h2>
<p>Ito ang totoong numero mula sa NCR file ng DOE para sa Parañaque (piso kada litro):</p>
<table>
<tr><th>Brand</th><th>RON 95 (mababa)</th><th>RON 95 (mataas)</th><th>Diesel (mababa)</th><th>Diesel (mataas)</th></tr>
<tr><td>Petron</td><td>69.00</td><td>69.60</td><td>83.00</td><td>83.70</td></tr>
<tr><td>Shell</td><td>75.80</td><td>78.30</td><td>84.20</td><td>85.60</td></tr>
<tr><td>Caltex</td><td>74.10</td><td>75.60</td><td>84.80</td><td>86.80</td></tr>
<tr><td>Unioil</td><td>72.20</td><td>72.70</td><td>83.50</td><td>85.00</td></tr>
<tr><td>Seaoil</td><td>wala sa datos</td><td>wala sa datos</td><td>81.30</td><td>83.10</td></tr>
<tr><td>Independent</td><td>69.39</td><td>71.70</td><td>83.29</td><td>84.10</td></tr>
<tr><th>Common price</th><td colspan="2">69.60</td><td colspan="2">83.00</td></tr>
<tr><th>Overall range</th><td>69.00</td><td>78.30</td><td>81.30</td><td>86.80</td></tr>
</table>
<p>Paano ito basahin:</p>
<ul>
<li>Sa <b>RON 95</b>, ₱69.60 ang common price, pero umabot ang overall range mula ₱69.00 hanggang ₱78.30. Agwat iyan na <b>₱9.30 kada litro</b>. Sa 40 litrong refill, mga ₱372 ang pagkakaiba.</li>
<li>Sa <b>Diesel</b>, ₱83.00 ang common price at ₱81.30 hanggang ₱86.80 ang overall range. Agwat na ₱5.50 kada litro, o mga ₱220 sa 40 litro.</li>
<li>Ang range ng isang brand ay hindi presyo ng lahat ng station nila. Sample lang ang tinawagan, kaya puwedeng may station na mas mura o mas mahal pa.</li>
</ul>
<p>Para may maikumpara, ito ang buod ng buong NCR sa parehong linggo: <b>RON 95</b> ₱60.60 hanggang ₱81.10, common ₱76.30. <b>Diesel</b> ₱77.00 hanggang ₱87.20, common ₱83.70. <b>Gasoline RON 97/100</b> ₱64.25 hanggang ₱87.50, common ₱78.50. Kaya noong linggong iyon, mas mababa ang common price ng RON 95 sa Parañaque kaysa sa common price ng buong NCR.</p>

<h2>Ano ang ibig sabihin ng #N/A at "-"</h2>
<ul>
<li><b>#N/A sa common price.</b> Ayon sa PCC, lumalabas ito kapag walang dalawang station ng magkaibang brand na pareho ang presyo. Ibig sabihin, walang "karaniwang presyo" sa lungsod na iyon para sa produktong iyon.</li>
<li><b>#N/A sa ibang column.</b> Sa file, ginagamit din ito kapag walang datos.</li>
<li><b>"-" sa isang brand.</b> Walang paliwanag ang PDF para dito. Sa pagbasa namin, walang naitalang presyo para sa brand o produktong iyon sa lungsod na iyon, halimbawa walang station ng brand na na-monitor doon. Huwag itong basahing zero o libre.</li>
</ul>

<h2>Bakit "last week" ang datos, at paano ito pinupunan ng Krudo</h2>
<p>Karaniwang nagbabago ang presyo tuwing <b>Martes</b>. Kinukuha ng DOE ang datos sa unang mga araw ng linggo, at saka inilalathala ang PDF. Kaya pagdating ng susunod na Martes, puwedeng may bagong adjustment na. Halimbawa, ayon sa ulat ng GMA News, may rollback noong <b>Martes, Disyembre 15, 2026</b>, kaya ang numero sa file ng Disyembre 8 hanggang 14 ay bago pa ang rollback na iyon.</p>
<p>Dahil dito, sa Krudo ng Dunong Presyo, <b>may label na linggo</b> ang bawat numerong galing sa DOE, para alam mo kung gaano na ito katagal. Pinupunan ito ng <b>ulat ng kapwa drivers at riders</b>: presyong nakita nila mismo sa pump, may oras kung kailan ini-report. Kapag mas bago ang driver report kaysa sa DOE file, mas malapit iyon sa presyo ngayon. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>, o basahin kung <a href="/guides/kailan-nagbabago-ang-presyo-ng-gas/">kailan nagbabago ang presyo</a> at ang <a href="/guides/lingguhang-presyo-ng-gas-sa-metro-manila/">lingguhang trend sa Metro Manila</a>.</p>
<p class="note">Batay sa NCR price monitoring file ng DOE para sa linggo ng Disyembre 8 hanggang 14, 2026, sa PCC Discussion Paper No. 01 (2021) at sa RA 8479, as of December 2026. Para sa pinakabagong numero, tingnan ang opisyal na NCR pump prices page ng DOE.</p>
''',
 sources=[
  ('DOE, NCR retail pump prices page (weekly PDFs), checked December 16, 2026', 'https://doe.gov.ph/data-and-prices/liquid-fuels/retail-pump-prices/ncr-pump-prices'),
  ('DOE OIMB, Prevailing Retail Prices of Petroleum Products NCR, week of December 8 to 14, 2026', 'https://d24qbtp4vooyzi.cloudfront.net/api/media/file/NCR%20LF%20Price%20Monitoring%208-14%20December%202026.pdf?prefix=dev%2Fmedia'),
  ('Philippine Competition Commission, Discussion Paper No. 01 s. 2021, What fuel prices can tell us', 'https://phcc.gov.ph/storage/pdf-resources/1678083901_PCC-Discussion-Paper-2021-01-What-fuel-prices-can-tell-us-DOE-Price-Monitoring-Data-in-Competition-Enforcement-and-Consumer-Welfare.pdf'),
  ('Republic Act No. 8479, Downstream Oil Industry Deregulation Act of 1998 (DOE copy)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/downloads/republic_act_8479.pdf'),
  ('GMA News, pump price rollback set Tuesday, December 15, 2026 (news report, December 14, 2026)', 'https://www.gmanetwork.com/news/money/companies/1012554/pump-price-rollback-set-tuesday-dec-15-2026-diesel-kerosene-down-by-p4-liter/story/'),
 ]),

# ---------------------------------------------------------------- 2. Bakit magkakaiba
dict(slug='bakit-magkakaiba-ang-presyo-ng-gas', updated='2026-12-16', icon='🏷️',
 title="Bakit magkakaiba ang presyo ng gas sa bawat station",
 desc="Bakit mas mura sa isang gas station at mas mahal sa katabi? Deregulation sa RA 8479, buwis, brand, kompetisyon at independents, ipinaliwanag nang simple.",
 h1="Bakit magkakaiba ang presyo ng gas sa bawat station",
 lead="Puwedeng umabot ng ₱9 kada litro ang agwat ng presyo sa iisang lungsod. Hindi ito laging daya. Narito ang mga dahilan, batay sa batas at sa pag-aaral ng gobyerno.",
 body='''
<h2>Deregulated ang presyo ng langis</h2>
<p>Mula nang maging batas ang <b>RA 8479</b> noong 1998, ang patakaran ng gobyerno ay i-deregulate ang downstream oil industry "in order to ensure a truly competitive market". Ibig sabihin, <b>bawat kumpanya at bawat station ang nagtatakda ng sariling presyo.</b> Ang DOE ay nagmo-monitor at naglalathala, pero hindi nagtatakda ng iisang presyo.</p>
<p>May bawal pa rin ang batas. Sa Section 11, ipinagbabawal ang <b>cartelization</b> (kasunduan ng mga kumpanya para ayusin ang presyo) at ang <b>predatory pricing</b> (pagbebenta nang mas mababa sa gastos para patayin ang kakumpitensya).</p>

<h2>Ano ang laman ng presyo kada litro</h2>
<p>Hindi lang presyo ng krudo ang binabayaran mo sa pump. Kasama rito ang:</p>
<ul>
<li><b>Gastos sa pag-angkat at replacement cost</b>, o ang halagang kailangan ng kumpanya para muling mag-stock sa susunod na linggo.</li>
<li><b>Excise tax.</b> Sa ilalim ng TRAIN law (RA 10963), mula Enero 1, 2020: ₱10.00 kada litro sa gasolina at ₱6.00 kada litro sa diesel.</li>
<li><b>VAT</b> na 12%.</li>
<li><b>Biofuel na kasama sa timpla</b>, tulad ng bioethanol sa gasolina at biodiesel sa diesel, na itinakda ng batas.</li>
<li><b>Margin</b> ng kumpanya, ng dealer at ng station.</li>
</ul>
<p>Noong Abril 2026, ayon sa ulat ng Philstar, inutusan ng DOE ang oil companies na magsumite ng detalyadong breakdown ng gastos (unbundling), matapos itong payagan ng Korte Suprema. Wala pa kaming nakitang opisyal na pahina ng DOE na naglalathala ng breakdown na iyon, kaya hindi kami naglalagay ng porsiyento rito.</p>

<h2>Kompetisyon sa paligid ang pinakamalaking dahilan</h2>
<p>Ayon sa pag-aaral ng <b>Philippine Competition Commission (PCC)</b> sa datos ng DOE, malaking bahagi ng agwat ay galing sa <b>lokal na kompetisyon</b>: kung ano ang presyo ng mga kalapit na station. Isang halimbawa sa pag-aaral: may station na nagbaba ng RON 91 nang ₱6.34, habang ang mga katabi ay nagbaba lang ng ₱0.10 hanggang ₱1.25.</p>
<p>Kaya ang lokasyon ay mahalaga. Ang station na maraming katabing kakumpitensya ay mas napipilitang magbaba. Ang station na nag-iisa sa isang lugar ay mas malaya sa presyo.</p>

<h2>Brand, may-ari at supplier</h2>
<p>Sinabi rin ng PCC na nakakaapekto ang <b>uri ng pagmamay-ari</b> ng station (company-owned, dealer-owned o independent) at ang <b>relasyon nito sa supplier</b>. Dalawang station ng iisang brand ay puwedeng magkaiba ang presyo dahil magkaiba ang may-ari at kontrata.</p>
<p>Ang mga <b>independent</b> na station, o brands na maliit ang bilang sa sample ng DOE, ay pinagsasama sa column na "Independent". Sa halimbawa ng Parañaque noong linggo ng Disyembre 8 hanggang 14, 2026, ang RON 95 ng Independent ay ₱69.39 hanggang ₱71.70, malapit sa pinakamurang brand noong linggong iyon. Hindi ito laging ganito bawat linggo, kaya ikumpara pa rin.</p>

<h2>Ang nangyari noong 2026</h2>
<ul>
<li><b>Malalaking taas-presyo.</b> Ayon sa ulat ng ABS-CBN News, umabot sa mahigit ₱20 kada litro ang taas sa diesel sa linggo ng Marso 17, 2026, kaya hinati pa ito ng ilang kumpanya sa ilang araw.</li>
<li><b>RA 12316</b> (inaprubahan Marso 25, 2026). Pinapayagan nito ang Pangulo na suspindihin o bawasan ang excise tax sa langis kapag ang average ng Dubai crude ay US$80 o higit pa sa loob ng isang buwan. Hanggang tatlong buwan bawat utos, at hanggang Disyembre 31, 2028 ang kapangyarihang ito.</li>
<li><b>LPG at kerosene lang ang na-suspend ang excise</b> noong 2026, noong Abril hanggang Hulyo 2026, at muli sa ilalim ng EO 125 na inilabas noong Setyembre 25, 2026, ayon sa ulat ng GMA News. Sa ilalim ng RA 12316, hanggang tatlong buwan ang bawat suspension at nire-review buwan-buwan. Hindi na-suspend ang excise sa gasolina at diesel. Hindi pa namin makumpirma kung epektibo pa ang EO 125 ngayong Disyembre 2026.</li>
</ul>

<h2>Ano ang puwede mong gawin</h2>
<ol>
<li><b>Ikumpara bago mag-refill.</b> <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a> at ibang lungsod.</li>
<li><b>Huwag agad isiping daya ang mura.</b> Madalas, kompetisyon lang iyon.</li>
<li><b>Bantayan ang pump.</b> Siguraduhing naka-zero bago magsimula at humingi ng resibo.</li>
<li>Basahin ang <a href="/guides/paano-basahin-doe-price-monitoring/">gabay sa DOE price monitoring</a> para maintindihan ang range at common price.</li>
</ol>
<p class="note">Batay sa RA 8479, RA 10963, RA 12316, sa PCC Discussion Paper No. 01 (2021), at sa mga ulat ng GMA News, Inquirer, Philstar at ABS-CBN News na may petsa, as of December 2026. Nagbabago ang buwis at presyo, kaya tingnan ang DOE at BIR para sa pinakabago.</p>
''',
 sources=[
  ('Republic Act No. 8479, Downstream Oil Industry Deregulation Act of 1998 (DOE copy)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/downloads/republic_act_8479.pdf'),
  ('Republic Act No. 10963, TRAIN law, Senate copy (excise rates from 2018 to 2020)', 'https://issuances-library.senate.gov.ph/sites/default/files/2022-03/ra%2010963.pdf'),
  ('Republic Act No. 12316 (2026), fuel excise suspension, Lawphil', 'https://lawphil.net/statutes/repacts/ra2026/ra_12316_2026.html'),
  ('Philippine Competition Commission, Discussion Paper No. 01 s. 2021, What fuel prices can tell us', 'https://phcc.gov.ph/storage/pdf-resources/1678083901_PCC-Discussion-Paper-2021-01-What-fuel-prices-can-tell-us-DOE-Price-Monitoring-Data-in-Competition-Enforcement-and-Consumer-Welfare.pdf'),
  ('GMA News, Marcos suspends excise tax on LPG, kerosene (EO 125), September 25, 2026', 'https://www.gmanetwork.com/news/money/economy/1003710/marcos-suspends-excise-tax-on-lpg-kerosene/story/'),
  ('Inquirer, government suspends excise on LPG and kerosene (news report, September 26, 2026)', 'https://newsinfo.inquirer.net/2311896/govt-officially-suspends-excise-on-lpg-kerosene'),
  ('Philstar, DOE orders oil firms to unbundle pump prices (news report, April 11, 2026)', 'https://www.philstar.com/headlines/2026/04/11/2520178/doe-orders-oil-firms-unbundle-pump-prices/amp/'),
  ('ABS-CBN News, staggered fuel price hikes set (news report, March 16, 2026)', 'https://www.abs-cbn.com/news/business/2026/3/16/-staggered-fuel-price-hikes-set-instead-of-one-time-big-time-hike-doe-1339'),
 ]),

# ---------------------------------------------------------------- 3. Kailan nagbabago
dict(slug='kailan-nagbabago-ang-presyo-ng-gas', updated='2026-12-16', icon='📅',
 title="Kailan nagbabago ang presyo ng gas? Lunes anunsiyo, Martes epekto",
 desc="Bakit tuwing Martes nagbabago ang presyo ng gasolina at diesel, ano ang nagpapagalaw dito, ano ang staggered hike, at kailan sulit mag-full tank.",
 h1="Kailan nagbabago ang presyo ng gas",
 lead="Sa Pilipinas, lingguhan ang galaw ng presyo ng langis. Kapag alam mo ang takbo, puwede mong tiyempuhan ang refill at makatipid kahit kaunti.",
 body='''
<h2>Lingguhan, tuwing Martes</h2>
<p>Dati, kahit anong araw puwedeng magbago ang presyo. Ngayon, ayon sa ulat ng GMA News na sumipi kay DOE Secretary Sharon Garin (Marso 2026), napagkasunduan ng DOE at ng industriya na <b>lingguhan, tuwing Martes</b>, ang adjustment. Nakatali ito sa <b>replacement cost</b>, o ang gastos ng kumpanya para muling mag-stock sa susunod na linggo.</p>

<h2>Paano ito inaanunsiyo</h2>
<ul>
<li><b>Lunes:</b> naglalabas ng advisory ang oil companies, at nagbibigay rin ng datos at briefing ang DOE.</li>
<li><b>Martes, 6 AM:</b> ito ang karaniwang oras ng bagong presyo, ayon sa Philippine News Agency.</li>
</ul>
<p>Halimbawa mula sa PNA noong huling linggo ng Oktubre 2026: halo-halo ang galaw, may bawas na ₱0.30 sa gasolina, dagdag na ₱1.20 sa diesel at dagdag na ₱0.50 sa kerosene para sa Petron at Jetti.</p>
<p>May mga kumpanyang puwedeng iba ang oras ng pagpapatupad. Hindi pa namin makumpirma ang eksaktong oras ng bawat kumpanya para sa 2026, kaya basahin ang advisory ng brand na pinupuntahan mo.</p>

<h2>Ano ang nagpapagalaw sa presyo</h2>
<ul>
<li><b>Presyo ng langis sa mundo.</b> Ang RA 12316 ng 2026 ay gumagamit ng average na presyo ng Dubai crude (MOPS) bilang batayan kung puwedeng suspindihin ang excise tax, kaya ito ang isa sa mga numerong binabantayan.</li>
<li><b>Palitan ng piso at dolyar.</b> Ayon sa pag-aaral ng PCC, iniuulat ng Oil Price Monitor ng DOE ang presyo ng krudo sa mundo at ang foreign exchange bilang mga salik.</li>
<li><b>Supply.</b> Halimbawa, binanggit ng DOE ang "improved global oil supply" bilang dahilan ng rollback noong Disyembre 15, 2026, ayon sa ulat ng GMA News.</li>
</ul>
<p>Wala pa kaming nakitang opisyal na pahina ng DOE na naglalatag ng buong formula (krudo, piso, freight at iba pa), kaya hindi kami nagbibigay ng eksaktong kuwenta.</p>

<h2>Rollback at staggered hike</h2>
<p><b>Rollback</b> ang tawag kapag bumaba ang presyo. Pinakahuling halimbawa: <b>Martes, Disyembre 15, 2026, 6 AM</b>. Ayon sa ulat ng GMA News, ang minimum na rollback na binanggit ng DOE ay ₱0.40 sa gasolina, ₱4.00 sa diesel at ₱4.30 sa kerosene kada litro. Iba-iba ang eksaktong bawas bawat kumpanya.</p>
<p><b>Staggered hike</b> naman kapag hinati sa ilang araw ang malaking taas-presyo. Noong Hunyo 23, 2025, nakipagpulong ang DOE sa industriya at ipinatupad nang paunti-unti ang taas-presyo noong linggong iyon. Noong linggo ng <b>Marso 17, 2026</b>, ayon sa ulat ng ABS-CBN News, hinati ng ilang kumpanya ang taas-presyo sa dalawa o tatlong araw (Marso 17 hanggang 19), dahil umabot ang dagdag sa mahigit ₱20 kada litro sa diesel at mahigit ₱12 sa gasolina.</p>
<p>Sa RA 8479, wala kaming nakitang probisyon na nag-uutos ng tiyak na bilang ng araw ng abiso bago magbago ang retail price. Ang lingguhang Martes ay kasunduan ng DOE at industriya.</p>

<h2>Kailan sulit mag-refill</h2>
<ol>
<li><b>Tingnan ang balita tuwing Lunes.</b> Kung may taas-presyo sa Martes, mag-refill sa Lunes.</li>
<li><b>Kung rollback,</b> kung kaya pa ng tangke, hintayin ang Martes ng umaga.</li>
<li><b>Kung staggered,</b> mas mura ang unang araw kaysa sa huling araw ng hike.</li>
<li><b>Huwag mag-imbak ng gasolina sa galon o bote sa bahay</b> para lang tumiyempo. Delikado ito at maliit lang ang matitipid.</li>
<li><b>Ikumpara pa rin ang stations.</b> Kadalasan, mas malaki ang agwat ng presyo sa pagitan ng stations kaysa sa lingguhang adjustment. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>.</li>
</ol>
<p>Para sa mas mahabang tingin, basahin ang <a href="/guides/lingguhang-presyo-ng-gas-sa-metro-manila/">lingguhang presyo ng gas sa Metro Manila</a>.</p>
<p class="note">Batay sa ulat ng PNA, sa pahina ng DOE (Hunyo 2025), sa RA 8479 at RA 12316, at sa mga ulat ng GMA News at ABS-CBN News na may petsa, as of December 2026. Tingnan ang DOE at ang advisory ng bawat kumpanya para sa pinakabagong adjustment.</p>
''',
 sources=[
  ('Philippine News Agency, mixed oil price adjustments set Tuesday (October 27, 2026)', 'https://www.pna.gov.ph/article/mixed-oil-price-adjustments-set-tuesday'),
  ('DOE, meeting with oil industry on staggered price increases (June 23, 2025)', 'https://legacy.doe.gov.ph/node/28663'),
  ('Republic Act No. 8479, Downstream Oil Industry Deregulation Act of 1998 (DOE copy)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/downloads/republic_act_8479.pdf'),
  ('Republic Act No. 12316 (2026), fuel excise suspension, Lawphil', 'https://lawphil.net/statutes/repacts/ra2026/ra_12316_2026.html'),
  ('Philippine Competition Commission, Discussion Paper No. 01 s. 2021, What fuel prices can tell us', 'https://phcc.gov.ph/storage/pdf-resources/1678083901_PCC-Discussion-Paper-2021-01-What-fuel-prices-can-tell-us-DOE-Price-Monitoring-Data-in-Competition-Enforcement-and-Consumer-Welfare.pdf'),
  ('GMA News, why are fuel prices set every Tuesday (news report, March 10, 2026)', 'https://www.gmanetwork.com/news/topstories/nation/979425/why-are-fuel-prices-set-every-tuesday/story'),
  ('GMA News, pump price rollback set Tuesday, December 15, 2026 (news report, December 14, 2026)', 'https://www.gmanetwork.com/news/money/companies/1012554/pump-price-rollback-set-tuesday-dec-15-2026-diesel-kerosene-down-by-p4-liter/story/'),
  ('ABS-CBN News, staggered fuel price hikes set (news report, March 16, 2026)', 'https://www.abs-cbn.com/news/business/2026/3/16/-staggered-fuel-price-hikes-set-instead-of-one-time-big-time-hike-doe-1339'),
 ]),

# ---------------------------------------------------------------- 4. RON
dict(slug='ron-91-95-97-alin-ang-para-sa-sasakyan-mo', updated='2026-12-18', icon='🚗',
 title="Gasolina 91, 95, 97 o 100: ano ang pagkakaiba at alin ang para sa sasakyan mo?",
 desc="Ano ang RON o octane, ano ang regular, premium at super premium ayon sa DOE, alin ang kailangan ng kotse at motor mo, sulit ba ang mas mahal, puwede bang maghalo, at ang tawag ng bawat brand.",
 h1="Gasolina 91, 95, 97 o 100: ano ang pagkakaiba?",
 lead="Mas mataas na numero, mas mahal kada litro. Pero hindi ibig sabihing mas bagay sa sasakyan mo. Narito ang ibig sabihin ng bawat grade, paano pumili, at kailan sayang lang ang dagdag na bayad.",
 en=dict(slug='ron-91-95-97-which-gasoline-is-right-for-you',
  title="Gasoline 91, 95, 97 or 100: what's the difference and which one does your vehicle need?",
  desc="What RON or octane means, what regular, premium and super premium are under the DOE standard, which grade your car or motorcycle needs, whether paying more helps, mixing grades, and each brand's product names.",
  h1="Gasoline 91, 95, 97 or 100: what's the difference?",
  lead="A higher number costs more per liter, but it isn't automatically better for your vehicle. Here's what each grade means, how to choose, and when the extra money is wasted.",
  body='''
<h2>The short answer</h2>
<p>The number on gasoline (91, 95, 97, 100) is its <b>RON</b>, or octane rating. It doesn't measure how strong or how clean the fuel is. It measures how well the fuel resists <b>igniting too early inside the engine</b>, which causes knocking or pinging. The right number for you is the one in your <b>owner's manual</b>. Going higher than that usually just costs more.</p>
<table>
<tr><th>Grade</th><th>Name in the DOE standard</th><th>Who it's for</th></tr>
<tr><td><b>RON 91</b></td><td>Regular</td><td>Vehicles whose manual says "RON 91 or higher".</td></tr>
<tr><td><b>RON 95</b></td><td>Premium</td><td>Vehicles whose manual sets RON 95, often engines with a high compression ratio.</td></tr>
<tr><td><b>RON 97 and up</b> (97, 98, 100)</td><td>Premium Plus (97 and up)</td><td>Vehicles whose manual asks for 97 or more. For others, little to no benefit in normal driving.</td></tr>
<tr><td><b>Diesel and premium diesel</b></td><td>A different fuel</td><td>Diesel engines only. Never for a gasoline engine.</td></tr>
</table>

<h2>What octane and RON mean</h2>
<p>According to fueleconomy.gov, run by the US Department of Energy and EPA, the octane rating measures a fuel's ability to <b>resist "knocking" or "pinging"</b>. That happens when the air and fuel mixture ignites too early inside the engine.</p>
<p>Why do some vehicles need a higher number? fueleconomy.gov explains that engines with a <b>higher compression ratio</b> have higher pressure in the cylinder, so they need higher-octane fuel to keep the mixture from igniting early.</p>
<p>Philippine pumps show <b>RON (Research Octane Number)</b>. US pumps show a different scale (AKI), which gives a lower number for the same fuel. In the DOE's draft standard, regular RON 91 equals an AKI of 87.5. So "91" at a US pump is a higher grade than our RON 91. If you read advice from abroad, check whether it means RON.</p>

<h2>What the DOE standard says</h2>
<p>The DOE's draft <b>Philippine National Standard for gasoline (DPNS/DOE QS 008:2017)</b>, released for comment, has three grades with these <b>minimum</b> RON values:</p>
<ul>
<li><b>Regular:</b> RON 91 and up</li>
<li><b>Premium:</b> RON 95 and up</li>
<li><b>Premium Plus:</b> RON 97 and up</li>
</ul>
<p><b>DOE Department Circular DC2013-09-0021</b> sets the same three grades. According to a copy of its text, each grade has a color: green for regular, red for premium and blue for premium plus. We couldn't open the circular's PDF on the DOE website, so read the number on the pump rather than relying on the color.</p>
<p>These are minimums, which is why some brands write "91+" or "95 or higher". RON 98 and RON 100 fall under Premium Plus because they are above 97.</p>
<p>All grades share the same base standard. Since <b>January 1, 2016</b>, the gasoline sold is <b>Euro 4-PH</b>, with at most 50 ppm sulfur and <b>10% bioethanol (E10)</b>, according to the DOE. So RON 91 isn't "dirty" fuel. It just has a lower octane. (In 2026 the DOE allowed limited Euro II fuel for some older vehicles. The details are in the <a href="/guides/diesel-vs-diesel-plus/">diesel guide</a>, in Tagalog.)</p>

<h2>Which grade your vehicle needs</h2>
<p>The surest answer is in your <b>owner's manual</b>, or on the label inside the fuel door if there is one. For example, Mazda's online owner's manual for the CX-9 lists premium unleaded of RON 95 or higher, or regular unleaded of RON 90 or 92 or higher depending on the country. It also warns that fuel rated below the requirement can cause knocking and serious damage.</p>
<ul>
<li>If it says <b>"RON 91 or higher"</b>, RON 91 is enough.</li>
<li>If it says <b>RON 95</b> is required, don't go below 95.</li>
<li>If it says <b>"RON 95 recommended"</b> and allows lower, lower will work but performance may drop. Read the exact wording in your manual.</li>
</ul>
<p>fueleconomy.gov says fuel with lower octane than required can <b>make the engine run poorly</b> and, over time, <b>damage the engine and the emissions system</b>. It may also affect your warranty. Many newer vehicles can adjust spark timing to reduce knock, but power and fuel economy still suffer.</p>
<p><b>Motorcycles and scooters:</b> the same applies. Honda says using regular gasoline in a motorcycle designed for high-octane fuel can harm the engine. Your owner's manual gives the minimum RON.</p>
<p><b>No manual?</b> Look up the online owner's manual on the carmaker's official website, or ask the dealer with your vehicle's model and year.</p>

<h2>Is premium or super premium worth it?</h2>
<p>If your manual only asks for RON 91, usually not. fueleconomy.gov says that under normal driving conditions <b>"you may get little to no benefit"</b> from higher octane. It may help under severe duty, but that isn't most people's daily drive.</p>
<p>If your manual <b>requires</b> RON 95 or more, the extra cost is worth it, because that's what the engine needs.</p>
<p>Here's an example of the price gap, from the DOE's NCR price monitoring for the week of <b>December 8 to 14, 2026</b>, in Parañaque:</p>
<table>
<tr><th>Brand</th><th>RON 91</th><th>RON 95</th><th>RON 97 or 100</th></tr>
<tr><td>Petron</td><td>₱68.00 to ₱68.60</td><td>₱69.00 to ₱69.60</td><td>₱79.00 to ₱79.60 (RON 100)</td></tr>
<tr><td>Shell</td><td>₱70.40 to ₱72.90</td><td>₱75.80 to ₱78.30</td><td>₱81.40 to ₱82.50 (RON 97)</td></tr>
</table>
<p>At Shell in this example, the lowest RON 91 and RON 95 prices are about <b>₱5.40 a liter</b> apart. On a 40-liter fill-up, that's about <b>₱216</b> per full tank. Prices change every week, so <a href="/krudo/">check today's prices on Krudo</a>.</p>
<p><b>Octane is not the same as additives.</b> Some brands say their gasoline contains cleaning additives. For example, Caltex says Techron, found in its Silver 91 and Platinum 95, helps keep the engine clean. Shell says its new V-Power cleans deposits from the engine. These are company claims we haven't tested, and they are separate from octane.</p>

<h2>Can you mix 91 and 95?</h2>
<p>We found no official DOE or brand page that answers this directly. This is our explanation, based on the standard above:</p>
<ul>
<li>The grades meet the same standard, so a mix is gasoline with an octane somewhere between the two.</li>
<li>If your manual asks for <b>RON 91</b>, mixing is fine, because both are 91 or higher.</li>
<li>If your manual asks for <b>RON 95</b>, adding 91 brings the tank below 95. Avoid it. If you had to fill up with a lower grade, go back to the right grade on your next fill-up, and have a mechanic check if you hear knocking or pinging.</li>
</ul>

<h2>What each brand calls its fuels</h2>
<p>Every brand names its products differently. This is what we found on each company's <b>official website</b>, checked on December 17 and 18, 2026. Where the brand's site gives no number, we say so.</p>
<table>
<tr><th>Brand</th><th>Regular (91)</th><th>Premium (95)</th><th>Super premium (97 and up)</th></tr>
<tr><td>Petron</td><td>Xtra Advance (91 RON)</td><td>XCS (95 RON)</td><td>Blaze 100 Euro 6 (100 RON)</td></tr>
<tr><td>Shell</td><td>FuelSave Gasoline</td><td>V-Power Gasoline</td><td>V-Power Racing</td></tr>
<tr><td>Caltex</td><td>Silver 91 with Techron</td><td>Platinum 95 with Techron</td><td>Not on the website</td></tr>
<tr><td>Phoenix</td><td>Super Regular 91</td><td>Premium 95</td><td>Premium 98</td></tr>
<tr><td>Seaoil</td><td>Extreme 91 (91+)</td><td>Extreme 95 (95 or higher)</td><td>Extreme 97 (97)</td></tr>
<tr><td>Cleanfuel</td><td>Clean 91</td><td>Premium 95</td><td>Race 97</td></tr>
<tr><td>PTT</td><td>Eco+ (main grade)</td><td>Power+ (premium grade)</td><td>Not on the website</td></tr>
</table>
<ul>
<li><b>Shell:</b> its Philippine product page gives no RON. Shell calls FuelSave Gasoline "regular priced" and says V-Power Racing has "enhanced octane". The DOE's NCR price monitoring lists Shell under RON 91, 95 and 97.</li>
<li><b>Caltex, Phoenix and Cleanfuel:</b> the number is in the product name, but they don't use the word RON.</li>
<li><b>PTT:</b> only "main-grade" and "premium-grade", with no number.</li>
<li><b>We couldn't yet confirm</b> Unioil, TotalEnergies, Flying V and Jetti from their official pages.</li>
</ul>
<p>At the pump, always read the <b>RON on the label</b>, or ask the attendant. Krudo also shows each brand's product name next to the price.</p>

<h2>What about diesel?</h2>
<p>Diesel is a different fuel, only for <b>diesel engines</b>. It is rated by <b>cetane</b>, not octane. The DOE's NCR price monitoring lists <b>Diesel</b> and <b>Diesel Plus</b> (premium diesel) separately. Examples of premium diesel, according to the companies: Petron Turbo Diesel (Petron says its cetane number is 60), Shell V-Power Diesel, Caltex Power Diesel with Techron D and PTT Ultra+ Diesel ("a high cetane level", according to PTT).</p>
<p>Never put gasoline in a diesel engine or diesel in a gasoline engine. If it happens, <b>don't start the engine</b>, and tell the attendant right away or call a mechanic.</p>
<p>For more, read <a href="/guides/diesel-vs-diesel-plus/">Diesel vs Diesel Plus</a> (in Tagalog).</p>

<h2>Quick checklist</h2>
<ol>
<li>Read the manual or the fuel door label. Note whether it says "or higher", "recommended" or "required".</li>
<li>Use the minimum RON it sets. Don't go below it.</li>
<li>Don't pay for a higher grade your vehicle doesn't need.</li>
<li>If you hear knocking or pinging even with the right RON, have a mechanic check it.</li>
<li>Compare the same grade across stations. <a href="/krudo/">See Parañaque prices on Krudo</a>.</li>
</ol>
<p class="note">Based on the DOE's draft Philippine National Standard for gasoline, DOE circulars, fueleconomy.gov (US DOE and EPA), Mazda's online owner's manual, Honda, the DOE's NCR price monitoring and each brand's official product pages, as of December 18, 2026. Always follow your vehicle's manual and check the brand's official page.</p>
'''),
 body='''
<h2>Ang maikling sagot</h2>
<p>Ang numero sa gasolina (91, 95, 97, 100) ay ang <b>RON</b>, o octane rating. Hindi ito sukat ng lakas o linis ng gasolina. Sukat ito kung gaano katibay ang gasolina laban sa <b>maagang pagsabog sa loob ng makina</b>, na tinatawag na knock o ping. Ang tamang numero para sa iyo ay ang nakasulat sa <b>owner's manual</b>. Kapag lumampas ka pa roon, kadalasan dagdag-gastos lang.</p>
<table>
<tr><th>Grade</th><th>Tawag sa pamantayan ng DOE</th><th>Para kanino</th></tr>
<tr><td><b>RON 91</b></td><td>Regular</td><td>Sasakyang "RON 91 or higher" ang nakasulat sa manual.</td></tr>
<tr><td><b>RON 95</b></td><td>Premium</td><td>Sasakyang RON 95 ang itinakda ng manual, kadalasan makinang mataas ang compression.</td></tr>
<tr><td><b>RON 97 pataas</b> (97, 98, 100)</td><td>Premium Plus (97 pataas)</td><td>Sasakyang 97 pataas ang hinihingi ng manual. Sa iba, maliit o walang pakinabang sa karaniwang takbo.</td></tr>
<tr><td><b>Diesel at premium diesel</b></td><td>Hiwalay na fuel</td><td>Diesel engine lang. Hindi ito puwede sa makinang pang-gasolina.</td></tr>
</table>

<h2>Ano ang octane at RON</h2>
<p>Ayon sa fueleconomy.gov ng US Department of Energy at EPA, ang octane rating ay sukat ng kakayahan ng gasolina na <b>labanan ang "knocking" o "pinging"</b>. Nangyayari ito kapag maagang sumabog ang halo ng hangin at gasolina sa loob ng makina.</p>
<p>Bakit may sasakyang nangangailangan ng mas mataas na numero? Ayon din sa fueleconomy.gov, ang makinang may <b>mas mataas na compression ratio</b> ay mas mataas ang pressure sa loob ng cylinder, kaya kailangan nito ng gasolinang mas mataas ang octane para hindi maagang sumabog.</p>
<p><b>RON (Research Octane Number)</b> ang nakasulat sa pump sa Pilipinas. Sa Amerika, ibang sukat ang nasa pump (AKI), at mas mababa ang numero nito para sa parehong gasolina. Sa draft na pamantayan ng DOE, ang regular na RON 91 ay katumbas ng AKI na 87.5. Kaya ang "91" sa pump sa Amerika ay mas mataas na grade kaysa sa RON 91 natin. Kung nagbabasa ka ng payo mula sa ibang bansa, tingnan kung RON ba ang tinutukoy.</p>

<h2>Ano ang sinasabi ng pamantayan ng DOE</h2>
<p>Sa draft na <b>Philippine National Standard para sa gasolina (DPNS/DOE QS 008:2017)</b> na inilabas ng DOE para sa komento, tatlo ang grade at ito ang <b>minimum</b> na RON:</p>
<ul>
<li><b>Regular:</b> RON 91 pataas</li>
<li><b>Premium:</b> RON 95 pataas</li>
<li><b>Premium Plus:</b> RON 97 pataas</li>
</ul>
<p>Ganito rin ang tatlong grade sa <b>DOE Department Circular DC2013-09-0021</b>. Ayon sa kopya ng teksto nito, may kulay ang bawat grade: berde ang regular, pula ang premium at asul ang premium plus. Hindi namin nabuksan ang PDF ng circular sa website ng DOE, kaya basahin pa rin ang nakasulat na numero sa pump at huwag umasa sa kulay lang.</p>
<p>Minimum ang mga numerong ito. Kaya may brand na nagsusulat ng "91+" o "95 or higher". Ang RON 98 at RON 100 ay pasok sa Premium Plus dahil lampas sila sa 97.</p>
<p>Pare-pareho rin ang batayan ng lahat ng grade. Mula <b>Enero 1, 2016</b>, <b>Euro 4-PH</b> na gasolina ang ibinebenta, may sulfur na hanggang 50 ppm lang, at may <b>10% bioethanol (E10)</b>, ayon sa DOE. Kaya hindi "maduming" gasolina ang RON 91. Mas mababa lang ang octane nito. (Noong 2026, pinayagan ng DOE ang limitadong Euro II fuel para sa ilang lumang sasakyan. Nasa <a href="/guides/diesel-vs-diesel-plus/">gabay sa diesel</a> ang detalye.)</p>

<h2>Alin ang para sa sasakyan mo</h2>
<p>Ang pinakatamang sagot ay nasa <b>owner's manual</b>, o sa label sa loob ng takip ng tangke kung mayroon. Halimbawa, sa online owner's manual ng Mazda CX-9, nakasaad ang premium unleaded na RON 95 pataas, o regular unleaded na RON 90 o 92 pataas depende sa bansa. Sinasabi rin doon na ang gasolinang mas mababa ang rating sa itinakda ay puwedeng magdulot ng knocking at malubhang sira.</p>
<ul>
<li>Kung <b>"RON 91 or higher"</b>, sapat na ang RON 91.</li>
<li>Kung <b>"RON 95"</b> at sinasabing kailangan (required), huwag bumaba sa 95.</li>
<li>Kung <b>"RON 95 recommended"</b> at may pahintulot sa mas mababa, puwede ang mas mababa pero maaaring humina ang takbo. Basahin ang eksaktong sinasabi ng manual mo.</li>
</ul>
<p>Ayon sa fueleconomy.gov, ang gasolinang mas mababa ang octane kaysa sa itinakda ay puwedeng <b>magpahina ng takbo ng makina</b>, at sa katagalan ay <b>makasira sa makina at sa emissions system</b>. Puwede rin itong makaapekto sa warranty. Marami sa mas bagong sasakyan ang kayang mag-adjust ng spark timing para bawasan ang knock, pero bababa pa rin ang lakas at ang tipid sa gasolina.</p>
<p><b>Sa motorsiklo at scooter:</b> ganito rin. Ayon sa Honda, ang paggamit ng regular na gasolina sa motor na idinisenyo para sa high-octane ay puwedeng makasama sa makina. Nasa owner's manual ng motor mo ang minimum na RON.</p>
<p><b>Kung wala ang manual:</b> tingnan ang online owner's manual sa opisyal na website ng gumawa ng sasakyan, o tanungin ang casa (dealer) gamit ang model at taon ng sasakyan mo.</p>

<h2>Sulit ba ang premium o super premium?</h2>
<p>Kung RON 91 lang ang hinihingi ng manual, kadalasan hindi. Ayon sa fueleconomy.gov, sa karaniwang pagmamaneho, <b>"you may get little to no benefit"</b> sa mas mataas na octane. Maaaring may tulong ito sa mabigat na gamit (severe duty), pero hindi iyon ang araw-araw na biyahe ng karamihan.</p>
<p>Kung RON 95 o pataas ang <b>hinihingi</b> ng manual, sulit ang bayad, dahil iyon ang kailangan ng makina.</p>
<p>Halimbawa ng agwat ng presyo, mula sa NCR price monitoring ng DOE para sa linggo ng <b>Disyembre 8 hanggang 14, 2026</b>, sa Parañaque:</p>
<table>
<tr><th>Brand</th><th>RON 91</th><th>RON 95</th><th>RON 97 o 100</th></tr>
<tr><td>Petron</td><td>₱68.00 hanggang ₱68.60</td><td>₱69.00 hanggang ₱69.60</td><td>₱79.00 hanggang ₱79.60 (RON 100)</td></tr>
<tr><td>Shell</td><td>₱70.40 hanggang ₱72.90</td><td>₱75.80 hanggang ₱78.30</td><td>₱81.40 hanggang ₱82.50 (RON 97)</td></tr>
</table>
<p>Sa Shell sa halimbawang ito, mga <b>₱5.40 kada litro</b> ang agwat ng pinakamababang presyo ng RON 91 at RON 95. Sa 40 litrong karga, mga <b>₱216</b> iyan bawat full tank. Nagbabago ang presyo bawat linggo, kaya <a href="/krudo/">tingnan sa Krudo ang presyo ngayon</a>.</p>
<p><b>Iba ang octane sa additives.</b> May brand na nagsasabing may panlinis ang gasolina nila. Halimbawa, sinasabi ng Caltex na ang Techron, na nasa Silver 91 at Platinum 95 nila, ay tumutulong panatilihing malinis ang makina. Sinasabi naman ng Shell na ang bagong V-Power ay naglilinis ng deposits sa makina. Claims ito ng kumpanya na hindi namin nasubukan, at hiwalay ito sa octane.</p>

<h2>Puwede bang maghalo ng 91 at 95?</h2>
<p>Wala kaming nakitang opisyal na pahina ng DOE o ng brand na direktang sumasagot dito. Ito ang aming paliwanag batay sa pamantayan sa itaas:</p>
<ul>
<li>Pasado sa iisang pamantayan ang mga grade, kaya ang halo ay gasolinang ang octane ay nasa pagitan ng dalawa.</li>
<li>Kung <b>RON 91</b> ang hinihingi ng manual, walang problema ang halo, dahil pareho silang 91 pataas.</li>
<li>Kung <b>RON 95</b> ang hinihingi, bababa sa 95 ang tangke kapag hinaluan ng 91. Iwasan ito. Kung napilitan kang magkarga ng mas mababa, bumalik sa tamang grade sa susunod na karga, at ipa-check sa mekaniko kung may knock o ping.</li>
</ul>

<h2>Ano ang tawag ng bawat brand</h2>
<p>Iba-iba ang pangalan ng produkto sa bawat brand. Ito ang nakita namin sa <b>opisyal na website</b> ng bawat kumpanya, sinuri noong Disyembre 17 at 18, 2026. Kung walang numero sa website ng brand, sinasabi namin.</p>
<table>
<tr><th>Brand</th><th>Regular (91)</th><th>Premium (95)</th><th>Super premium (97 pataas)</th></tr>
<tr><td>Petron</td><td>Xtra Advance (91 RON)</td><td>XCS (95 RON)</td><td>Blaze 100 Euro 6 (100 RON)</td></tr>
<tr><td>Shell</td><td>FuelSave Gasoline</td><td>V-Power Gasoline</td><td>V-Power Racing</td></tr>
<tr><td>Caltex</td><td>Silver 91 with Techron</td><td>Platinum 95 with Techron</td><td>Wala sa website</td></tr>
<tr><td>Phoenix</td><td>Super Regular 91</td><td>Premium 95</td><td>Premium 98</td></tr>
<tr><td>Seaoil</td><td>Extreme 91 (91+)</td><td>Extreme 95 (95 pataas)</td><td>Extreme 97 (97)</td></tr>
<tr><td>Cleanfuel</td><td>Clean 91</td><td>Premium 95</td><td>Race 97</td></tr>
<tr><td>PTT</td><td>Eco+ (main grade)</td><td>Power+ (premium grade)</td><td>Wala sa website</td></tr>
</table>
<ul>
<li><b>Shell:</b> walang RON na nakasulat sa product page nila sa Pilipinas. Ang FuelSave Gasoline ay "regular priced" at ang V-Power Racing ay may "enhanced octane", ayon sa Shell. Sa NCR price monitoring ng DOE, nakalista ang Shell sa RON 91, 95 at 97.</li>
<li><b>Caltex, Phoenix at Cleanfuel:</b> nasa pangalan ng produkto ang numero, pero hindi nila isinulat ang salitang RON.</li>
<li><b>PTT:</b> "main-grade" at "premium-grade" lang ang nakasulat, walang numero.</li>
<li><b>Hindi pa namin makumpirma</b> ang Unioil, TotalEnergies, Flying V at Jetti mula sa opisyal na pahina nila.</li>
</ul>
<p>Sa pump, laging basahin ang <b>RON na nakasulat sa label</b>, o tanungin ang attendant. Sa Krudo, ipinapakita rin ang pangalan ng produkto ng bawat brand sa tabi ng presyo.</p>

<h2>Paano naman ang diesel</h2>
<p>Hiwalay na fuel ang diesel at para lang sa <b>diesel engine</b>. Hindi octane ang sukat dito kundi <b>cetane</b>. Sa NCR price monitoring ng DOE, magkahiwalay ang <b>Diesel</b> at <b>Diesel Plus</b> (premium diesel). Halimbawa ng premium diesel, ayon sa mga kumpanya: Petron Turbo Diesel (sinasabi ng Petron na 60 ang cetane number nito), Shell V-Power Diesel, Caltex Power Diesel with Techron D at PTT Ultra+ Diesel ("high cetane level", ayon sa PTT).</p>
<p>Huwag kailanman maglagay ng gasolina sa diesel engine o diesel sa makinang pang-gasolina. Kung nagkamali ng karga, <b>huwag nang i-start ang makina</b>, at sabihan agad ang attendant o tumawag ng mekaniko.</p>
<p>Para sa detalye, basahin ang <a href="/guides/diesel-vs-diesel-plus/">Diesel vs Diesel Plus</a>.</p>

<h2>Mabilis na checklist</h2>
<ol>
<li>Basahin ang manual o label ng tangke. Alamin kung "or higher", "recommended" o "required".</li>
<li>Gamitin ang minimum na RON na itinakda. Huwag bumaba dito.</li>
<li>Huwag magbayad para sa mas mataas na grade kung hindi ito kailangan ng sasakyan mo.</li>
<li>Kung may knock o ping kahit tama ang RON, ipa-check sa mekaniko.</li>
<li>Ikumpara ang presyo ng parehong grade sa iba't ibang station. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>.</li>
</ol>
<p class="note">Batay sa draft na Philippine National Standard ng DOE para sa gasolina, sa DOE circulars, sa fueleconomy.gov (US DOE at EPA), sa online owner's manual ng Mazda, sa Honda, sa NCR price monitoring ng DOE at sa opisyal na product pages ng bawat brand, as of December 18, 2026. Laging sundin ang manual ng sasakyan mo at tingnan ang opisyal na pahina ng brand.</p>
''',
 sources=[
  ('DOE, Draft Philippine National Standard DPNS/DOE QS 008:2017, E-Gasoline fuel specification (minimum RON by grade)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/announcements/dpns_doe_qs_e10_2017_for_general_circulation.pdf'),
  ('DOE, Department Circular DC2013-09-0021, Implementing New Standard Specifications for Gasoline', 'https://legacy.doe.gov.ph/node/520'),
  ('Legaldex, text of DOE Department Circular DC2013-09-0021 (grades and color codes)', 'https://legaldex.com/laws/implementing-new-standard-specifications-for-gasoline'),
  ('DOE, Philippine National Standards for fuel quality (summary, about 2019)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/downstream_oil/fuel-quality-standards-pns.pdf'),
  ('DOE, Department Circular on Euro 4 fuels from January 1, 2016', 'https://legacy.doe.gov.ph/sites/default/files/pdf/consumer_connect/2016-dc2014-06-0004.pdf'),
  ('DOE OIMB, NCR price monitoring, week of December 8 to 14, 2026', 'https://d24qbtp4vooyzi.cloudfront.net/api/media/file/NCR%20LF%20Price%20Monitoring%208-14%20December%202026.pdf?prefix=dev%2Fmedia'),
  ('fueleconomy.gov (US DOE and EPA), Selecting the right octane fuel', 'https://www.fueleconomy.gov/feg/octane.shtml'),
  ('Mazda CX-9 online owner\'s manual, fuel requirements', 'https://owners-manual.mazda.com/gen/en/cx-9/cx-9_8hu7ee19k/contents/04040101.html'),
  ('Honda Motor Co., Motorcycle aftersales article on gasoline and octane (August 2025)', 'https://global.honda/en/motorcycle-aftersales/plusone/202508.html'),
  ('Petron, automotive fuels product page, checked December 18, 2026', 'https://www.petron.com/product_category/automotive-fuels'),
  ('Pilipinas Shell, retail products page, checked December 18, 2026', 'https://pilipinas.shell.com.ph/about-us/retail-products.html'),
  ('Shell Philippines, new Shell V-Power media release (2023)', 'https://www.shell.com.ph/about-us/media/media-releases/2023-media-releases/shell-launches-best-ever-shell-v-power-fuel-yet-restores-engine-to-like-new.html'),
  ('Caltex Philippines, gasoline with Techron product page, checked December 18, 2026', 'https://www.caltex.com/ph/products/fuels/gasoline-with-techron.html'),
  ('Caltex Philippines, fuels product page', 'https://www.caltex.com/ph/products/fuels'),
  ('Phoenix Fuels, fuel products page, checked December 18, 2026', 'https://www.phoenixfuels.ph/fuel-products/'),
  ('Seaoil, Extreme 91 product page', 'https://www.seaoil.com.ph/seaoil-fuels/extreme-91'),
  ('Seaoil, Extreme 95 product page', 'https://www.seaoil.com.ph/seaoil-fuels/extreme-95'),
  ('Seaoil, Extreme 97 product page', 'https://www.seaoil.com.ph/seaoil-fuels/extreme-97'),
  ('Cleanfuel, products page, checked December 18, 2026', 'https://www.cleanfuel.ph/products/'),
  ('PTT Philippines, fuels page, checked December 18, 2026', 'https://www.pttphilippines.com/fuels'),
 ]),

# ---------------------------------------------------------------- 5. Diesel vs Diesel Plus
dict(slug='diesel-vs-diesel-plus', updated='2026-12-16', icon='🛻',
 title="Diesel vs Diesel Plus: sulit ba ang premium diesel?",
 desc="Ano ang pagkakaiba ng regular diesel at premium diesel, ano ang cetane at additives, sino ang posibleng makinabang, at ang biodiesel blend as of 2026.",
 h1="Diesel vs Diesel Plus: sulit ba ang premium diesel?",
 lead="Sa DOE price monitoring, magkahiwalay ang Diesel at Diesel Plus. Narito kung ano ang pinagkaiba nila at kung kailan may saysay ang dagdag na bayad.",
 body='''
<h2>Ano ang Diesel Plus</h2>
<p>Sa lingguhang NCR price monitoring ng DOE, magkahiwalay na nakalista ang <b>Diesel</b> at <b>Diesel Plus</b>. Ang Diesel Plus ay ang tinatawag na <b>premium diesel</b> ng bawat brand, na karaniwang may dagdag na additives o mas mataas na cetane, at mas mahal kada litro.</p>
<p>Iba-iba ang pangalan nito bawat kumpanya. Halimbawa, ayon sa opisyal na website nila:</p>
<ul>
<li><b>Petron:</b> Diesel Max (Euro 4) at <b>Turbo Diesel</b>, na sinasabi ng Petron na may 60 cetane at "high-cetane formulation for new turbo-charged diesel engines".</li>
<li><b>Caltex:</b> <b>Diesel with Techron D</b> at <b>Power Diesel with Techron D</b>. Sinasabi ng Caltex na ang Techron D ay tumutulong mag-alis ng deposits at pumigil sa dumi.</li>
</ul>
<p>Claims ito ng kumpanya. Hindi namin ito nasubukan.</p>

<h2>Ano ang cetane</h2>
<p>Kung octane ang sukat sa gasolina, <b>cetane</b> naman sa diesel. Ayon sa Energy Education ng University of Calgary, ang mas mataas na cetane ay nangangahulugan ng mas maikling ignition delay at mas buong pagsunog ng diesel. Hindi pa namin makumpirma ang minimum na cetane sa Philippine National Standard para sa diesel (PNS/DOE QS 004:2017), kaya hindi namin ito binabanggit na numero.</p>

<h2>Pare-parehong Euro 4 ang lahat</h2>
<p>Mula <b>Enero 1, 2016</b>, sa ilalim ng DOE Department Circular na pinirmahan noong Hunyo 8, 2015, <b>Euro 4-PH lang na gasolina at diesel</b> ang puwedeng ibenta. Ang sulfur ay hanggang 50 ppm na lang, mula sa 500 ppm noong Euro 2. Kaya kahit regular diesel, pasado na sa pamantayan.</p>
<p>May eksepsiyon noong 2026. Ayon sa ulat ng BusinessWorld (Marso 2026), pinayagan ng DOE ang "temporary and controlled" na pagbebenta ng <b>Euro II fuel</b> para sa mga sasakyang 2015 pababa, traditional jeepneys, at industrial at marine users. Dapat hiwalay ito at may abiso sa station. Hindi pa namin makumpirma kung epektibo pa ito ngayong Disyembre 2026. Kung bago ang sasakyan mo, siguraduhing Euro 4 ang binibili mo.</p>

<h2>Sino ang posibleng makinabang</h2>
<ul>
<li><b>Bagong turbo diesel engines</b> na ang manual ay nagrerekomenda ng mataas na cetane o premium diesel.</li>
<li><b>Sasakyang mahaba ang biyahe araw-araw</b>, kung saan mas ramdam ang epekto ng malinis na injectors, ayon sa claim ng mga kumpanya.</li>
<li>Kung luma at maayos naman ang takbo ng makina mo, at walang sinasabi ang manual, malamang sapat na ang regular diesel.</li>
</ul>
<p>Simpleng kuwenta: kung halimbawa ₱3 kada litro ang agwat at 50 litro ang refill mo, ₱150 ang dagdag bawat refill. Tanungin ang sarili kung may nakikita kang pagbabago sa takbo o konsumo na katumbas niyan.</p>

<h2>Biodiesel: gaano karami ang halo</h2>
<p>Ang <b>Biofuels Act (RA 9367, 2007)</b> ay nag-uutos na may halong biodiesel ang diesel. Sa <b>DOE Department Circular 2024-05-0014</b>, itinakda ang <b>B3 (3%) mula Oktubre 1, 2024</b>, B4 pagsapit ng Oktubre 1, 2025, at B5 pagsapit ng Oktubre 1, 2026.</p>
<p>Pero ayon sa ulat ng Inquirer (Hulyo 2025), ipinagpaliban ng DOE ang B4 at B5 dahil sa biglang taas ng presyo ng coconut oil. Ayon naman sa ulat ng Manila Bulletin noong <b>Agosto 31, 2026</b>, nasa <b>B3</b> pa rin ang halo at may planong itaas ito sa 2027. Hindi pa namin ito nakumpirma sa opisyal na pahina ng DOE para sa Disyembre 2026.</p>

<h2>Paalala sa pagpili</h2>
<ol>
<li>Sundin ang manual ng sasakyan.</li>
<li>Ikumpara ang presyo ng Diesel at Diesel Plus sa parehong station at sa ibang station. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>.</li>
<li>Para sa gasolina, basahin ang <a href="/guides/ron-91-95-97-alin-ang-para-sa-sasakyan-mo/">gabay sa RON</a>. Para sa tipid tips, basahin ang <a href="/guides/tipid-sa-gas-para-sa-drivers-at-riders/">tipid sa gas</a>.</li>
</ol>
<p class="note">Batay sa DOE circulars sa Euro 4 at biodiesel, sa RA 9367, sa opisyal na product pages ng Petron at Caltex, at sa mga ulat ng balita na may petsa, as of December 2026. Tingnan ang DOE para sa kasalukuyang biodiesel blend at fuel standards.</p>
''',
 sources=[
  ('DOE OIMB, NCR price monitoring, week of December 8 to 14, 2026 (Diesel and Diesel Plus)', 'https://d24qbtp4vooyzi.cloudfront.net/api/media/file/NCR%20LF%20Price%20Monitoring%208-14%20December%202026.pdf?prefix=dev%2Fmedia'),
  ('Petron, automotive fuels product page, checked December 16, 2026', 'https://www.petron.com/product_category/automotive-fuels'),
  ('Caltex Philippines, fuels product page', 'https://www.caltex.com/ph/products/fuels'),
  ('Energy Education, University of Calgary, Cetane number', 'https://energyeducation.ca/encyclopedia/Cetane_number'),
  ('DOE, Department Circular on Euro 4 fuels from January 1, 2016', 'https://legacy.doe.gov.ph/sites/default/files/pdf/consumer_connect/2016-dc2014-06-0004.pdf'),
  ('DOE, Philippine National Standards for fuel quality (summary, about 2019)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/downstream_oil/fuel-quality-standards-pns.pdf'),
  ('Republic Act No. 9367, Biofuels Act of 2006 (approved January 12, 2007), Lawphil', 'https://lawphil.net/statutes/repacts/ra2007/ra_9367_2007.html'),
  ('DOE, Department Circular 2024-05-0014 on biodiesel blend schedule', 'https://legacy.doe.gov.ph/node/26190'),
  ('Inquirer, DOE suspends biodiesel blend hikes (news report, July 23, 2025)', 'https://business.inquirer.net/536972/doe-suspends-biodiesel-blend-hikes'),
  ('Manila Bulletin, government eyes higher biodiesel blend in 2027 (news report, August 31, 2026)', 'https://mb.com.ph/2026/08/31/govt-eyes-higher-biodiesel-blend-in-2027-as-coconut-oil-prices-ease'),
  ('BusinessWorld, DOE clears limited rollout of Euro II fuels (news report, March 23, 2026)', 'https://www.bworldonline.com/top-stories/2026/03/23/737902/doe-clears-limited-rollout-of-euro-ii-fuels/'),
 ]),

# ---------------------------------------------------------------- 6. Tipid tips
dict(slug='tipid-sa-gas-para-sa-drivers-at-riders', updated='2026-12-16', icon='💡',
 title="Tipid sa gas: praktikal na tips para sa drivers at riders",
 desc="Makatipid sa gasolina at diesel para sa jeep, UV Express, tricycle, motorcycle at delivery riders at private cars. Batay sa payo ng DOE at fueleconomy.gov.",
 h1="Tipid sa gas para sa drivers at riders",
 lead="Bawat litrong natitipid ay dagdag sa uwi. Narito ang tips na may basehan, para sa jeep, UV, tricycle, motor at kotse.",
 body='''
<h2>Mga pangunahing tipid tips</h2>
<p>Galing ang karamihan nito sa gabay ng <b>DOE</b> sa "efficient driving" (2016) at sa <b>fueleconomy.gov</b> ng US Department of Energy:</p>
<ul>
<li><b>Iwasan ang biglang arangkada at biglang preno.</b> Ayon sa fueleconomy.gov, puwedeng bumaba nang 10 hanggang 40% ang mileage sa stop-and-go dahil sa agresibong pagmamaneho.</li>
<li><b>Tantiyahin ang traffic sa unahan.</b> Bitawan nang maaga ang silinyador kapag may pulang ilaw o trapik.</li>
<li><b>Huwag mag-idle nang matagal.</b> Sabi ng fueleconomy.gov, patayin ang makina kung lampas isang minuto ang hinto, basta hindi sobrang dalas sa isang araw.</li>
<li><b>Bawasan ang dalang bigat.</b> Ayon sa DOE, bawat dagdag na 50 kilo ay puwedeng magbawas nang mga 2% sa mileage.</li>
<li><b>Pagsabayin ang lakad</b> at iwasan ang rush hour kung kaya.</li>
<li><b>Huwag punuin hanggang umapaw</b> ang tangke.</li>
</ul>

<h2>Gulong at maintenance</h2>
<ul>
<li><b>Tamang hangin sa gulong.</b> Ayon sa fueleconomy.gov, bumababa nang mga 0.2% ang mileage sa bawat 1 psi na kulang. Gamitin ang presyong nakasulat sa pinto o sa manual, hindi ang maximum na nakalimbag sa gulong.</li>
<li><b>Regular na tune-up.</b> Ayon sa DOE, ang makinang hindi maayos ang tune-up ay puwedeng gumamit ng hanggang 20% na mas maraming gasolina.</li>
<li><b>Tamang grade ng langis</b> ayon sa manual.</li>
<li><b>Tamang fuel.</b> Gamitin ang RON na itinakda ng manual. Ayon sa fueleconomy.gov, kadalasan maliit o walang benepisyo ang mas mataas na octane. Tingnan ang <a href="/guides/ron-91-95-97-alin-ang-para-sa-sasakyan-mo/">gabay sa RON</a>.</li>
</ul>

<h2>Para sa jeep at UV Express</h2>
<ul>
<li>Sa terminal, patayin ang makina habang naghihintay ng pasahero kung matagal ang hintuan.</li>
<li>Panatilihing steady ang takbo sa pagitan ng sakayan. Mas matipid ang tuloy-tuloy kaysa paulit-ulit na arangkada.</li>
<li>Bantayan ang konsumo bawat araw sa isang notebook. Kapag biglang tumaas, maaaring may sira na dapat ipa-check.</li>
<li>Kung may franchise ka, alamin kung kwalipikado ka sa fuel discount. Basahin ang <a href="/guides/fuel-subsidy-para-sa-puv-drivers/">gabay sa fuel subsidy para sa PUV</a>.</li>
</ul>

<h2>Para sa tricycle, motorcycle at delivery riders</h2>
<ul>
<li>Planuhin ang ruta ng deliveries para hindi pabalik-balik.</li>
<li>Silipin ang hangin ng gulong kahit isang beses kada linggo. Mas ramdam ito sa maliit na gulong.</li>
<li>Panatilihing malinis at may langis ang kadena ayon sa manual ng motor.</li>
<li>Huwag mag-overload ng karga o sakay.</li>
</ul>

<h2>Para sa private cars</h2>
<ul>
<li>Ayon sa DOE, kadalasang pinakamatipid ang bilis na mga 75 hanggang 90 kph, o ilalim ng 3,000 rpm.</li>
<li>Gamitin nang matipid ang aircon. Sa mataas na bilis, isara ang bintana.</li>
<li>Pagkatapos i-start sa umaga, umandar na agad nang dahan-dahan. Sayang ang mahabang pag-iinit habang naka-idle.</li>
<li>Ikumpara ang presyo bago mag-refill. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>.</li>
</ul>

<h2>Katiwala ng biyaya: tipid bilang pananampalataya</h2>
<p>Para sa mga Kristiyano, ang pagtitipid ay hindi lang diskarte. Bahagi ito ng pagiging <b>katiwala (steward)</b>. Ayon sa GotQuestions.org, ang Diyos ang may-ari ng lahat, at tayo ay mga tagapamahala ng ipinagkatiwala Niya, kasama ang oras, ari-arian at kalusugan, hindi lang pera.</p>
<ul>
<li><b>Kawikaan 21:20</b> (KJV): "There is treasure to be desired and oil in the dwelling of the wise; but a foolish man spendeth it up."</li>
<li><b>Lucas 14:28</b> (KJV): "For which of you, intending to build a tower, sitteth not down first, and counteth the cost, whether he have sufficient to finish it?" Bago bumiyahe, kuwentahin ang gastos.</li>
<li><b>Lucas 16:10</b> (KJV): "He that is faithful in that which is least is faithful also in much." Kahit piso kada litro, mahalaga ang katapatan sa maliit.</li>
</ul>
<p>Ang natitipid sa gas ay puwedeng mapunta sa pamilya, sa ipon, o sa pagtulong sa kapwa.</p>
<p class="note">Batay sa efficient driving tips ng DOE (2016), sa fueleconomy.gov ng US DOE, sa GotQuestions.org at sa King James Version ng Biblia, as of December 2026. Laging sundin ang manual ng sasakyan mo at tingnan ang DOE para sa iba pang gabay.</p>
''',
 sources=[
  ('DOE, CO2 Mitigation through Efficient Driving, tips (March 2016)', 'https://legacy.doe.gov.ph/sites/default/files/pdf/consumer_connect/2016-efficient_driving_tips.pdf'),
  ('fueleconomy.gov (US DOE and EPA), Driving more efficiently', 'https://www.fueleconomy.gov/feg/driveHabits.jsp'),
  ('fueleconomy.gov (US DOE and EPA), Keeping your vehicle in shape', 'https://www.fueleconomy.gov/feg/maintain.jsp'),
  ('fueleconomy.gov (US DOE and EPA), Selecting the right octane fuel', 'https://www.fueleconomy.gov/feg/octane.shtml'),
  ('GotQuestions.org, What is biblical stewardship?', 'https://www.gotquestions.org/biblical-stewardship.html'),
  ('Bible Hub, Proverbs 21:20, King James Version', 'https://biblehub.com/kjv/proverbs/21-20.htm'),
  ('King James Bible Online, Luke 14:28, King James Version', 'https://www.kingjamesbibleonline.org/Luke-14-28/'),
  ('King James Bible Online, Luke 16:10, King James Version', 'https://www.kingjamesbibleonline.org/Luke-16-10/'),
 ]),

# ---------------------------------------------------------------- 7. Fuel subsidy
dict(slug='fuel-subsidy-para-sa-puv-drivers', updated='2026-12-16', icon='🚌',
 title="Fuel subsidy at fuel discount para sa PUV drivers (Disyembre 2026)",
 desc="Status ng fuel discount at fuel subsidy para sa jeepney at UV Express drivers as of Disyembre 2026: sino ang puwede, paano mag-claim, cap, at saan magreklamo.",
 h1="Fuel subsidy at fuel discount para sa PUV drivers",
 lead="Noong 2026, may cash subsidy at per-liter na discount para sa PUV drivers dahil sa taas ng presyo ng langis. Narito ang alam namin, ang hindi pa kumpirmado, at kung saan magtanong.",
 body='''
<h2>Una, ang paalala tungkol sa source</h2>
<p>Hindi nag-load ang opisyal na website ng <b>LTFRB</b> noong sinuri namin, at wala kaming nakitang artikulo ng PNA tungkol sa per-liter discount. Kaya karamihan ng detalye sa ibaba ay <b>ayon sa ulat ng balita</b>, at sinasabi namin kung alin. Bago mag-claim, kumpirmahin sa opisyal na Facebook page o website ng LTFRB, o sa LTFRB office na malapit sa inyo.</p>
<p>Ang nakumpirma namin mula sa DOE mismo: noong Hunyo 2025, sinabi ng DOE na ang subsidies ay ina-activate kapag ang average ng Dubai crude ay lumampas sa US$80 kada bariles.</p>

<h2>Unang round: cash subsidy (Marso hanggang Abril 2026)</h2>
<ul>
<li>Ayon sa ulat ng Inquirer at GMA News, nagsimula ang payout noong <b>Marso 17, 2026</b>. Ang badyet ay iniulat na mga ₱2.4 bilyon hanggang ₱2.5 bilyon (magkaiba ang numero sa dalawang ulat).</li>
<li>Mula <b>₱1,500 hanggang ₱10,000</b> bawat benepisyaryo, depende sa uri ng sasakyan at kung operator o driver.</li>
<li>Sakop, ayon sa ulat: jeepneys (modern at traditional), P2P at buses, minibuses, school transport, taxi, UV Express, Filcab, TNVS, tricycle at delivery services.</li>
<li>Ang drivers na hindi nakatanggap ay puwedeng mag-register gamit ang QR code ng LTFRB (Marso 31, 2026, ayon sa Inquirer).</li>
</ul>

<h2>Fuel discount kada litro (Abril hanggang Disyembre 2026)</h2>
<ul>
<li><b>Abril 14, 2026:</b> nagsimula ang <b>₱10 kada litro</b> na discount sa diesel para sa PUV na may valid LTFRB franchise, una sa jeepneys at UV Express, ayon sa ulat ng Manila Bulletin. Ang gobyerno ang nagbabayad sa station sa pamamagitan ng LandBank.</li>
<li><b>Cap:</b> hanggang <b>150 litro kada linggo</b> bawat unit.</li>
<li><b>Agosto 15, 2026:</b> itinaas sa <b>₱12 kada litro</b> para sa jeepneys at UV Express, ayon sa ulat ng Philstar. Iyan ay hanggang ₱1,800 kada linggo.</li>
<li><b>Nobyembre 17, 2026:</b> ayon sa ulat ng Daily Tribune na sumipi sa isang DOE undersecretary, halos ₱1.3 bilyon na ang naipamahagi sa mga 10 milyong transaksyon sa mahigit 4,000 stations.</li>
</ul>

<h2>Paano mag-avail ng discount</h2>
<ol>
<li>Pumunta sa <b>participating station</b>. May listahan ang DOE ng participating stations (nakita namin ang pamagat na "as of 17 August 2026" sa isang pahina ng DOE). Tanungin din ang station mismo.</li>
<li>Bago mag-refill, <b>ibigay ang plate number</b> ng sasakyan. Ayon sa ulat ng Manila Bulletin (Agosto 2026), sinusuri ng app ng station ang database ng LTFRB.</li>
<li>Kung kwalipikado, <b>awtomatikong ibabawas</b> ang discount at ang discounted na presyo lang ang babayaran mo.</li>
<li>Humingi ng resibo at itala ang litro, para alam mo kung malapit ka na sa 150 litrong cap.</li>
</ol>

<h2>Ano ang hindi pa namin makumpirma</h2>
<ul>
<li><b>Kung tuloy pa ang ₱12 kada litro sa Enero 2027.</b> Ayon sa ulat ng TopGear (Agosto 2026), sinabi ng DOE na hanggang katapusan ng 2026 ito "as long as we have funds". Wala pa kaming nakitang anunsiyo para sa 2027.</li>
<li><b>Kung may hiwalay na ayuda</b> para sa tricycle drivers sa pamamagitan ng DILG o LGU, o para sa delivery riders sa pamamagitan ng DTI, noong 2026.</li>
<li>Ang eksaktong probisyon sa 2026 national budget na nagtatakda ng subsidy.</li>
</ul>
<p>Iba pang tulong na nabalita: ayon sa ulat ng Daily Tribune (Agosto 2026), sakop din ang transport workers ng <b>DSWD UPLIFT</b> na ₱2,000 kada buwan hanggang Disyembre 2026. Para sa magsasaka at mangingisda, opisyal na inanunsiyo ng <b>DA</b> ang PAFFP na ₱2,325 bawat benepisyaryo mula Abril 15, 2026.</p>

<h2>Saan magreklamo o magtanong</h2>
<ul>
<li><b>eGovPH app:</b> ayon sa ulat ng GMA News (Marso 2026), may "Gas Station Concerns" sa eReport o Complaint Center ng eGov app ng DOE at DICT, para sa hoarding, hindi awtorisado o malaking taas-presyo, pagtangging magbenta, kakulangan at mahabang pila.</li>
<li><b>DOE main office:</b> Energy Center, 34th St., Rizal Drive, BGC, Taguig. Trunkline (632) 8479-2900, ayon sa contact page ng DOE.</li>
<li><b>DOE field offices</b> sa Luzon, Visayas at Mindanao, nakalista sa website ng DOE.</li>
<li><b>LTFRB</b> para sa tanong tungkol sa franchise, listahan ng benepisyaryo at cash subsidy. Gamitin lang ang opisyal nilang page o office.</li>
</ul>
<p>Para sa iba pang paraan ng pagtitipid, basahin ang <a href="/guides/tipid-sa-gas-para-sa-drivers-at-riders/">tipid sa gas para sa drivers at riders</a>, at <a href="/krudo/">tingnan sa Krudo ang presyo sa Parañaque</a>.</p>
<p class="note">Batay sa pahina ng DOE (Hunyo 2025), sa DOE contact page, sa anunsiyo ng DA, at sa mga ulat ng Inquirer, GMA News, Manila Bulletin, Philstar, TopGear at Daily Tribune na may petsa, as of December 2026. Kumpirmahin muna sa LTFRB at DOE bago mag-claim, dahil maaaring nagbago na ang halaga o tuntunin.</p>
''',
 sources=[
  ('DOE, meeting with oil industry; subsidies when Dubai crude exceeds US$80 (June 23, 2025)', 'https://legacy.doe.gov.ph/node/28663'),
  ('DOE, contact us page, checked December 16, 2026', 'https://doe.gov.ph/contact-us'),
  ('DOE, field offices contact list', 'https://legacy.doe.gov.ph/node/3834'),
  ('DOE, page listing Fuel Subsidy Program participating stations (as of August 17, 2026)', 'https://doe.gov.ph/retail-pump-prices-metro-manila'),
  ('Department of Agriculture, PAFFP nationwide distribution (April 2026)', 'https://www.da.gov.ph/da-rolls-out-p10b-paffp-nationwide-distribution/'),
  ('Inquirer, drivers without fuel subsidy can register via QR code (news report, March 31, 2026)', 'https://newsinfo.inquirer.net/2204650/ltfrb-drivers-without-fuel-subsidy-can-now-register-via-qr-code'),
  ('GMA News, LTFRB fuel subsidy for transport workers (news report, March 30, 2026)', 'https://www.gmanetwork.com/news/topstories/nation/981967/ltfrb-fuel-subsidy-transport-workers/story/'),
  ('Manila Bulletin, P10 per liter subsidy for PUVs starts (news report, April 14, 2026)', 'https://mb.com.ph/2026/04/14/better-than-fuel-tax-suspension-govt-starts-p10liter-subsidy-for-puvs'),
  ('Philstar, fuel discount for transport sector raised to P12 per liter (news report, August 5, 2026)', 'https://www.philstar.com/headlines/2026/08/05/2547199/fuel-discount-subsidy-transport-sector-raised-p12-liter'),
  ('Manila Bulletin, how the fuel discount works at stations (news report, August 16, 2026)', 'https://mb.com.ph/2026/08/16/fuel-discount-could-go-as-high-as-p17l-in-some-gas-stations-ltfrb-says'),
  ('TopGear Philippines, jeepney and UV Express fuel subsidy until end of year (news report, August 18, 2026)', 'https://www.topgear.com.ph/news/motoring-news/jeepney-uv-express-fuel-subsidy-end-of-year-a6941-20260818'),
  ('Daily Tribune, DOTr rolls out expanded fuel discounts and cash aid (news report, August 6, 2026)', 'https://tribune.net.ph/2026/08/06/dotr-rolls-out-expanded-fuel-discounts-cash-aid'),
  ('Daily Tribune, government distributes close to P1.3B fuel subsidy (news report, November 17, 2026)', 'https://tribune.net.ph/2026/11/17/govt-distributes-close-to-p13b-fuel-subsidy'),
  ('GMA News, DOE launches online portal for gas station price violations (news report, March 9, 2026)', 'https://www.gmanetwork.com/news/money/economy/979260/doe-launches-online-portal-for-gas-station-price-violations/story'),
 ]),

# ---------------------------------------------------------------- 8. Lingguhang trend
dict(slug='lingguhang-presyo-ng-gas-sa-metro-manila', updated='2026-12-16', icon='📈',
 title="Lingguhang presyo ng gas sa Metro Manila: trend ng RON 95 at diesel",
 desc="Lingguhang trend ng presyo ng gas at diesel sa Metro Manila mula sa DOE NCR price monitoring, simula Disyembre 8 hanggang 14, 2026. Paano basahin ang chart.",
 h1="Lingguhang presyo ng gas sa Metro Manila",
 lead="Bawat linggo, idinadagdag namin dito ang bagong datos ng DOE para sa buong NCR. Narito ang chart, ang table, at kung paano ito basahin.",
 body='''
<h2>Ang trend ngayong linggo</h2>
<!--TREND-->
<p>Ang datos ay galing sa <b>lingguhang NCR price monitoring ng DOE</b>. Nagsimula kami sa linggo ng <b>Disyembre 8 hanggang 14, 2026</b>, at nadaragdagan ito ng isang linggo tuwing may bagong file ang DOE. Kaya sa unang mga linggo, maikli pa ang chart.</p>

<h2>Paano basahin ang chart</h2>
<ul>
<li><b>Ang linya</b> ay ang <b>common price</b> sa buong NCR: ang presyong pinakamadalas lumabas sa magkakaibang brand. Ito ang pinakamalapit sa "karaniwang presyo".</li>
<li><b>Ang may kulay na bahagi (shaded range)</b> ay mula sa pinakamababa hanggang pinakamataas na presyong nakita ng DOE sa NCR noong linggong iyon.</li>
<li><b>Malapad na shaded range</b> ay nangangahulugang malaki ang agwat ng mura at mahal na stations. Mas sulit mag-compare sa ganitong linggo.</li>
<li><b>Ang bawat punto</b> ay isang linggo, may label na petsa ng linggo ng DOE.</li>
</ul>
<p>Halimbawa, sa unang linggo (Disyembre 8 hanggang 14, 2026): <b>RON 95</b> ₱60.60 hanggang ₱81.10, common ₱76.30. <b>Diesel</b> ₱77.00 hanggang ₱87.20, common ₱83.70. <b>Gasoline RON 97/100</b> ₱64.25 hanggang ₱87.50, common ₱78.50.</p>

<h2>Anong lungsod ang sakop</h2>
<p>Sa file ng DOE para sa linggo ng Disyembre 8 hanggang 14, 2026, 12 lungsod ang na-monitor: Manila, Makati, Parañaque, Caloocan, Quezon City, Taguig, Pasig, Marikina, Valenzuela, Navotas, Pasay at Muntinlupa. Hindi kasama sa listahang iyon ang Las Piñas, Malabon, Mandaluyong, San Juan at Pateros. Para sa mga lugar na iyon, mas mahalaga ang ulat ng kapwa drivers sa Dunong Presyo.</p>
<p>Tandaan din na <b>sample lang</b> ng stations ang tinatawagan ng DOE, ayon sa pag-aaral ng Philippine Competition Commission. Kaya puwedeng may station na mas mura o mas mahal pa kaysa sa range.</p>

<h2>Ano ang nagpapagalaw sa trend</h2>
<ul>
<li><b>Lingguhang adjustment tuwing Martes.</b> Ang monitoring ng DOE ay ginagawa sa unang mga araw ng linggo, kaya ang file ay karaniwang nagpapakita ng presyo pagkatapos ng adjustment ng Martes na iyon. Basahin ang <a href="/guides/kailan-nagbabago-ang-presyo-ng-gas/">kailan nagbabago ang presyo</a>.</li>
<li><b>Presyo ng langis sa mundo at palitan ng piso.</b> Ito ang mga salik na iniuulat ng Oil Price Monitor ng DOE, ayon sa pag-aaral ng PCC. Kapag tumaas ang krudo o humina ang piso, karaniwang sumusunod ang presyo sa pump sa mga susunod na Martes.</li>
<li><b>Buwis.</b> Sa ilalim ng RA 12316 (Marso 2026), puwedeng suspindihin ang excise tax kapag mataas ang Dubai crude. Noong 2026, LPG at kerosene lang ang na-suspend, hindi gasolina at diesel.</li>
<li><b>Staggered hikes.</b> Kapag hinati sa ilang araw ang malaking taas-presyo, puwedeng hindi pa buo ang taas sa monitoring ng linggong iyon.</li>
</ul>

<h2>May price freeze ba kapag may kalamidad?</h2>
<p>Sa ilalim ng <b>Price Act (RA 7581)</b>, ina-freeze ang presyo ng basic necessities sa lugar na may state of calamity, hanggang 60 araw. Sa RA 10623, idinagdag ang household LPG at kerosene. Ayon sa advisory ng DOE, sa state of calamity, naka-freeze nang 15 araw ang presyo ng <b>kerosene at household LPG (11 kg pababa)</b>. Hindi binanggit ang gasolina at diesel, kaya hindi namin sinasabing sakop sila ng freeze.</p>

<h2>Paano gamitin ang trend</h2>
<ol>
<li>Tingnan kung pataas o pababa ang linya nitong huling mga linggo.</li>
<li>Kung malapad ang range, maghanap ng mas murang station. <a href="/krudo/">Tingnan sa Krudo ang presyo sa Parañaque</a>.</li>
<li>Basahin ang <a href="/guides/paano-basahin-doe-price-monitoring/">gabay sa DOE price monitoring</a> para sa detalye ng bawat lungsod at brand.</li>
</ol>
<p class="note">Batay sa lingguhang NCR price monitoring ng DOE simula Disyembre 8 hanggang 14, 2026, sa PCC Discussion Paper No. 01 (2021), sa RA 7581, RA 10623 at RA 12316, at sa advisory ng DOE, as of December 2026. Tingnan ang opisyal na NCR pump prices page ng DOE para sa pinakabagong file.</p>
''',
 sources=[
  ('DOE, NCR retail pump prices page (weekly PDFs), checked December 16, 2026', 'https://doe.gov.ph/data-and-prices/liquid-fuels/retail-pump-prices/ncr-pump-prices'),
  ('DOE OIMB, Prevailing Retail Prices of Petroleum Products NCR, week of December 8 to 14, 2026', 'https://d24qbtp4vooyzi.cloudfront.net/api/media/file/NCR%20LF%20Price%20Monitoring%208-14%20December%202026.pdf?prefix=dev%2Fmedia'),
  ('Philippine Competition Commission, Discussion Paper No. 01 s. 2021, What fuel prices can tell us', 'https://phcc.gov.ph/storage/pdf-resources/1678083901_PCC-Discussion-Paper-2021-01-What-fuel-prices-can-tell-us-DOE-Price-Monitoring-Data-in-Competition-Enforcement-and-Consumer-Welfare.pdf'),
  ('Republic Act No. 7581, Price Act (May 27, 1992), Lawphil', 'https://lawphil.net/statutes/repacts/ra1992/pdf/ra_7581_1992.pdf'),
  ('DOE, RA 10623 and household LPG and kerosene as basic necessities', 'https://legacy.doe.gov.ph/node/5741'),
  ('DOE, advisory on price freeze of kerosene and household LPG during calamity', 'https://legacy.doe.gov.ph/node/9067'),
  ('Republic Act No. 12316 (2026), fuel excise suspension, Lawphil', 'https://lawphil.net/statutes/repacts/ra2026/ra_12316_2026.html'),
 ]),
]
