/* Presyo ng Papeles — official government fees for common documents. Made by Dunong (https://dunong.org).
   fee: official fee in pesos (0 = free). extra: what is paid on top, by channel. ftj: free for a first-time jobseeker under RA 11261. */
(function () {
  var P = window.Py || { t: function (a) { return a; } };
  var D = window.PapelesData = {
    checked: '2026-12-17',
    docs: [
      { id: 'birth', tl: 'PSA birth certificate (walk-in)', en: 'PSA birth certificate (walk-in)', fee: 155, ftj: true, where: ['PSA Civil Registry System outlet', 'PSA Civil Registry System outlet'], extra: ['Mas mahal kapag online at ipinadeliver; tingnan ang halaga sa PSA Serbilis o PSAHelpline bago magbayad.', 'Online with delivery costs more; check the amount on PSA Serbilis or PSAHelpline before paying.'], src: 'psa' },
      { id: 'marriage', tl: 'PSA marriage certificate (walk-in)', en: 'PSA marriage certificate (walk-in)', fee: 155, ftj: true, where: ['PSA Civil Registry System outlet', 'PSA Civil Registry System outlet'], src: 'psa' },
      { id: 'death', tl: 'PSA death certificate (walk-in)', en: 'PSA death certificate (walk-in)', fee: 155, ftj: false, where: ['PSA Civil Registry System outlet', 'PSA Civil Registry System outlet'], src: 'psa' },
      { id: 'cenomar', tl: 'CENOMAR (walk-in)', en: 'CENOMAR (walk-in)', fee: 210, ftj: false, where: ['PSA Civil Registry System outlet', 'PSA Civil Registry System outlet'], src: 'psa' },
      { id: 'nbi', tl: 'NBI clearance', en: 'NBI clearance', fee: 130, ftj: true, where: ['clearance.nbi.gov.ph, tapos sa NBI branch', 'clearance.nbi.gov.ph, then an NBI branch'], extra: ['May dagdag na e-payment fee (karaniwang ₱25 hanggang ₱30) depende sa paraan ng pagbayad.', 'There is an added e-payment fee (usually ₱25 to ₱30) depending on how you pay.'], src: 'nbi' },
      { id: 'police', tl: 'National police clearance', en: 'National police clearance', fee: 150, ftj: true, where: ['pnpclearance.ph, tapos sa police station', 'pnpclearance.ph, then a police station'], extra: ['May maliit na transaction fee. Noong Hunyo 2026, nagpanukala ang PNP na itaas ang bayad; tingnan ang halaga sa portal bago magbayad.', 'There is a small transaction fee. In June 2026 the PNP proposed raising the fee; check the amount on the portal before paying.'], src: 'pnp' },
      { id: 'brgy', tl: 'Barangay clearance', en: 'Barangay clearance', fee: null, ftj: true, where: ['Barangay hall', 'Barangay hall'], extra: ['Iba-iba ang bayad bawat barangay. Humingi ng opisyal na resibo.', 'The fee differs by barangay. Ask for an official receipt.'], src: 'ra11261' },
      { id: 'passport', tl: 'Passport (regular)', en: 'Passport (regular processing)', fee: 950, ftj: false, where: ['DFA, mag-appointment sa passport.gov.ph', 'DFA, book at passport.gov.ph'], extra: ['₱1,200 kung expedited. ₱350 na multa kung nawala o nasira ang lumang passport. Puwedeng may convenience fee ang payment center. Hindi sakop ng libreng papeles para sa first-time jobseeker.', '₱1,200 for expedited. ₱350 penalty if the old passport was lost or damaged. The payment center may add a convenience fee. Not covered by the first-time jobseeker waiver.'], src: 'dfa' },
      { id: 'postal', tl: 'Postal ID (regular)', en: 'Postal ID (regular)', fee: 550, ftj: false, where: ['Post office o Postal ID capture station', 'Post office or Postal ID capture station'], extra: ['₱650 kung rush. Kasama na ang buwis at delivery.', '₱650 for rush. Tax and delivery are included.'], src: 'phlpost' },
      { id: 'philid', tl: 'National ID (PhilID)', en: 'National ID (PhilID)', fee: 0, ftj: false, where: ['PhilSys registration center', 'PhilSys registration center'], extra: ['Libre ang unang pagkuha. May bayad lang kung papalitan dahil nawala o nasira.', 'Free the first time. You pay only to replace a lost or damaged card.'], src: 'philsys' },
      { id: 'tin', tl: 'TIN (Tax Identification Number)', en: 'TIN (Tax Identification Number)', fee: 0, ftj: true, where: ['BIR ORUS (orus.bir.gov.ph) o RDO', 'BIR ORUS (orus.bir.gov.ph) or your RDO'], extra: ['Libre ang TIN at ang Digital TIN ID; hindi ito ibinebenta.', 'The TIN and the Digital TIN ID are free and never for sale.'], src: 'bir' },
      { id: 'voter', tl: "Voter's certification", en: "Voter's certification", fee: 0, ftj: false, where: ['Office of the Election Officer (COMELEC)', 'Office of the Election Officer (COMELEC)'], extra: ['Libre ayon sa COMELEC (Nobyembre 2026).', 'Free, according to COMELEC (November 2026).'], src: 'comelec' }
    ]
  };
  D.total = function (ids, ftj) {
    var sum = 0, unknown = 0;
    D.docs.forEach(function (d) { if (ids.indexOf(d.id) < 0) return; if (ftj && d.ftj) return; if (d.fee == null) unknown++; else sum += d.fee; });
    return { sum: sum, unknown: unknown };
  };
  if (typeof document === 'undefined') return;
  var $ = function (id) { return document.getElementById(id); };
  var peso = function (v) { return v === 0 ? P.t('Libre', 'Free') : '₱' + Number(v).toLocaleString('en-PH'); };

  function render() {
    var t = P.t, en = P.lang === 'en', ftj = $('d-ftj').checked, list = $('d-list');
    var picked = [].slice.call(list.querySelectorAll('input:checked')).map(function (c) { return c.value; });
    list.innerHTML = D.docs.map(function (d) {
      var free = ftj && d.ftj, fee = free ? 0 : d.fee;
      return '<label class="doc"><input type="checkbox" value="' + d.id + '"' + (picked.indexOf(d.id) >= 0 ? ' checked' : '') + '><span class="dn"><b>' + (en ? d.en : d.tl) + '</b>' +
        '<span class="muted">' + (en ? d.where[1] : d.where[0]) + '</span>' + (d.extra && !free ? '<span class="tiny">' + (en ? d.extra[1] : d.extra[0]) + '</span>' : '') +
        (free ? '<span class="tiny okf">' + t('Libre para sa first-time jobseeker na may barangay certification (RA 11261).', 'Free for a first-time jobseeker with a barangay certification (RA 11261).') + '</span>' : '') +
        '</span><span class="df">' + (fee == null ? t('Iba-iba', 'Varies') : peso(fee)) + '</span></label>';
    }).join('');
    var tot = D.total(picked, ftj), box = $('d-total');
    if (!picked.length) { box.innerHTML = t('Lagyan ng tsek ang mga papeles na kailangan mo para makita ang kabuuan.', 'Tick the documents you need to see the total.'); return; }
    box.innerHTML = t('Kabuuang opisyal na bayad: ', 'Total official fees: ') + '<b>₱' + tot.sum.toLocaleString('en-PH') + '</b>' +
      (tot.unknown ? ' + ' + t('barangay fee', 'barangay fee') : '') + ' <span class="muted">' + t('(bukod sa pamasahe, photocopy at e-payment fee)', '(not counting fare, photocopies and e-payment fees)') + '</span>';
  }
  function init() {
    if (!$('d-form')) return;
    $('d-form').addEventListener('change', render);
    document.addEventListener('presyo:lang', render); render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
