/* Cookie consent: the single place that decides whether analytics may run.
   No cookie is set here — the choice lives in localStorage so that reading it
   does not itself need consent. Analytics (assets/ga.js) loads only after
   "granted"; choosing "denied" also unloads it for this page view. */
(function () {
  var KEY = 'tk_consent_v1';
  var bar = document.getElementById('tk-consent');

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function write(v) {
    try { localStorage.setItem(KEY, v); } catch (e) {}
  }
  function show() {
    if (!bar) return;
    bar.hidden = false;
    document.documentElement.classList.add('tk-consent-on');
    if (bar.focus) bar.focus();
  }
  function hide() {
    if (!bar) return;
    bar.hidden = true;
    document.documentElement.classList.remove('tk-consent-on');
  }

  if (!read()) show();
  else hide();

  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-tk-consent]') : null;
    if (!t) return;
    e.preventDefault();
    var v = t.getAttribute('data-tk-consent');
    if (v === 'open') { show(); return; }
    write(v);
    hide();
    if (v === 'granted') {
      document.dispatchEvent(new CustomEvent('tk-consent-granted'));
    } else {
      document.dispatchEvent(new CustomEvent('tk-consent-denied'));
    }
  });

  // exposed so the cookies page can reopen the bar without a link jump
  window.tkConsent = { get: read, open: show };
})();
