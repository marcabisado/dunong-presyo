/* ₱20 na Bigas — who can buy, what to bring, and how much it saves. Made by Dunong (https://dunong.org).
   Based on Department of Agriculture announcements on "Benteng Bigas, Meron Na!" (see the sources on the page). */
(function () {
  var P = window.Py || { t: function (a) { return a; } };
  var B = window.BigasCalc = {};
  B.save = function (kilos, price) { if (!(kilos > 0 && price > 20)) return null; var m = kilos * (price - 20); return { month: m, year: m * 12, spend20: kilos * 20, spendNow: kilos * price }; };
  if (typeof document === 'undefined') return;
  var $ = function (id) { return document.getElementById(id); };
  var peso = function (v) { return '₱' + Math.round(v).toLocaleString('en-PH'); };

  function renderElig() {
    var t = P.t, picked = [].slice.call(document.querySelectorAll('#b-sectors input:checked')), box = $('b-elig');
    var none = $('b-none').checked;
    if (!picked.length && !none) { box.innerHTML = '<p class="muted">' + t('Piliin kung alin ang tugma sa iyo.', 'Pick the ones that fit you.') + '</p>'; return; }
    if (!picked.length) {
      box.innerHTML = '<div class="call info"><span class="i">ℹ️</span><div><b>' + t('Baka hindi ka pa kasama sa ₱20 na bigas.', 'You may not be covered by the ₱20 rice yet.') + '</b><p>' +
        t('Puwede ka pa ring bumili ng mas murang bigas sa KADIWA sa ilalim ng Rice-for-All, na bukas sa lahat. Patuloy ding nagdadagdag ang DA ng sektor, kaya magtanong sa pinakamalapit na outlet.', 'You can still buy cheaper rice at KADIWA under Rice-for-All, which is open to everyone. The DA keeps adding sectors, so ask at the nearest outlet.') +
        ' <a href="' + t('/guides/tipid-sa-bigas/', '/en/guides/saving-on-rice/') + '">' + t('Iba pang paraan ›', 'Other ways ›') + '</a></p></div></div>';
      return;
    }
    box.innerHTML = '<div class="call safe"><span class="i">✅</span><div><b>' + t('Kasama ang sektor mo sa listahan ng DA.', 'Your sector is on the DA\'s list.') + '</b>' +
      '<ol class="bsteps"><li>' + t('Magdala ng <b>valid ID</b> na nagpapakita ng sektor mo (halimbawa Senior Citizen ID, PWD ID, Solo Parent ID, 4Ps ID, RSBSA o FishR ID).', 'Bring a <b>valid ID</b> that shows your sector (for example a Senior Citizen ID, PWD ID, Solo Parent ID, 4Ps ID, RSBSA or FishR ID).') + '</li>' +
      '<li>' + t('Magpa-register sa isang ₱20 outlet. Bibigyan ka ng <b>QR code</b> na gagamitin sa pagbili.', 'Register at a ₱20 outlet. You will get a <b>QR code</b> to use when buying.') + '</li>' +
      '<li>' + t('Kung naka-register ka na, tingnan ang status at i-download ang QR mo sa <a href="https://p20.da.gov.ph/" target="_blank" rel="noopener">P20 Benefinder</a> ng DA.', 'If you are already registered, check your status and get your QR at the DA\'s <a href="https://p20.da.gov.ph/" target="_blank" rel="noopener">P20 Benefinder</a>.') + '</li>' +
      '<li>' + t('Simula Disyembre 2026, puwede nang bilhin nang minsanan ang buong buwanang allocation (hanggang 30 kilo). Magsama ng kasama para sa pagbuhat.', 'Since December 2026 you can buy your whole monthly allocation at once (up to 30 kilos). Bring someone to help carry it.') + '</li></ol></div></div>';
  }
  function renderSave() {
    var t = P.t, k = parseFloat($('b-kilo').value), pr = parseFloat($('b-price').value), r = B.save(k, pr), box = $('b-save');
    if (!r) { box.innerHTML = '<p class="muted">' + t('Ilagay ang kilo kada buwan at ang presyo ng bigas na binibili mo ngayon (higit ₱20).', 'Enter kilos a month and the price you pay for rice now (above ₱20).') + '</p>'; return; }
    box.innerHTML = '<div class="big">' + t('Matitipid mo ang mga ', 'You save about ') + '<b>' + peso(r.month) + '</b> ' + t('kada buwan', 'a month') + ', ' + t('o mga ', 'or about ') + '<b>' + peso(r.year) + '</b> ' + t('sa isang taon.', 'a year.') + '</div>' +
      '<p class="muted">' + t('Ngayon: ', 'Now: ') + peso(r.spendNow) + ' · ' + t('Sa ₱20 na bigas: ', 'With ₱20 rice: ') + peso(r.spend20) + '</p>';
  }
  function init() {
    if (!$('b-form')) return;
    $('b-form').addEventListener('change', function (e) {
      if (e.target.id === 'b-none' && e.target.checked) document.querySelectorAll('#b-sectors input').forEach(function (c) { c.checked = false; });
      if (e.target.closest('#b-sectors') && e.target.checked) $('b-none').checked = false;
      renderElig();
    });
    $('b-calc').addEventListener('input', renderSave);
    $('b-calc').addEventListener('submit', function (e) { e.preventDefault(); renderSave(); });
    document.addEventListener('presyo:lang', function () { renderElig(); renderSave(); });
    renderElig(); renderSave();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
