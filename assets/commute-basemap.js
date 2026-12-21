/* Commute Mo street map: OpenFreeMap vector tiles (free, no key, made for apps and allows offline use within its limits),
   drawn by MapLibre GL inside the Leaflet maps of commute.js and commute-trip.js. Made by Dunong (https://dunong.org).
   MapLibre (about 1 MB) loads only when a map is first shown. Without WebGL, the map falls back to OpenStreetMap's raster tiles. */
(function () {
  var V = '/assets/maplibre/5.24.2/';
  var STYLE = 'https://tiles.openfreemap.org/styles/liberty';
  var ATTR = '<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> &copy; <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> Data from <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>';
  var loading = null;
  function add(tag, attrs) {
    return new Promise(function (ok, bad) {
      var e = document.createElement(tag);
      for (var k in attrs) e[k] = attrs[k];
      e.onload = ok; e.onerror = bad;
      document.head.appendChild(e);
    });
  }
  function load() {
    if (!loading) loading = Promise.all([
      add('link', { rel: 'stylesheet', href: V + 'maplibre-gl.css' }),
      add('script', { src: V + 'maplibre-gl.js' }).then(function () { return add('script', { src: V + 'leaflet-maplibre-gl.js' }); })
    ]);
    return loading;
  }
  function webgl() {
    try { var c = document.createElement('canvas'); return !!(window.WebGLRenderingContext && (c.getContext('webgl2') || c.getContext('webgl'))); } catch (e) { return false; }
  }
  function raster(map) {
    window.L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors' }).addTo(map);
  }
  window.CmBasemap = function (map) {
    if (!webgl()) { raster(map); return; }
    load().then(function () {
      var gl = window.L.maplibreGL({ style: STYLE, attribution: '' }), styled = false, fell = false, hooked = false;
      // tile or style errors (no signal, blocked host) stay quiet; if the style itself never loads, the raster map is added
      // under it (the GL layer stays, with nothing drawn, so its late errors still have this listener)
      var hook = function () {
        var m = !hooked && gl.getMaplibreMap && gl.getMaplibreMap();
        if (!m) return;
        hooked = true;
        m.on('style.load', function () { styled = true; });
        m.on('error', function () { if (!styled && !fell) { fell = true; raster(map); } });
      };
      gl.on('add', hook);   // a map with no view yet adds its layers later
      gl.addTo(map); hook();
    }).catch(function () {
      map.attributionControl && map.attributionControl.removeAttribution(ATTR);
      raster(map);
    });
  };
})();
