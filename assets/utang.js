/* Utang Check — compares a small loan with the SEC ceilings (SEC MC No. 14, s. 2025, in force from April 1, 2026).
   Made by Dunong (https://dunong.org). Everything is worked out on this phone; nothing is sent anywhere. */
(function () {
  var P = window.Py || { t: function (a) { return a; }, esc: function (s) { return s; } };
  var U = window.UtangCalc = {};
  var CAP = { nir: 6, eir: 12, penalty: 5, totalCost: 100, maxAmount: 10000, maxMonths: 4, start: '2026-04-01' };
  U.CAP = CAP;
  var DAYS_PER_MONTH = 30;

  /* Monthly rate r that makes the payments worth exactly what you received (like an internal rate of return). */
  U.irrMonthly = function (received, payments) {
    function npv(r) { var s = -received; payments.forEach(function (p) { s += p.amt / Math.pow(1 + r, p.days / DAYS_PER_MONTH); }); return s; }
    var lo = -0.99, hi = 50;
    if (npv(lo) * npv(hi) > 0) return null;
    for (var i = 0; i < 200; i++) { var mid = (lo + hi) / 2; if (npv(lo) * npv(mid) <= 0) hi = mid; else lo = mid; }
    return (lo + hi) / 2;
  };

  U.compute = function (x) {
    var unit = { d: 1, w: 7, m: DAYS_PER_MONTH }[x.unit] || 1;
    var days = x.term * unit;
    var principal = x.principal, received = x.received > 0 ? x.received : x.principal, total = x.total;
    var n = x.pay === 'inst' ? Math.max(1, Math.round(x.count || 1)) : 1;
    var payments = [];
    for (var k = 1; k <= n; k++) payments.push({ days: days * k / n, amt: total / n });
    var months = days / DAYS_PER_MONTH;
    var cost = total - received;                          // all interest and fees, including amounts taken out at the start
    var simple = months > 0 ? cost / received / months * 100 : null;   // flat monthly rate on what you received
    var irr = U.irrMonthly(received, payments);
    var eir = irr == null ? null : irr * 100;
    var covered = x.type === 'lc' && principal <= CAP.maxAmount && months <= CAP.maxMonths + 1e-9 && (!x.date || x.date >= CAP.start);
    var r = { days: days, months: months, received: received, cost: cost, simple: simple, eir: eir, per100: received > 0 ? total / received * 100 : null,
      costPct: principal > 0 ? cost / principal * 100 : null, covered: covered, checks: [] };
    if (covered) {
      var over = function (v, cap) { return v != null && v > cap + 1e-9; };
      r.checks.push({ k: 'eir', cap: CAP.eir, v: eir, simple: simple, over: over(eir, CAP.eir) && over(simple, CAP.eir), edge: over(eir, CAP.eir) !== over(simple, CAP.eir) });
      r.checks.push({ k: 'total', cap: CAP.totalCost, v: r.costPct, over: over(r.costPct, CAP.totalCost) });
      if (x.nir > 0) r.checks.push({ k: 'nir', cap: CAP.nir, v: x.nir, over: over(x.nir, CAP.nir) });
      if (x.penalty > 0) r.checks.push({ k: 'pen', cap: CAP.penalty, v: x.penalty, over: over(x.penalty, CAP.penalty) });
      r.anyOver = r.checks.some(function (c) { return c.over; });
      r.anyEdge = !r.anyOver && r.checks.some(function (c) { return c.edge; });
    }
    return r;
  };

  if (typeof document === 'undefined') return;
  var $ = function (id) { return document.getElementById(id); };
  var num = function (id) { var v = parseFloat(String($(id).value).replace(/[,₱\s]/g, '')); return isNaN(v) ? 0 : v; };
  var pct = function (v) { return v == null ? '–' : (Math.round(v * 100) / 100).toLocaleString('en-PH', { maximumFractionDigits: 2 }) + '%'; };
  var peso = function (v) { return '₱' + (Math.round(v * 100) / 100).toLocaleString('en-PH', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };

  function why(x, r) {
    var t = P.t, out = [];
    if (x.type !== 'lc') out.push(t('Ang ceiling ng SEC ay para lang sa <b>lending company, financing company at kanilang online lending apps</b>.', 'The SEC ceilings cover only <b>lending companies, financing companies and their online lending apps</b>.'));
    if (x.principal > CAP.maxAmount) out.push(t('Lampas ₱10,000 ang inutang, kaya hindi ito sakop.', 'The loan is above ₱10,000, so it is not covered.'));
    if (r.months > CAP.maxMonths + 1e-9) out.push(t('Lampas 4 na buwan ang haba ng utang, kaya hindi ito sakop.', 'The loan runs longer than 4 months, so it is not covered.'));
    if (x.date && x.date < CAP.start) out.push(t('Ang ceiling ay para sa utang na ginawa, ni-renew o ni-restructure simula Abril 1, 2026.', 'The ceilings apply to loans made, renewed or restructured from April 1, 2026.'));
    return out;
  }

  function render() {
    var x = { type: $('u-type').value, date: $('u-date').value, principal: num('u-principal'), received: num('u-received'), total: num('u-total'),
      term: num('u-term'), unit: $('u-unit').value, pay: $('u-pay').value, count: num('u-count'), nir: num('u-nir'), penalty: num('u-pen') };
    $('u-count-row').hidden = x.pay !== 'inst';
    var box = $('u-out'), t = P.t;
    if (!(x.principal > 0 && x.total > 0 && x.term > 0)) { box.innerHTML = '<p class="muted">' + t('Ilagay ang halagang inutang, ang kabuuang babayaran at kung gaano katagal.', 'Enter the amount borrowed, the total you will pay back, and how long the loan runs.') + '</p>'; return; }
    if (x.received > x.principal) { box.innerHTML = '<p class="err">' + t('Mas malaki ang natanggap kaysa sa inutang. Pakitingnan ulit.', 'What you received is more than the amount borrowed. Please check again.') + '</p>'; return; }
    if (x.total < (x.received || x.principal)) { box.innerHTML = '<p class="err">' + t('Mas maliit ang babayaran kaysa sa natanggap. Pakitingnan ulit.', 'The total to pay back is less than what you received. Please check again.') + '</p>'; return; }
    var r = U.compute(x), h = [];
    h.push('<div class="big">' + t('Sa bawat ₱100 na natanggap mo, babayaran mo ang ', 'For every ₱100 you received, you pay back ') + '<b>' + peso(r.per100) + '</b>.</div>');
    h.push('<table class="kv"><tr><th>' + t('Kabuuang interest at fees', 'Total interest and fees') + '</th><td>' + peso(r.cost) + ' <span class="muted">(' + pct(r.costPct) + ' ' + t('ng inutang', 'of the loan') + ')</span></td></tr>');
    h.push('<tr><th>' + t('Effective interest kada buwan', 'Effective interest per month') + '</th><td><b>' + pct(r.eir) + '</b></td></tr>');
    h.push('<tr><th>' + t('Flat na rate kada buwan', 'Flat rate per month') + '</th><td>' + pct(r.simple) + '</td></tr>');
    h.push('<tr><th>' + t('Katumbas kada taon (flat)', 'Per year (flat)') + '</th><td>' + pct(r.simple * 12) + '</td></tr></table>');
    if (r.covered) {
      var names = { eir: t('Effective interest (kasama ang fees)', 'Effective interest (with fees)'), total: t('Kabuuang gastos ng utang', 'Total cost of the loan'), nir: t('Nakasulat na interest rate', 'Stated interest rate'), pen: t('Multa kapag late', 'Late penalty') };
      var unitTxt = { eir: t('kada buwan', 'a month'), total: t('ng inutang', 'of the loan'), nir: t('kada buwan', 'a month'), pen: t('kada buwan', 'a month') };
      h.push('<h3 class="sh">' + t('Ikumpara sa ceiling ng SEC', 'Compared with the SEC ceilings') + '</h3><ul class="chk">');
      r.checks.forEach(function (c) {
        var cls = c.over ? 'bad' : c.edge ? 'edge' : 'ok';
        var mark = c.over ? '✗' : c.edge ? '≈' : '✓';
        h.push('<li class="' + cls + '"><span>' + mark + '</span><div><b>' + names[c.k] + ': ' + pct(c.v) + '</b> · ' + t('limit', 'limit') + ' ' + c.cap + '% ' + unitTxt[c.k] +
          (c.edge ? '<br><small>' + t('Lampas sa isang paraan ng pagkuwenta, pasok sa isa. Itanong sa lender ang Disclosure Statement na may EIR.', 'Over by one way of counting and within the limit by the other. Ask the lender for the Disclosure Statement showing the EIR.') + '</small>' : '') + '</div></li>');
      });
      h.push('</ul>');
      if (r.anyOver) h.push('<div class="call must"><span class="i">⚠️</span><div><b>' + t('Mukhang lampas sa ceiling ng SEC.', 'This looks over the SEC ceiling.') + '</b><p>' + t('Huwag pumirma o mag-renew hangga\'t hindi malinaw. Hingin ang Disclosure Statement, i-screenshot ang lahat, at puwede itong i-report sa SEC.', 'Don\'t sign or renew until it is clear. Ask for the Disclosure Statement, screenshot everything, and you can report it to the SEC.') + ' <a href="' + t('/guides/legit-ba-ang-lending-app/', '/en/guides/is-the-lending-app-legit/') + '">' + t('Paano mag-report ›', 'How to report ›') + '</a></p></div></div>');
      else if (r.anyEdge) h.push('<div class="call info"><span class="i">🔎</span><div><b>' + t('Malapit sa limit.', 'Close to the limit.') + '</b><p>' + t('Itanong ang eksaktong EIR sa Disclosure Statement ng lender.', 'Ask for the exact EIR in the lender\'s Disclosure Statement.') + '</p></div></div>');
      else h.push('<div class="call safe"><span class="i">✅</span><div><b>' + t('Pasok sa ceiling ng SEC sa mga numerong inilagay mo.', 'Within the SEC ceilings for the numbers you entered.') + '</b><p>' + t('Tingnan pa rin kung rehistrado ang lender sa SEC bago mangutang.', 'Still check that the lender is registered with the SEC before you borrow.') + '</p></div></div>');
    } else {
      var w = why(x, r);
      h.push('<div class="call info"><span class="i">ℹ️</span><div><b>' + t('Hindi sakop ng ceiling ng SEC ang utang na ito.', 'This loan is not covered by the SEC ceilings.') + '</b><p>' + w.join(' ') + '</p>' +
        (x.type === 'card' ? '<p>' + t('Para sa credit card, may sariling limit ang BSP: 3% kada buwan sa interest.', 'Credit cards have their own BSP limit: 3% a month in interest.') + '</p>' : '') +
        '<p>' + t('Magagamit mo pa rin ang mga numero sa itaas para ikumpara ang mga alok bago mangutang.', 'You can still use the numbers above to compare offers before you borrow.') + '</p></div></div>');
    }
    box.innerHTML = h.join('');
  }

  function init() {
    if (!$('u-form')) return;
    var d = $('u-date'); if (!d.value) d.value = new Date().toISOString().slice(0, 10);
    $('u-form').addEventListener('input', render);
    $('u-form').addEventListener('change', render);
    $('u-form').addEventListener('submit', function (e) { e.preventDefault(); render(); });
    document.addEventListener('presyo:lang', render);
    render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
