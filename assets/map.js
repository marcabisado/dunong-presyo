/* Krudo map: every station as a pin with its latest price, on OpenStreetMap, with an optional satellite view.
   Made by Dunong (https://dunong.org). Uses Leaflet (assets/leaflet/, BSD-2-Clause).
   Street map: OpenStreetMap's own tiles (free, credit shown on the map, see operations.osmfoundation.org/policies/tiles/).
   Satellite: Esri World Imagery through the ArcGIS static basemap tiles service. It needs an API key from an
   ArcGIS Location Platform account (window.PRESYO.esriKey). Without a key the Satellite button is not shown. */
(function () {
  var P = window.Py, C = window.PRESYO || {};
  var OSM_URL = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
  var OSM_CREDIT = '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors';
  var ESRI_BASE = 'https://static-map-tiles-api.arcgis.com/arcgis/rest/services/static-basemap-tiles-service/v1/';
  var ESRI_CREDIT = 'Powered by <a href="https://www.esri.com/" target="_blank" rel="noopener">Esri</a> | Esri, Maxar, Earthstar Geographics, TomTom, Garmin, GIS User Community';
  var LO_ZOOM = 14; /* below this the pins shrink to dots so the prices don't pile up */

  function init(box, opt) {
    if (!window.L || !box) return null;
    var L = window.L, el = box.querySelector('.kmap-map');
    var map = L.map(el, { center: [14.48, 121.01], zoom: 13, minZoom: 10, maxZoom: 19, scrollWheelZoom: false, zoomControl: true });
    map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
    var street = L.tileLayer(OSM_URL, { maxZoom: 19, attribution: OSM_CREDIT }).addTo(map);
    var sat = null, satKey = (C.esriKey || '').trim();
    if (satKey) {
      var q = '?token=' + encodeURIComponent(satKey);
      /* the service uses 512px tiles, one zoom level below the usual 256px scheme */
      sat = L.layerGroup([
        L.tileLayer(ESRI_BASE + 'arcgis/imagery/static/tile/{z}/{y}/{x}' + q, { tileSize: 512, zoomOffset: -1, maxNativeZoom: 19, maxZoom: 19, attribution: ESRI_CREDIT }),
        L.tileLayer(ESRI_BASE + 'arcgis/imagery/labels/static/tile/{z}/{y}/{x}' + q, { tileSize: 512, zoomOffset: -1, maxNativeZoom: 19, maxZoom: 19 })
      ]);
    }
    var mode = 'street';

    /* map / satellite switch and "Nasaan ako" ("Where am I"), drawn on the map like other map apps */
    var Ctl = L.Control.extend({
      options: { position: 'topright' },
      onAdd: function () {
        var d = L.DomUtil.create('div', 'kmap-ctl');
        d.innerHTML = (sat ? '<div class="kmap-seg" role="group"><button type="button" data-layer="street" aria-pressed="true"></button><button type="button" data-layer="sat" aria-pressed="false">Satellite</button></div>' : '') +
          '<button type="button" class="kmap-me" data-me></button>';
        L.DomEvent.disableClickPropagation(d); L.DomEvent.disableScrollPropagation(d);
        return d;
      }
    });
    var ctl = new Ctl(); map.addControl(ctl);
    var ctlEl = ctl.getContainer();
    /* the buttons' words follow the page's language */
    function ctlText() {
      var seg = ctlEl.querySelector('.kmap-seg'), st = ctlEl.querySelector('[data-layer="street"]'), me = ctlEl.querySelector('[data-me]');
      if (seg) seg.setAttribute('aria-label', P.t('Klase ng mapa', 'Map type'));
      if (st) st.textContent = P.t('Mapa', 'Map');
      me.textContent = P.t('📍 Nasaan ako', '📍 Where am I');
      me.setAttribute('aria-label', P.t('Ipakita kung nasaan ako', 'Show where I am'));
    }
    ctlText();
    document.addEventListener('presyo:lang', ctlText);
    function setMode(m) {
      if (!sat || m === mode) return;
      mode = m; P.pref('maplayer', m);
      if (m === 'sat') { map.removeLayer(street); sat.addTo(map); } else { map.removeLayer(sat); street.addTo(map); }
      box.classList.toggle('sat', m === 'sat');
      ctlEl.querySelectorAll('[data-layer]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-layer') === m)); });
    }
    ctlEl.addEventListener('click', function (e) {
      var b = e.target.closest('[data-layer]'); if (b) { setMode(b.getAttribute('data-layer')); return; }
      if (e.target.closest('[data-me]')) locate();
    });
    if (sat && P.pref('maplayer') === 'sat') setMode('sat');

    /* the wheel zooms only after the map is tapped, so scrolling the page doesn't get stuck on it */
    map.on('click focus', function () { map.scrollWheelZoom.enable(); });
    el.addEventListener('mouseleave', function () { map.scrollWheelZoom.disable(); });
    function zoomClass() { el.classList.toggle('lo', map.getZoom() < LO_ZOOM); }
    map.on('zoomend', zoomClass); zoomClass();

    /* "Nasaan ako": the location stays on this phone, the map only centers on it */
    var me = null;
    function locate() {
      if (!navigator.geolocation) { P.toast(P.t('Walang location sa browser na ito.', 'This browser has no location.')); return; }
      var b = ctlEl.querySelector('[data-me]'); b.disabled = true;
      navigator.geolocation.getCurrentPosition(function (p) {
        b.disabled = false;
        var ll = [p.coords.latitude, p.coords.longitude];
        if (me) me.remove();
        me = L.layerGroup([
          L.circle(ll, { radius: Math.min(p.coords.accuracy || 50, 500), color: '#1d5aa6', weight: 1, fillOpacity: 0.12, interactive: false }),
          L.circleMarker(ll, { radius: 8, color: '#fff', weight: 3, fillColor: '#1d5aa6', fillOpacity: 1 }).bindTooltip(P.t('Nandito ka', 'You are here'))
        ]).addTo(map);
        map.setView(ll, Math.max(map.getZoom(), 15));
      }, function () { b.disabled = false; P.toast(P.t('Hindi makuha ang lokasyon. I-zoom at hanapin na lang sa mapa.', "Can't get your location. Zoom in and look for it on the map instead.")); }, { timeout: 10000, maximumAge: 120000 });
    }

    /* ---------- pins ---------- */
    var layer = L.layerGroup().addTo(map), marks = {}, fitted = '';

    /* middle of a station's estimated range, for its pin when it has no report */
    function mid(e) { return Math.round((e.lo + e.hi) / 2 * 100) / 100; }
    function pinHtml(it) {
      var e = it.est, label = it.r ? (it.r.est ? '≈ ' : '') + P.peso(it.r.price) : e && e.hi - e.lo <= 2 ? '≈ ' + P.peso(mid(e)) : P.esc(it.s.brand || 'Station');
      /* the color says how the price compares with this week's average (assets/app.js); the arrow says it for those who can't tell the colors apart */
      var c = it.cmp, arrow = c && c.tone === 'lo' ? '↓' : c && c.tone === 'hi' ? '↑' : '';
      return '<span class="kpin k-' + it.kind + (c ? ' t-' + c.tone : '') + '">' + (it.rank && it.rank <= 3 ? '<i>' + it.rank + '</i>' : '') + '<b>' + (arrow ? arrow + ' ' : '') + label + '</b></span>';
    }
    function popupHtml(it, fuel) {
      var s = it.s, rows = [];
      /* the station's own fuel names (Petron's XCS, Shell's V-Power Gasoline); grades without a report are left out */
      (P.stationFuels ? P.stationFuels(s, true).map(function (f) { return [f.grade, f.name]; }) : P.FUELS).forEach(function (f) {
        var r = s.p && s.p[f[0]]; if (!r) return;
        rows.push('<tr' + (f[0] === fuel ? ' class="on"' : '') + '><td>' + P.esc(f[1]) + '</td><td class="n">' + (r.est ? '≈ ' : '') + P.peso(r.price) + '</td><td class="t">' + P.esc(P.ago(r.at)) + (r.held ? P.t(' · hinihintay ang kumpirmasyon', ' · waiting for confirmation') : r.est ? P.t(' · tantiya', ' · estimate') : '') + '</td></tr>');
      });
      var note = '';
      if (it.kind === 'est' && it.r) note = '<p class="kpop-note">' + P.t('Tantiya: na-report na ' + P.peso(it.r.reported) + ', ' + P.esc(P.signed(it.r.adj)) + ' ayon sa anunsiyo ng oil companies ngayong linggo.', 'Estimate: reported at ' + P.peso(it.r.reported) + ', ' + P.esc(P.signed(it.r.adj)) + ' per the oil companies\' announcement this week.') + '</p>';
      if (it.kind === 'weak' && it.r) note = '<p class="kpop-note">' + (it.r.held ? P.t('Hinihintay pa ang kumpirmasyon ng presyong ito.', 'This price is still waiting for confirmation.') : it.old ? P.t('Luma na ang report na ito.', 'This report is old.') : P.t('Na-report ito bago ang price change noong Martes.', 'This was reported before Tuesday\'s price change.')) + '</p>';
      var e = it.est, doe = e && e.adj ? '<p class="kpop-doe">' + P.t('Tantiya ngayong linggo, ', 'Estimate this week, ') + P.esc(P.fuelName(fuel)) + ': ' + P.range([e.lo, e.hi]) + ' (DOE ' + P.esc(s.brand) + P.t(' noong ', ', ') + P.esc(e.label) + ', ' + P.esc(P.signed(e.adj)) + P.t(' mula noon)', ' since then)') + '</p>'
        : it.doe ? '<p class="kpop-doe">DOE ' + P.esc(s.brand) + ', ' + P.esc(P.fuelName(fuel)) + ': ' + P.range(it.doe) + (e ? ' (' + P.esc(e.label) + ')' : '') + '</p>' : '';
      var c = it.cmp, avg = '';
      if (c) {
        var amt = P.peso(Math.abs(c.d)), base = P.peso(c.avg), est = it.kind === 'est' || it.kind === 'none';
        avg = '<p class="kpop-avg t-' + c.tone + '">' + (est ? '≈ ' : '') + (c.tone === 'lo' ? P.t(amt + ' mas mura sa average (' + base + ')', amt + ' below the average (' + base + ')')
          : c.tone === 'hi' ? P.t(amt + ' mas mahal sa average (' + base + ')', amt + ' above the average (' + base + ')') : P.t('Malapit sa average (' + base + ')', 'Near the average (' + base + ')')) + '</p>';
      }
      var dir = 'https://www.google.com/maps/dir/?api=1&destination=' + s.lat + ',' + s.lng;
      return '<div class="kpop"><div class="kpop-nm">' + P.stationHead(s) + '</div>' + (P.stationParts(s).more.length ? '<div class="kpop-st">' + P.esc(P.stationParts(s).more.join(' · ')) + '</div>' : '') +
        (rows.length ? '<table class="kpop-t">' + rows.join('') + '</table>' : '<p class="kpop-none">' + P.t('Wala pang report sa station na ito.', 'No report for this station yet.') + '</p>') + avg + note + doe +
        (opt.canReport ? '<div class="kpop-acts"><button class="btn sm" type="button" data-rep="' + P.esc(s.id) + '">' + P.t('I-report', 'Report') + '</button>' : '<div class="kpop-acts">') +
        '<button class="btn sm line" type="button" data-pb="' + P.esc(s.id) + '">Price board</button><a class="btn sm line" href="' + P.esc(dir) + '" target="_blank" rel="noopener">' + P.t('Daan papunta', 'Directions') + '</a></div></div>';
    }

    /* ---------- the station's price card ----------
       Wide screens: a pop-up over the pin. Phones: a short card along the bottom of the map (at most about half of it,
       scrolls inside when long), and the map moves so the tapped station stays in sight above it.
       Closes with ×, a tap on the map, or Esc. */
    var PHONE = window.matchMedia ? window.matchMedia('(max-width: 640px)') : { matches: false };
    var pop = L.popup({ maxWidth: 300, minWidth: 220, offset: [0, -30], autoPanPaddingTopLeft: [16, 64], autoPanPaddingBottomRight: [16, 16] });
    var cur = null;
    var stage = el.parentNode.classList.contains('kmap-stage') ? el.parentNode : el;
    var sheet = L.DomUtil.create('div', 'kmap-sheet', stage === el ? box : stage);
    sheet.hidden = true; sheet.tabIndex = -1; sheet.setAttribute('role', 'dialog');
    sheet.innerHTML = '<button type="button" class="kmap-sheet-x" data-sheet-x>×</button><div class="kmap-sheet-in"></div>';
    var sheetBody = sheet.querySelector('.kmap-sheet-in'), sheetX = sheet.querySelector('[data-sheet-x]');
    function sheetText() {
      sheetX.setAttribute('aria-label', P.t('Isara', 'Close'));
      sheet.setAttribute('aria-label', P.t('Presyo sa station', 'Station prices'));
    }
    sheetText();
    document.addEventListener('presyo:lang', sheetText);
    function sheetOn() { return !sheet.hidden; }
    /* the station whose card is open gets a dark ring and comes to the front, so it is easy to find on the map */
    function mark(on) { if (cur && cur._icon) cur._icon.classList.toggle('ksel', on); }
    function show(m) {
      if (!m || !m.khtml) return;
      mark(false);
      cur = m; mark(true);
      if (PHONE.matches) {
        if (map.hasLayer(pop)) map.closePopup(pop);
        sheetBody.innerHTML = m.khtml;
        sheet.hidden = false; stage.classList.add('sheet-on');
        sheetBody.scrollTop = 0;
        keepInView(m);
        if (document.activeElement && m._icon && document.activeElement === m._icon) sheet.focus({ preventScroll: true });
      } else {
        hideSheet();
        pop.setLatLng(m.getLatLng()).setContent(m.khtml).openOn(map);
      }
    }
    /* move the map only when the station would sit under the card or off the edge */
    function keepInView(m) {
      if (!m || !sheetOn()) return;
      var size = map.getSize(), free = size.y - sheet.offsetHeight, p = map.latLngToContainerPoint(m.getLatLng());
      /* the pin's price label sits about 30 px above its point */
      var top = p.y - 34, ok = top >= 8 && p.y <= free - 8 && p.x >= 50 && p.x <= size.x - 50;
      if (ok) return;
      var want = L.point(size.x / 2, Math.max(free / 2 + 15, 44));
      map.panBy(p.subtract(want), { animate: true, duration: 0.3 });
    }
    function hideSheet() {
      if (!sheetOn()) return;
      var back = sheet.contains(document.activeElement) && cur && cur._icon;
      sheet.hidden = true; stage.classList.remove('sheet-on'); sheetBody.innerHTML = '';
      if (back) cur._icon.focus({ preventScroll: true });
    }
    function hide() { hideSheet(); if (map.hasLayer(pop)) map.closePopup(pop); mark(false); cur = null; }
    pop.on('remove', function () { if (!sheetOn()) { mark(false); cur = null; } });
    sheetX.addEventListener('click', hide);
    sheet.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.preventDefault(); hide(); } });
    map.on('click', function () { if (sheetOn()) hide(); });
    /* turning the phone or resizing the window across the line closes the card, so it never shows in the wrong form */
    if (PHONE.addEventListener) PHONE.addEventListener('change', hide);

    /* items: [{s, r, kind: 'top'|'ok'|'est'|'weak'|'none', rank, doe, old, cmp}] for the chosen fuel; est = older report moved by the week's announced change;
       cmp = {d, avg, tone: 'lo'|'mid'|'hi'} against this week's average, or null for prices that aren't compared */
    function update(items, fuel, cityKey) {
      opt.canReport = !!opt.reportOn();
      var seen = {};
      items.forEach(function (it) {
        var s = it.s; if (s.lat == null || s.lng == null) return;
        seen[s.id] = 1;
        var icon = L.divIcon({ className: 'kpin-wrap', html: pinHtml(it), iconSize: null, iconAnchor: [0, 0], popupAnchor: [0, -30] });
        var z = it.kind === 'top' ? 1000 - (it.rank || 0) : it.kind === 'ok' ? 500 : it.kind === 'est' ? 300 : it.kind === 'weak' ? 200 : 0;
        var title = P.stationText(s) + (it.r ? ', ' + P.fuelName(fuel) + ' ' + (it.r.est ? P.t('mga ', 'about ') : '') + P.peso(it.r.price) + (it.r.est ? P.t(' (tantiya)', ' (estimate)') : '') : P.t(', wala pang report', ', no report yet') + (it.est && it.est.hi - it.est.lo <= 2 ? P.t(', tantiya mga ', ', estimate about ') + P.peso(mid(it.est)) : ''));
        if (it.cmp) title += it.cmp.tone === 'lo' ? P.t(', mas mura sa average', ', below average') : it.cmp.tone === 'hi' ? P.t(', mas mahal sa average', ', above average') : P.t(', malapit sa average', ', near average');
        var m = marks[s.id];
        if (!m) {
          m = marks[s.id] = L.marker([s.lat, s.lng], { icon: icon, zIndexOffset: z, title: title, alt: title, keyboard: true, riseOnHover: true }).addTo(layer);
          m.kid = s.id;
          m.on('click', function () { show(this); });
        } else {
          m.setLatLng([s.lat, s.lng]); m.setIcon(icon); m.setZIndexOffset(z);
          if (m._icon) { m._icon.title = title; }
        }
        m.khtml = popupHtml(it, fuel);
      });
      Object.keys(marks).forEach(function (id) { if (!seen[id]) { if (cur === marks[id]) hide(); layer.removeLayer(marks[id]); delete marks[id]; } });
      /* new prices or another language: the open card is redrawn in place */
      mark(true);
      if (cur) { if (sheetOn()) sheetBody.innerHTML = cur.khtml; else if (map.hasLayer(pop)) pop.setContent(cur.khtml).setLatLng(cur.getLatLng()); }
      if (fitted !== cityKey) {
        var pts = items.filter(function (it) { return it.s.lat != null; }).map(function (it) { return [it.s.lat, it.s.lng]; });
        if (pts.length) { map.fitBounds(pts, { padding: [24, 24], maxZoom: 15 }); fitted = cityKey; }
      }
    }
    function focus(id) {
      var m = marks[id]; if (!m) return false;
      box.scrollIntoView({ behavior: 'smooth', block: 'start' });
      map.setView(m.getLatLng(), Math.max(map.getZoom(), 16));
      setTimeout(function () { show(m); }, 250);
      return true;
    }
    function resize() { map.invalidateSize(); if (sheetOn()) keepInView(cur); }
    return { update: update, focus: focus, resize: resize, map: map, setMode: setMode, hasSat: !!sat };
  }

  window.KrudoMap = { init: init };
})();
