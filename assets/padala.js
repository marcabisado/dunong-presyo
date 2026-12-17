/* Padala Check — compares published domestic padala fees. Made by Dunong (https://dunong.org).
   Fee tables are copied from each company's own page on the date in "checked". Promos, Suki/member discounts,
   island or far-flung charges and agent outlets can differ: the company's counter and app have the final amount. */
(function () {
  var P = window.Py || { t: function (a) { return a; } };
  var D = window.PadalaData = {
    checked: '2026-12-17',
    providers: [
      { id: 'cebuana', name: 'Cebuana Lhuillier Pera Padala', kind: 'cash', max: 50000, url: 'https://cebuanalhuillier.com/money-transfer/',
        tiers: [[100, 1], [200, 2], [300, 3], [400, 4], [500, 5], [600, 6], [700, 7], [800, 8], [900, 9], [1000, 10], [1500, 15], [2000, 20], [2500, 25], [3000, 30], [3500, 35], [4000, 40], [5000, 50], [6000, 60], [7000, 70], [8000, 80], [9500, 95], [10000, 100], [14000, 140], [15000, 150], [20000, 200], [30000, 300], [40000, 400], [50000, 500]] },
      { id: 'palawan', name: 'Palawan Express Pera Padala', kind: 'cash', max: 50000, url: 'https://palawanpawnshop.com/pera-padala',
        note: ['Nationwide na rate, bago ang Suki Card discount. Mas mataas sa ilang isla.', 'Nationwide rate, before the Suki Card discount. Higher on some islands.'],
        tiers: [[100, 2], [300, 3], [500, 8], [700, 10], [900, 12], [1000, 15], [1500, 20], [2000, 30], [2500, 40], [3000, 50], [3500, 60], [4000, 70], [5000, 90], [7000, 115], [9500, 125], [10000, 140], [14000, 210], [15000, 220], [20000, 250], [30000, 290], [40000, 320], [50000, 345]] },
      { id: 'lbc', name: 'LBC Instant Peso Padala', kind: 'cash', max: 15000, url: 'https://www.lbcexpress.com/money-remittance',
        tiers: [[100, 3], [200, 6], [300, 9], [400, 12], [500, 15], [600, 18], [700, 21], [800, 24], [900, 27], [1000, 30], [1500, 45], [2000, 60], [2500, 75], [3000, 90], [4000, 120], [15000, 125]] },
      { id: 'wu', name: 'Western Union (padala sa loob ng Pilipinas, sa agent)', nameEn: 'Western Union (within the Philippines, at an agent)', kind: 'cash', max: null, url: 'https://www.westernunion.com/ph/en/sulit-padala-domestic-transfer.html',
        tiers: [[5000, 5], [7000, 115], [10000, 125], [15000, 540], [50000, 595]], over: 0.02 },
      { id: 'gcash', name: 'GCash Express Send (GCash papuntang GCash)', nameEn: 'GCash Express Send (GCash to GCash)', kind: 'wallet', max: null, url: 'https://gcash.com/terms-and-conditions/fees',
        note: ['Libre, pero kailangang may GCash ang tatanggap at may laman ang GCash mo. May bayad ang cash in at cash out sa ilang paraan.', 'Free, but the receiver needs GCash and your GCash needs the money. Some ways to cash in and cash out cost extra.'], flat: 0 },
      { id: 'instapay', name: 'GCash o Maya papuntang bangko o ibang e-wallet (InstaPay)', nameEn: 'GCash or Maya to a bank or another e-wallet (InstaPay)', kind: 'wallet', max: 50000, url: 'https://help.gcash.com/hc/articles/360017566414-Transfer-money-to-a-bank-digital-wallet-with-GCash',
        note: ['₱10 kada transfer mula Hulyo 2026. May ilang bangko na libre na ang InstaPay sa sarili nilang app.', '₱10 per transfer since July 2026. Some banks now make InstaPay free in their own app.'], flat: 10 }
    ]
  };

  D.fee = function (p, amt) {
    if (!(amt > 0)) return null;
    if (p.max && amt > p.max) return null;
    if (p.flat != null) return p.flat;
    for (var i = 0; i < p.tiers.length; i++) if (amt <= p.tiers[i][0]) return p.tiers[i][1];
    return p.over ? Math.round(amt * p.over * 100) / 100 : null;
  };
  /* cheapest way to send one amount as 2 to 5 sends with the same company: any two parts in steps of ₱100,
     or 3 to 5 equal parts. Shown only when it saves at least ₱20 and 10% of the fee. */
  D.bestSplit = function (p, amt) {
    var one = D.fee(p, amt), best = null;
    if (one == null || p.flat != null) return null;
    function tryParts(parts) {
      var f = 0;
      for (var i = 0; i < parts.length; i++) { var x = D.fee(p, parts[i]); if (x == null) return; f += x; }
      f = Math.round(f * 100) / 100;
      if (!best || f < best.fee || (f === best.fee && parts.length < best.parts.length)) best = { fee: f, parts: parts };
    }
    for (var a = 100; a <= amt - 100; a += 100) tryParts([a, Math.round((amt - a) * 100) / 100]);
    for (var k = 3; k <= 5; k++) {
      var each = Math.floor(amt / k / 100) * 100; if (each < 100) break;
      var parts = []; for (var j = 0; j < k - 1; j++) parts.push(each); parts.push(Math.round((amt - each * (k - 1)) * 100) / 100);
      tryParts(parts);
    }
    return best && one - best.fee >= 20 && one - best.fee >= one * 0.1 ? best : null;
  };

  if (typeof document === 'undefined') return;
  var $ = function (id) { return document.getElementById(id); };
  var peso = function (v) { return '₱' + Number(v).toLocaleString('en-PH', { minimumFractionDigits: v % 1 ? 2 : 0, maximumFractionDigits: 2 }); };

  function render() {
    var t = P.t, amt = parseFloat(String($('p-amt').value).replace(/[,₱\s]/g, '')), kind = $('p-kind').value, box = $('p-out');
    if (!(amt > 0)) { box.innerHTML = '<p class="muted">' + t('Ilagay kung magkano ang ipapadala.', 'Enter how much you are sending.') + '</p>'; return; }
    amt = Math.round(amt * 100) / 100;
    var rows = D.providers.filter(function (p) { return kind === 'all' || p.kind === kind; }).map(function (p) { return { p: p, fee: D.fee(p, amt) }; });
    var ok = rows.filter(function (r) { return r.fee != null; }).sort(function (a, b) { return a.fee - b.fee; });
    var no = rows.filter(function (r) { return r.fee == null; });
    var h = ['<ol class="pick">'];
    ok.forEach(function (r, i) {
      var p = r.p, nm = P.lang === 'en' && p.nameEn ? p.nameEn : p.name, split = D.bestSplit(p, amt);
      h.push('<li' + (i === 0 ? ' class="best"' : '') + '><div class="rk">' + (i + 1) + '</div><div class="bd"><b>' + nm + '</b>' +
        '<div class="fee">' + peso(r.fee) + ' <span class="muted">' + t('bayad', 'fee') + (r.fee > 0 ? ' · ' + (Math.round(r.fee / amt * 10000) / 100) + '%' : '') + '</span></div>' +
        '<div class="muted">' + t('Dalhin o ihanda', 'Bring or have ready') + ': ' + peso(amt + r.fee) + '</div>' +
        (p.note ? '<div class="tiny">' + t(p.note[0], p.note[1]) + '</div>' : '') +
        (split ? '<div class="tip">💡 ' + t('Kung hahatiin sa ' + split.parts.length + ' na padala (', 'Split into ' + split.parts.length + ' sends (') + split.parts.map(peso).join(' + ') + '), ' + t('ang kabuuang bayad ay ', 'the total fee is ') + '<b>' + peso(split.fee) + '</b>. ' + t('Tipid na ', 'You save ') + peso(r.fee - split.fee) + t(', pero bawat padala ay kukunin nang hiwalay.', ', but each send is claimed separately.') + '</div>' : '') +
        '<a class="tiny" href="' + p.url + '" target="_blank" rel="noopener">' + t('Opisyal na rate table ›', 'Official rate table ›') + '</a></div></li>');
    });
    h.push('</ol>');
    if (no.length) h.push('<p class="tiny">' + t('Hindi kasya ang halagang ito sa isang padala sa: ', 'This amount is above the one-send limit for: ') + no.map(function (r) { return P.lang === 'en' && r.p.nameEn ? r.p.nameEn : r.p.name; }).join(', ') + '.</p>');
    box.innerHTML = h.join('');
  }
  function init() {
    if (!$('p-form')) return;
    $('p-form').addEventListener('input', render); $('p-form').addEventListener('change', render);
    $('p-form').addEventListener('submit', function (e) { e.preventDefault(); render(); });
    document.addEventListener('presyo:lang', render); render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
