// Gemeinsame Teile der fünf Konzeptseiten. Kein Framework, keine Anfrage an einen Server,
// läuft auch per Doppelklick. Auswahl steht in der Adresse: #/seite?schluessel=wert
(function () {
  const K = {}; if (typeof window !== 'undefined') window.K = K; if (typeof module !== 'undefined') module.exports = K;
  K.PORTFOLIO = 'https://danielpohorilyi.com';
  // Nimmt das Gerät der Seite den Grafikspeicher weg (iPhone, Tab lange im Hintergrund), einmal neu laden. Der Stand steckt in der Adresse
  K.haltGL = c => { c.addEventListener('webglcontextlost', e => e.preventDefault()); c.addEventListener('webglcontextrestored', () => { try { if (Date.now() - (+sessionStorage.gl || 0) < 1e4) return; sessionStorage.gl = Date.now() } catch (x) { return } location.reload() }) };
  K.esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  K.eur = n => Math.round(n).toLocaleString('de-DE') + '\u00a0€';
  K.num = (n, d = 1) => n.toLocaleString('de-DE', { maximumFractionDigits: d });
  K.nah = (x, s) => Math.floor(x / s + .5) * s;
  K.hoch = (x, s) => Math.ceil(+(x / s).toFixed(6)) * s;
  K.tr = s => s; // Übersetzung, siehe ru.js
  K.klemm = (x, a, b) => Math.min(b, Math.max(a, x));
  // ---------------------------------------------------------------- Datum
  const Q = typeof location !== 'undefined' ? new URLSearchParams(location.search) : new URLSearchParams();
  K.vonIso = s => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s || ''); if (!m) return null; const d = new Date(+m[1], m[2] - 1, +m[3], 12); return d.getMonth() === m[2] - 1 ? d : null };
  K.iso = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  K.heute = () => { const t = K.vonIso(Q.get('heute')); if (t) return t; const d = new Date(); d.setHours(12, 0, 0, 0); return d };
  K.plus = (d, n) => { const e = new Date(d); e.setDate(e.getDate() + n); return e };
  K.tage = (a, b) => Math.round((b - a) / 864e5);
  K.WT = ['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa']; K.WTL = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];
  K.MO = ['Jan', 'Feb', 'März', 'Apr', 'Mai', 'Juni', 'Juli', 'Aug', 'Sept', 'Okt', 'Nov', 'Dez']; K.MOL = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
  K.kurz = d => `${K.WT[d.getDay()]} ${d.getDate()}. ${K.MO[d.getMonth()]}`;
  K.lang = d => `${K.WTL[d.getDay()]}, ${d.getDate()}. ${K.MOL[d.getMonth()]}`;
  K.jahr = d => `${K.lang(d)} ${d.getFullYear()}`;
  K.uhr = m => String(Math.floor(m / 60)) + ':' + String(m % 60).padStart(2, '0');
  // bundesweite Feiertage, dazu Heiligabend und Silvester
  K.feiertag = d => { const j = d.getFullYear(), a = j % 19, b = Math.floor(j / 100), c = j % 100, h = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30, l = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - h - c % 4) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), x = h + l - 7 * m + 114, o = new Date(j, Math.floor(x / 31) - 1, x % 31 + 1, 12), t = K.tage(o, d); return ['1-1', '1-6', '5-1', '10-3', '11-1', '12-24', '12-25', '12-26', '12-31'].includes(d.getMonth() + 1 + '-' + d.getDate()) || [-2, 1, 39, 50].includes(t) };
  // fester Zufall: gleiche Eingabe, gleiches Ergebnis
  K.zufall = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) } return () => { h += 0x6D2B79F5; let t = h; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 } };
  if (typeof document === 'undefined') return;

  K.$ = (s, r = document) => r.querySelector(s); K.$$ = (s, r = document) => [...r.querySelectorAll(s)];
  K.ruhig = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
  K.schmal = () => innerWidth < 760;
  // ---------------------------------------------------------------- Morph: nur ändern, was anders ist (Fokus bleibt)
  function attr(a, n) {
    for (const x of [...a.attributes]) if (!n.hasAttribute(x.name) && !(x.name === 'open' && a.nodeName === 'DETAILS') && x.name !== 'data-live' && !(a.nodeName === 'CANVAS' && /^(width|height)$/.test(x.name))) a.removeAttribute(x.name);
    for (const x of n.attributes) if (a.getAttribute(x.name) !== x.value) a.setAttribute(x.name, x.value);
    if (a.nodeName === 'INPUT') { if (a.type === 'checkbox' || a.type === 'radio') a.checked = n.hasAttribute('checked'); else if (document.activeElement !== a || a.type === 'range') { const v = n.getAttribute('value') ?? ''; if (a.value !== v) a.value = v } }
    if (a.nodeName === 'SELECT') queueMicrotask(() => { const o = a.querySelector('option[selected]'); if (o) a.value = o.value });
  }
  function morph(a, n) {
    const A = [...a.childNodes], N = [...n.childNodes], keys = new Map(); for (const x of A) if (x.id) keys.set(x.id, x);
    let pos = a.firstChild;
    for (const x of N) {
      let t = x.id && keys.get(x.id) || (pos && !(pos.id && x.id !== pos.id && [...n.childNodes].some(y => y.id === pos.id)) ? pos : null);
      if (t && t.nodeType === x.nodeType && t.nodeName === x.nodeName && (t.id || '') === (x.id || '')) {
        if (t !== pos) a.insertBefore(t, pos); else pos = pos.nextSibling;
        if (x.nodeType === 1) { attr(t, x); if (!x.hasAttribute('data-halt')) morph(t, x) } else if (t.nodeValue !== x.nodeValue) t.nodeValue = x.nodeValue;
      } else a.insertBefore(x, pos);
    }
    while (pos) { const w = pos; pos = pos.nextSibling; w.remove() }
  }
  K.male = (el, html) => { const t = document.createElement('template'); t.innerHTML = html; K.setzeUm && K.setzeUm(t.content); morph(el, t.content) };
  // ---------------------------------------------------------------- Zustand in der Adresse
  let D = {}, S = {}, app = null, seite = '/'; K.privat = {};
  const lies = (d, v) => typeof d === 'number' ? (isFinite(+v) && v !== '' ? +v : d) : Array.isArray(d) ? (v ? v.split('~') : []) : typeof d === 'boolean' ? v === '1' : v;
  const schreib = v => Array.isArray(v) ? v.join('~') : v === true ? '1' : v === false ? '0' : String(v);
  function query(z) { const p = []; for (const k in D) { const v = schreib(z[k]); if (v !== schreib(D[k])) p.push(k + '=' + encodeURIComponent(v).replace(/%7E/g, '~').replace(/%2C/g, ',').replace(/%3A/g, ':')) } return p.length ? '?' + p.join('&') : '' }
  function vonAdresse() { const h = location.hash.replace(/^#/, '') || '/', i = h.indexOf('?'); seite = (i < 0 ? h : h.slice(0, i)) || '/'; const p = new URLSearchParams(i < 0 ? '' : h.slice(i)); for (const k in D) S[k] = p.has(k) ? lies(D[k], p.get(k)) : (Array.isArray(D[k]) ? [...D[k]] : D[k]); app && app.sauber && app.sauber(S, D) }
  // nur erlaubte Werte aus der Adresse: Liste, [von, bis] oder Prüfung
  K.pruefe = (z, d, r) => { for (const k in r) { const q = r[k]; if (typeof q === 'function') { if (!q(z[k])) z[k] = Array.isArray(d[k]) ? [...d[k]] : d[k] } else if (typeof d[k] === 'number' && q.length === 2) z[k] = K.klemm(z[k], q[0], q[1]); else if (!q.includes(z[k])) z[k] = d[k] } };
  Object.defineProperty(K, 'z', { get: () => S }); Object.defineProperty(K, 'seite', { get: () => seite });
  K.href = (s, patch = {}) => K.esc('#' + s + query({ ...S, ...patch }));
  K.adresse = () => location.href;
  const basis = () => location.pathname + location.search;
  K.setze = patch => { Object.assign(S, patch); clearTimeout(K._t); K._t = setTimeout(() => history.replaceState(history.state, '', basis() + '#' + seite + query(S)), 120); K.zeichne() };
  K.gehe = (s, patch = {}) => { clearTimeout(K._t); history.replaceState({ y: scrollY }, '', basis() + '#' + seite + query(S)); Object.assign(S, patch); seite = s; history.pushState(null, '', basis() + '#' + s + query(S)); wechsel(0) };
  function wechsel(y) { K.zeichne(); app.nachWechsel && app.nachWechsel(seite); scrollTo({ top: y, behavior: 'instant' }); if (!y && K._start) { const h = K.$('#app h1'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }) } } K._start = 1 }
  addEventListener('popstate', () => { clearTimeout(K._t); vonAdresse(); wechsel(history.state && history.state.y || 0) });
  // ---------------------------------------------------------------- Seiten
  function finde() { for (const m in app.seiten) { const n = [], r = new RegExp('^' + m.replace(/:(\w+)/g, (_, k) => { n.push(k); return '([^/]+)' }) + '$').exec(seite); if (r) return [app.seiten[m], Object.fromEntries(n.map((k, i) => [k, r[i + 1]]))] } seite = '/'; return [app.seiten['/'], {}] }
  K.zeichne = () => { const [f, p] = finde(), r = f(p, S), o = typeof r === 'string' ? { html: r } : r; document.documentElement.dataset.seite = seite.split('/')[1] || 'start'; K.male(K.$('#app'), o.html); document.title = o.titel ? K.tr(o.titel) + ' · ' + app.name : K.tr(app.titel || app.name); app.nach && app.nach(seite, S); K.sprich && K.sprich() };
  K.app = o => {
    app = o; D = o.start || {}; vonAdresse();
    document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (!b || b.disabled || b.getAttribute('aria-disabled') === 'true') return; const f = (o.tun || {})[b.dataset.a] || TUN[b.dataset.a]; if (f) { if (b.nodeName === 'A') e.preventDefault(); f(b.dataset, b, e) } });
    const ein = e => { const b = e.target.closest('[data-i]'); if (!b) return; const v = b.type === 'checkbox' ? b.checked : typeof D[b.dataset.i] === 'number' ? +b.value : b.value; const f = (o.ein || {})[b.dataset.i]; f ? f(v, b, e) : K.setze({ [b.dataset.i]: v }) };
    document.addEventListener('input', ein); document.addEventListener('change', e => { if (e.target.nodeName === 'SELECT') ein(e) });
    rahmen(o); K.setzeUm && K.setzeUm(document.body); if (Q.get('demo') === '1' && o.demo) { const p = new URLSearchParams(location.search); p.delete('demo'); const q = p.toString().replace(/=(?=&|$)/g, ''); history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash); o.demo(); return } wechsel(0);
  };
  const TUN = {
    sprache: () => { const p = new URLSearchParams(location.search); p.has('ru') ? p.delete('ru') : p.set('ru', ''); p.delete('demo'); const q = p.toString().replace('ru=', 'ru'); location.href = location.pathname + (q ? '?' + q : '') + '#' + seite + query(S) },
    zu: d => { const z = K.$('#' + d.ziel); z && z.scrollIntoView({ behavior: K.ruhig() ? 'instant' : 'smooth', block: 'start' }) },
    echt: () => K.$('#kecht').showModal(), echtzu: () => K.$('#kecht').close(),
    demo: () => { const d = K.$('#kecht'); d.open && d.close(); app.demo() },
    vonvorn: () => { for (const k in D) S[k] = Array.isArray(D[k]) ? [...D[k]] : D[k]; K.gehe('/') },
    antwort: d => { K.setze({ aw: S.aw === d.id ? '' : d.id }); K.sage('Antwort an den Kunden wird angezeigt.'); const e = K.$('.kraus'); if (!e) return; const r = e.getBoundingClientRect(), q = K.$('.kakt'), u = innerWidth < 760 && q ? innerHeight - q.offsetHeight : innerHeight; if (r.top < 8 || r.bottom > u - 8) scrollTo({ top: scrollY + r.top - Math.max(16, (u - r.height) / 2), behavior: K.ruhig() ? 'instant' : 'smooth' }) }
  };
  // ---------------------------------------------------------------- Konzept-Streifen und Dialog
  function rahmen(o) {
    const b = document.createElement('div'); b.className = 'kband'; b.innerHTML = `<p>Konzeptprojekt. <span>Diese Firma gibt es nicht.</span></p><button data-a="echt">Was ist hier echt?</button><button class="kb2" data-a="demo">Beispiel ansehen</button>${'RU' in K ? `<button class="kbs" data-a="sprache" lang="${K.RU ? 'de' : 'ru'}">${K.RU ? 'Deutsch' : 'По-русски'}</button>` : ''}`; document.body.prepend(b);
    const s = document.createElement('a'); s.className = 'kskip'; s.href = '#'; s.textContent = 'Zum Inhalt'; s.onclick = e => { e.preventDefault(); const m = K.$('#app h1') || K.$('#app'); m.tabIndex = -1; m.focus() }; document.body.prepend(s);
    const d = document.createElement('dialog'); d.id = 'kecht'; d.setAttribute('aria-labelledby', 'kechth'); d.innerHTML = `<h2 id="kechth">Was ist hier echt?</h2><dl><dt>Die Firma</dt><dd>${o.name} ist erfunden. Es gibt keinen Betrieb, keine Kunden und keine Bewertungen.</dd><dt>Die Bilder</dt><dd>Illustrationen, am Rechner gebaut.</dd><dt>Die Preise</dt><dd>Beispielpreise. Die Rechnung dahinter funktioniert wirklich.</dd><dt>Das Formular</dt><dd>Verschickt nichts. Bitte trotzdem nichts Echtes eingeben, die Felder sind gesperrt.</dd>${o.umfang ? `<dt>Was kostet extra?</dt><dd>${o.umfang}</dd>` : ''}</dl><p>Entworfen und programmiert von <a href="${K.PORTFOLIO}">Daniel Pohorilyi</a>.</p><div class="kdr"><button class="knopf" data-a="demo">Beispiel ansehen</button><button class="knopf2" data-a="echtzu">Schließen</button></div>`; document.body.append(d); d.addEventListener('click', e => { if (e.target === d) d.close() });
    const l = document.createElement('div'); l.id = 'ksage'; l.className = 'kweg'; l.setAttribute('aria-live', 'polite'); document.body.append(l);
    const n = document.createElement('div'); n.id = 'knetz'; n.hidden = true; n.setAttribute('role', 'status'); n.textContent = 'Keine Verbindung. Ihre Auswahl bleibt erhalten.'; if (o.anrede === 'du') n.textContent = 'Keine Verbindung. Deine Auswahl bleibt erhalten.'; if (o.anrede === 'ihr') n.textContent = 'Keine Verbindung. Eure Auswahl bleibt erhalten.'; document.body.append(n); addEventListener('offline', () => n.hidden = false); addEventListener('online', () => n.hidden = true);
  }
  let st; K.sage = t => { clearTimeout(st); st = setTimeout(() => { K.$('#ksage').textContent = K.tr(t) }, 900) };
  // ---------------------------------------------------------------- Bausteine
  K.kontakt = (o = {}) => `<fieldset class="kkontakt"><legend>Kontakt</legend><p class="kleise">In der Demo ausgefüllt. Bitte nichts Echtes eingeben.</p><div class="kfelder"><label>Name<input value="${o.name || 'Familie Beispiel'}" readonly></label><label>E-Mail<input value="kunde@example.org" readonly></label><label>Telefon<input value="0000 123456" readonly></label></div></fieldset>`;
  K.hinweis = () => `<p class="khinweis">Konzept: Diese Firma gibt es nicht, es wird nichts verschickt.</p>`;
  K.zaehler = (k, v, a, b, was, tun = 'zaehl') => `<span class="kzahl" role="group" aria-label="${K.esc(was)}"><button data-a="${tun}" data-k="${k}" data-d="-1" aria-label="${K.esc(was)}: weniger"${v <= a ? ' disabled' : ''}>−</button><output>${v}</output><button data-a="${tun}" data-k="${k}" data-d="1" aria-label="${K.esc(was)}: mehr"${v >= b ? ' disabled' : ''}>+</button></span>`;
  K.fuss = (o = {}) => `<footer class="kfuss">${o.oben || ''}<div class="kfussz"><p>${K.esc(app.name)} ist ein Konzept von <a href="${K.PORTFOLIO}">Daniel Pohorilyi</a>. Firma, Preise und Termine sind erfunden.</p><p class="kfussl"><button data-a="echt">Was ist hier echt?</button><button data-a="demo">Beispiel ansehen</button><a href="${K.PORTFOLIO}/impressum">Impressum</a><a href="${K.PORTFOLIO}/datenschutz">Datenschutz</a></p></div></footer>`;
  // Ansicht des Betriebs. aktionen: [{id,label,antwort}]
  K.besitzer = o => {
    const w = o.aktionen.find(x => x.id === S.aw);
    return `<main class="kbes"><header class="kbesk"><h1>${o.demo}</h1>${o.kunde || ''}</header>
<section class="kbesb" aria-labelledby="kbh"><h2 id="kbh">So kommt die Anfrage beim Betrieb an</h2><div class="kbesg">
<div class="ktel" aria-label="Nachricht auf dem Telefon des Betriebs"><div class="ktelk"><b>${o.app || app.name}</b><span>${o.zeit || 'gerade eben'}</span></div><div class="kblase">${o.nachricht}</div>${w ? `<div class="kblase kraus"><small>Antwort an den Kunden</small>${w.antwort}</div>` : `<p class="ktelh">Unten antworten, dann sehen Sie hier, was der Kunde bekommt.</p>`}</div>
<div class="kkarte">${o.karte}</div></div>
<div class="kakt" role="group" aria-label="Aktionen des Betriebs">${o.aktionen.map((x, i) => `<button class="${i ? 'knopf2' : 'knopf'}" data-a="antwort" data-id="${x.id}" aria-pressed="${S.aw === x.id}">${x.label}</button>`).join('')}</div></section>${o.mehr || ''}
<section class="kruf"><h2>So etwas für Ihren Betrieb?</h2><p>${o.ruf || ''}</p><p class="kdr"><a class="knopf" href="${K.PORTFOLIO}">Zum Portfolio</a><button class="knopf2" data-a="vonvorn">Nochmal von vorn</button></p></section></main>`
  };
  // Dateien für WebGL: am Server normal laden, per Doppelklick aus der eingebetteten Fassung
  K.lokal = location.protocol === 'file:';
  K.skript = src => new Promise((k, e) => { const s = document.createElement('script'); s.src = src; s.onload = k; s.onerror = e; document.head.append(s) });
})();
