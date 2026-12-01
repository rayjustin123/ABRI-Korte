/* Site tracking for abrikorte.com. src/seo.py puts this in the head of the live-site builds only, after
   window.AK = {ga: <Measurement ID>, page: 'booking' | 'home'}.

   akTrack(name, params) sends one event to three places:
   - Google Analytics 4, through gtag on its own queue, gaLayer (property "abrikorte.com")
   - Google Tag Manager, as dataLayer event "ak_<name>" with the params under "ak" (for triggers you build there)
   - Microsoft Clarity, which the Tag Manager container loads: a custom event for the key moments, so recordings
     can be filtered by them

   On its own it records every tap on a button, link or switch (ui_click), scroll depth, the home page sections people
   reach, Messenger taps marked with data-lead, theme changes, script errors and Core Web Vitals. The booking page
   adds its own funnel events (src/template.html). Nothing typed into the page is ever read or sent.

   ?internal in the address marks this browser's visits as internal traffic (traffic_type=internal), and so does
   scorer mode; ?internal=0 undoes it. ?debug shows this tab's tracker events in Analytics DebugView and logs them
   to the console; ?debug=0 stops it. Page views and Analytics' own events reach DebugView only through Tag Assistant. */
(() => {
  'use strict';
  const w = window, d = document, AK = w.AK || {}, dl = w.dataLayer = w.dataLayer || [];
  // gtag gets its own queue (gtag.js is loaded with &l=gaLayer), so Tag Manager's dataLayer carries only the ak_*
  // events and Tag Manager never loads a second copy of the Analytics tag for the gtag commands it would see
  const gl = w.gaLayer = w.gaLayer || [];
  const gtag = w.gtag = function () { gl.push(arguments); };
  const store = (s, k, v) => {
    try {
      const o = w[s];
      if (v === undefined) return o.getItem(k);
      if (v) o.setItem(k, v); else o.removeItem(k);
    } catch (e) { /* storage blocked */ }
    return null;
  };
  const param = k => { const m = location.search.match(new RegExp('[?&]' + k + '(?:=([^&]*))?(?:&|$)')); return m ? (m[1] === undefined ? '1' : m[1]) : null; };
  const iv = param('internal'), dv = param('debug');
  if (iv !== null) store('localStorage', 'ak-internal', iv === '0' ? '' : '1');
  if (dv !== null) store('sessionStorage', 'ak-debug', dv === '0' ? '' : '1');
  const internal = store('localStorage', 'ak-internal') === '1' || store('localStorage', 'ak-scorer') === '1';
  const debug = store('sessionStorage', 'ak-debug') === '1';
  const theme = () => d.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';

  /* ---------- Google Analytics ----------
     The Analytics tag is now a Tag Manager container of its own (GTM-MMDLW34Q): it sends the page view by itself as
     soon as gtag('js') runs and ignores the parameters of on-page config commands. Only what is set before 'js'
     reaches that page view, and only fields Analytics knows (traffic_type, user_properties): custom keys and
     debug_mode in set or config are dropped. So traffic_type and the theme are set first, and page_type and
     debug_mode ride on every event this tracker sends (base, in track()). */
  const base = { page_type: AK.page || 'page' };
  if (debug) base.debug_mode = true;  // only ever true: sending debug_mode false still turns debugging on
  if (internal) gtag('set', { traffic_type: 'internal' });
  gtag('set', 'user_properties', { theme: theme() });
  gtag('js', new Date());
  gtag('config', AK.ga, base);  // kept as the standard snippet has it, in case the tag goes back to reading it

  /* ---------- Clarity: it arrives through Tag Manager, so early calls wait in a queue ---------- */
  const cq = [];
  let tries = 0;
  const clarity = (...a) => { if (typeof w.clarity === 'function') w.clarity(...a); else if (tries < 60) cq.push(a); };
  const flush = () => {
    if (typeof w.clarity === 'function') { cq.splice(0).forEach(a => w.clarity(...a)); return; }
    if (++tries < 60) setTimeout(flush, 500); else cq.length = 0;
  };
  setTimeout(flush, 300);
  clarity('set', 'page_type', base.page_type);
  if (internal) clarity('set', 'traffic', 'internal');
  const CLARITY = { generate_lead: 1, contact: 1, select_time: 1, booking_copy: 1, exception: 1 };

  /* ---------- one event, everywhere ---------- */
  const clean = p => {
    const o = {};
    Object.keys(p || {}).forEach(k => {
      let v = p[k];
      if (v === undefined || v === null || v === '') return;
      if (typeof v === 'string') v = v.slice(0, 100);
      o[k] = v;
    });
    return o;
  };
  let marks = {};
  const track = (name, params) => {
    const p = clean(params);
    try { gtag('event', name, Object.assign({}, base, p)); } catch (e) { /* never break the page */ }
    try { dl.push({ ak: null }); dl.push({ event: 'ak_' + name, ak: p }); } catch (e) { /* ignore */ }
    if (CLARITY[name]) clarity('event', name);
    if (name === 'generate_lead') clarity('upgrade', 'lead');
    if (name === 'tab_view') marks = {};  // each booking page tab gets its own scroll depth
    if (debug) console.log('[akTrack]', name, p);
  };
  w.akTrack = track;

  /* ---------- every tap on a link, button or switch ---------- */
  const text = el => (el.getAttribute('aria-label') || el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60);
  const sectionOf = el => {
    const s = el.closest('[data-track-section], section[id], footer[id], header, nav, aside, main, footer');
    return s ? s.getAttribute('data-track-section') || s.id || s.tagName.toLowerCase() : '';
  };
  const linkType = u => {
    const h = u.hostname;
    if (u.protocol === 'tel:') return 'phone';
    if (u.protocol === 'mailto:') return 'email';
    if (/(^|\.)m\.me$|(^|\.)messenger\.com$/.test(h)) return 'messenger';
    if (/(^|\.)facebook\.com$|(^|\.)fb\.com$/.test(h)) return 'facebook';
    if (/(^|\.)instagram\.com$/.test(h)) return 'instagram';
    if (/maps\.app\.goo\.gl$|(^|\.)goo\.gl$/.test(h) || (/google\./.test(h) && /maps/.test(u.pathname + u.search))) return 'maps';
    return h === location.hostname ? 'internal' : 'external';
  };
  d.addEventListener('click', e => {
    const el = e.target && e.target.closest && e.target.closest('a[href], button, [data-act], [role="button"], summary, input[type="checkbox"], input[type="radio"]');
    if (!el) return;
    const p = { el_text: text(el), section: sectionOf(el), act: el.getAttribute('data-act') || '' };
    if (el.tagName === 'A') {
      let u = null;
      try { u = new URL(el.getAttribute('href'), location.href); } catch (err) { /* odd href */ }
      if (u) {
        p.link_type = linkType(u);
        // the address only: Messenger links carry the booking message in ?text=, and that stays out
        p.link_url = p.link_type === 'internal' ? u.pathname + u.hash : u.protocol === 'tel:' || u.protocol === 'mailto:' ? u.protocol : u.origin + u.pathname;
      }
    }
    track('ui_click', p);
    const lead = el.closest('[data-lead]');
    if (lead) {
      const t = lead.getAttribute('data-lead');
      if (t === 'contact') track('contact', { method: p.link_type || 'messenger', section: p.section });
      else track('generate_lead', { lead_type: t, section: p.section });
    }
  }, true);

  /* ---------- scroll depth: 25, 50, 75, 90 and 100 percent ---------- */
  let st = 0;
  const depth = () => {
    st = 0;
    const h = d.documentElement.scrollHeight - w.innerHeight;
    if (h <= 0) return;
    const pct = Math.min(100, Math.round(w.scrollY / h * 100));
    [25, 50, 75, 90, 100].forEach(m => { if (pct >= m && !marks[m]) { marks[m] = 1; track('scroll_depth', { percent: m }); } });
  };
  w.addEventListener('scroll', () => { if (!st) st = setTimeout(depth, 300); }, { passive: true });

  /* ---------- the sections people reach (home page) ---------- */
  const sections = () => {
    if (!('IntersectionObserver' in w)) return;
    const seen = {};
    const io = new IntersectionObserver(es => es.forEach(en => {
      const id = en.target.id;
      if (!en.isIntersecting || seen[id]) return;
      seen[id] = 1; io.unobserve(en.target);
      track('section_view', { section: id });
    }), { rootMargin: '0px 0px -45% 0px', threshold: 0 });
    d.querySelectorAll('section[id], footer[id]').forEach(s => io.observe(s));
  };
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', sections); else sections();

  /* ---------- light or dark ---------- */
  let th = theme();
  new MutationObserver(() => {
    const t = theme();
    if (t === th) return;
    th = t;
    gtag('set', 'user_properties', { theme: t });
    track('theme_change', { theme: t });
  }).observe(d.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  /* ---------- copying text off the page ---------- */
  d.addEventListener('copy', () => {
    const sel = w.getSelection && w.getSelection(), n = sel && sel.anchorNode;
    const el = n ? (n.nodeType === 1 ? n : n.parentElement) : null;
    track('text_copy', { section: el ? sectionOf(el) : '' });
  });

  /* ---------- script errors (at most 5 a page) ---------- */
  let errs = 0;
  const fail = (msg, source) => { if (errs++ < 5) track('exception', { description: String(msg || 'error'), fatal: false, source }); };
  w.addEventListener('error', e => {
    const t = e.target;
    if (t && t !== w && t.tagName) { fail('load failed: ' + t.tagName.toLowerCase() + ' ' + String(t.src || t.href || '').split('?')[0], 'resource'); return; }
    fail(e.message, 'script');
  }, true);
  w.addEventListener('unhandledrejection', e => fail(e.reason && (e.reason.message || e.reason), 'promise'));

  /* ---------- Core Web Vitals, sent once when the page is hidden or closed ---------- */
  const vit = {};
  const LIMITS = { LCP: [2500, 4000], FCP: [1800, 3000], CLS: [0.1, 0.25], INP: [200, 500], TTFB: [800, 1800] };
  const rating = (n, v) => v <= LIMITS[n][0] ? 'good' : v <= LIMITS[n][1] ? 'needs-improvement' : 'poor';
  const observe = (type, cb, more) => {
    try { new PerformanceObserver(l => l.getEntries().forEach(cb)).observe(Object.assign({ type, buffered: true }, more || {})); } catch (e) { /* not supported */ }
  };
  // paints after the page was first hidden (a tab opened in the background) are not load times: leave them out
  let firstHidden = d.visibilityState === 'hidden' ? 0 : Infinity;
  d.addEventListener('visibilitychange', () => { if (d.visibilityState === 'hidden') firstHidden = Math.min(firstHidden, performance.now()); }, true);
  observe('largest-contentful-paint', en => { if (en.startTime < firstHidden) vit.LCP = en.startTime; });
  observe('paint', en => { if (en.name === 'first-contentful-paint' && en.startTime < firstHidden) vit.FCP = en.startTime; });
  let win = 0, first = 0, last = 0;
  observe('layout-shift', en => {
    if (en.hadRecentInput) return;
    if (win && en.startTime - last < 1000 && en.startTime - first < 5000) win += en.value; else { win = en.value; first = en.startTime; }
    last = en.startTime;
    vit.CLS = Math.max(vit.CLS || 0, win);
  });
  observe('event', en => { if (en.interactionId && en.duration > (vit.INP || 0)) vit.INP = en.duration; }, { durationThreshold: 40 });
  try { const nav = performance.getEntriesByType('navigation')[0]; if (nav && nav.responseStart > 0) vit.TTFB = nav.responseStart; } catch (e) { /* ignore */ }
  const done = {};  // each metric once, at the first hide after it is known
  const vitals = () => {
    Object.keys(vit).forEach(n => {
      if (done[n]) return;
      done[n] = 1;
      const v = vit[n];
      track('web_vital', { metric_name: n, metric_value: n === 'CLS' ? Math.round(v * 1000) / 1000 : Math.round(v), metric_rating: rating(n, v) });
    });
  };
  d.addEventListener('visibilitychange', () => { if (d.visibilityState === 'hidden') vitals(); });
  w.addEventListener('pagehide', vitals);
})();
