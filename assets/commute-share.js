/* "Share Commute Mo": send the app to friends, show its QR code to scan, or print the poster. Made by Dunong (https://dunong.org).
   Lives in the #c-shr card (and a share button in the top bar when Commute Mo runs as an installed app).
   Sharing uses the phone's own share sheet: navigator.share in browsers, the Capacitor Share plugin in the Play and
   App Store apps (their web view has no navigator.share). Without either, the invite is copied and Facebook, Messenger,
   Viber and text message links are shown. The link opens /commute/, where the install bar offers to add it as an app.
   QR code and poster: assets/commute-qr.svg and assets/commute-poster.png, made by tools/commute/share_art.py. */
(function () {
  var box = document.getElementById('c-shr');
  if (!box) return;
  var P = window.Py || { t: function (a) { return a; }, lang: function () { return 'tl'; } };
  var t = function (tl, en) { return P.t(tl, en); };
  var LINK = 'https://presyo.dunong.org' + (/^\/en\//.test(location.pathname) ? '/en' : '') + '/commute/';
  var msg = document.getElementById('c-shmsg'), alt = document.getElementById('c-shalt'), dlg = document.getElementById('c-qr');
  var invite = function () {
    return t('Subukan mo ang Commute Mo, libreng app para malaman kung paano pumunta kahit saan sa jeep, bus, P2P, LRT at MRT, magkano ang pamasahe, at gaano katagal ang biyahe. Gumagana kahit walang signal. Buksan ang link at pindutin ang "I-install" para may icon sa phone mo:',
      'Try Commute Mo, a free app that shows how to get anywhere by jeepney, bus, P2P, LRT and MRT, what the fare is, and how long the trip takes. It works with no signal. Open the link and tap "Install" to put it on your phone:');
  };
  var say = function (s) { if (msg) { msg.textContent = s; clearTimeout(say.k); say.k = setTimeout(function () { msg.textContent = ''; }, 6000); } };
  var nativeShare = function () {
    var C = window.Capacitor;
    return C && C.isNativePlatform && C.isNativePlatform() && C.Plugins && C.Plugins.Share ? C.Plugins.Share : null;
  };
  var copy = function (text) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text);
    return new Promise(function (ok, bad) {
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy') ? ok() : bad(); } catch (e) { bad(e); }
      ta.remove();
    });
  };
  var showAlt = function () {
    if (!alt) return;
    var txt = invite() + ' ' + LINK, u = encodeURIComponent(LINK), m = encodeURIComponent(txt);
    alt.innerHTML = '<a href="https://www.facebook.com/sharer/sharer.php?u=' + u + '" target="_blank" rel="noopener">Facebook</a>' +
      '<a href="fb-messenger://share/?link=' + u + '">Messenger</a>' +
      '<a href="viber://forward?text=' + m + '">Viber</a>' +
      '<a href="sms:?&body=' + m + '">' + t('Text', 'Text message') + '</a>';
    alt.hidden = false;
  };
  var share = function () {
    var text = invite(), N = nativeShare();
    if (N) return N.share({ title: 'Commute Mo', text: text, url: LINK, dialogTitle: t('Ibahagi ang Commute Mo', 'Share Commute Mo') }).catch(function () {});
    if (navigator.share) return navigator.share({ title: 'Commute Mo', text: text, url: LINK }).catch(function () {});
    copy(text + ' ' + LINK).then(function () { say(t('Nakopya ang imbitasyon at link. I-paste sa chat o post.', 'Invite and link copied. Paste it in a chat or post.')); }, function () {});
    showAlt();
  };
  var showQR = function () {
    if (dlg && dlg.showModal) dlg.showModal();
    else window.open('/assets/commute-poster.png', '_blank', 'noopener');
  };

  box.addEventListener('click', function (e) {
    var b = e.target.closest('[data-cs]'); if (!b) return;
    var k = b.getAttribute('data-cs');
    if (k === 'share') share();
    else if (k === 'copy') copy(LINK).then(function () { say(t('Nakopya ang link: ', 'Link copied: ') + LINK); }, function () { say(LINK); });
    else if (k === 'qr') showQR();
    else if (k === 'close' && dlg) dlg.close();
  });
  if (dlg) dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });

  // installed app: a share button in the top bar too, since the card sits below the results
  if (document.documentElement.classList.contains('cm-am')) {
    var bar = document.querySelector('.hero-in');
    if (bar) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'cm-shtop';
      var lab = function () { b.innerHTML = '<span aria-hidden="true">📤</span>'; b.title = t('Ibahagi ang app', 'Share the app'); b.setAttribute('aria-label', t('Ibahagi ang Commute Mo', 'Share Commute Mo')); };
      lab(); document.addEventListener('presyo:lang', lab);
      b.addEventListener('click', share);
      var lsw = bar.querySelector('.lsw'); bar.insertBefore(b, lsw ? lsw.nextSibling : bar.firstChild);
    }
  }
})();
