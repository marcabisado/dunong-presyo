/* Krudo: each brand's own fuel names. Made by Dunong (https://dunong.org).
   Reports are still saved by grade (the keys in Py.FUELS: Diesel, RON 91, RON 95, RON 97, RON 100, Diesel Plus, Kerosene),
   so DOE ranges, older reports and the ranking across brands keep working. This list only gives each grade the name
   that the brand puts on its price board. Brand names are plain text; no logos.
   Checked on the brands' own websites, December 17, 2026:
     Petron    https://www.petron.com/product_category/automotive-fuels
     Shell     https://pilipinas.shell.com.ph/about-us/retail-products.html
     Caltex    https://www.caltex.com/ph/products/fuels
     Phoenix   https://www.phoenixfuels.ph/fuel-products/
     Seaoil    https://www.seaoil.com.ph/seaoil-fuels/extreme-97 (and the other Extreme pages)
     Cleanfuel https://www.cleanfuel.ph/products/
     PTT       https://www.pttphilippines.com/fuels
     Flying V  https://flyingv.com.ph/?p=11 (names only in the page's pictures; partly checked)
   Not checked, so they keep the plain grade names: Unioil (its fuels page names no products), Total (its Philippine
   site would not load) and Jetti (no website found). None of the brand sites lists kerosene.
   To add or fix a brand: put the grade key on the left and the name on its price board on the right. */
(function () {
  var P = window.Py;
  P.BRANDS = {
    Petron:   { checked: true, fuels: [['RON 91', 'Xtra Advance'], ['RON 95', 'XCS'], ['RON 100', 'Blaze 100'], ['Diesel', 'Diesel Max'], ['Diesel Plus', 'Turbo Diesel']] },
    Shell:    { checked: true, fuels: [['RON 91', 'FuelSave Gasoline'], ['RON 95', 'V-Power Gasoline'], ['RON 97', 'V-Power Racing'], ['Diesel', 'FuelSave Diesel'], ['Diesel Plus', 'V-Power Diesel']] },
    Caltex:   { checked: true, fuels: [['RON 91', 'Silver 91'], ['RON 95', 'Platinum 95'], ['Diesel', 'Diesel with Techron D'], ['Diesel Plus', 'Power Diesel with Techron D']] },
    Phoenix:  { checked: true, fuels: [['RON 91', 'Super Regular 91'], ['RON 95', 'Premium 95'], ['RON 97', 'Premium 98', 'RON 98'], ['Diesel', 'Biodiesel']] },
    Seaoil:   { checked: true, fuels: [['RON 91', 'Extreme 91'], ['RON 95', 'Extreme 95'], ['RON 97', 'Extreme 97'], ['Diesel', 'Extreme Diesel']] },
    Cleanfuel:{ checked: true, fuels: [['RON 91', 'Clean 91'], ['RON 95', 'Premium 95'], ['RON 97', 'Race 97'], ['Diesel', 'High-performance Diesel']] },
    PTT:      { checked: true, fuels: [['RON 91', 'Eco+', 'RON 93'], ['RON 95', 'Power+'], ['Diesel', 'Save+'], ['Diesel Plus', 'Ultra+ Diesel']] },
    'Flying V': { checked: false, fuels: [['RON 91', 'Volt'], ['RON 95', 'Thunder'], ['Diesel', 'Decivel']] }
  };
  /* plain grades for brands without a checked list and for independent stations */
  var PLAIN = ['Diesel', 'RON 91', 'RON 95', 'RON 97', 'Diesel Plus'];

  function brandOf(b) { return P.BRANDS[b] || null; }
  /* the brand's name for a grade, or '' when the brand has none */
  P.productName = function (brand, grade) {
    var b = brandOf(brand); if (!b) return '';
    for (var i = 0; i < b.fuels.length; i++) if (b.fuels[i][0] === grade) return b.fuels[i][1];
    return '';
  };
  /* label for a station's fuel: "XCS" for Petron's RON 95, "Gasolina 95" where the brand has no name for it */
  P.fuelLabel = function (brand, grade) { return P.productName(brand, grade) || P.fuelName(grade); };
  /* a station's fuels, in board order: [{grade, name, plain, note}] */
  P.stationFuels = function (s, withReported) {
    var b = brandOf(s && s.brand), out = [], seen = {};
    (b ? b.fuels.map(function (f) { return f; }) : PLAIN.map(function (g) { return [g, '']; })).forEach(function (f) {
      seen[f[0]] = 1; out.push({ grade: f[0], name: f[1] || P.fuelName(f[0]), plain: P.fuelName(f[0]), note: f[2] || '', product: !!f[1] });
    });
    /* a report for a grade that isn't on the brand's list (an older report, or a fuel we missed) still shows */
    if (withReported && s && s.p) P.FUELS.forEach(function (f) { if (!seen[f[0]] && s.p[f[0]]) out.push({ grade: f[0], name: f[1], plain: f[1], note: '', product: false }); });
    return out;
  };
  /* which brands call a grade what, for the line under the fuel buttons */
  P.gradeNames = function (grade) {
    var out = [];
    Object.keys(P.BRANDS).forEach(function (b) { var n = P.productName(b, grade); if (n) out.push(n + ' (' + b + ')'); });
    return out;
  };
})();
