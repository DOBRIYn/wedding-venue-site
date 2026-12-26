// Hof Wetterleuchten: Saison, freie Tage, Ersatz, Preis, Platz in der Scheune, Besichtigung. Getestet in test.js
(function (g) {
  const node = typeof module !== 'undefined', K = node ? require('./gemeinsam/kit.js') : g.K, X = node ? require('./daten.js') : g.HW, R = {}; if (node) module.exports = R; else g.R = R;
  const FRUEH = 56, WEIT = 548;
  R.saison = d => { const m = d.getMonth() + 1; return m >= 5 && m <= 9 ? 'haupt' : m === 4 || m === 10 ? 'still' : 'winter' };
  R.tarif = d => { const w = d.getDay(); return w === 6 ? 'Sa' : w === 5 || w === 0 ? 'FrSo' : 'MoDo' };
  R.miete = d => X.MIETE[R.tarif(d)] * (R.saison(d) === 'still' ? X.STILL : 1);
  // Ein Fest je Wochenende: Freitag bis Sonntag hängen zusammen
  const samstag = d => { const w = d.getDay(); return w === 6 ? d : w === 5 ? K.plus(d, 1) : w === 0 ? K.plus(d, -1) : null };
  R.stand = d => { const n = K.tage(K.heute(), d), s = samstag(d); if (R.saison(d) === 'winter') return 'winter'; if (n < FRUEH) return 'frueh'; if (n > WEIT) return 'spaet'; if (!s) return K.zufall('hof' + K.iso(d))() < .07 ? 'weg' : 'frei'; const z = K.zufall('hof' + K.iso(s)), m = s.getMonth() + 1, voll = ({ 4: .22, 5: .58, 6: .74, 7: .66, 8: .72, 9: .64, 10: .3 }[m] || .5) * (n > 400 ? .35 : n > 330 ? .7 : 1), q = z(); return q < voll ? 'weg' : q < voll + .13 ? 'gemerkt' : 'frei' };
  R.gemerktBis = d => K.plus(K.heute(), 3 + Math.floor(K.zufall('bis' + K.iso(samstag(d) || d))() * 11));
  R.jahre = () => { const l = []; for (let j = K.heute().getFullYear(); l.length < 3 && j < K.heute().getFullYear() + 3; j++) if (R.samstage(j).some(d => !['frueh', 'spaet'].includes(R.stand(d)))) l.push(j); return l };
  R.samstage = j => { const l = []; for (let d = new Date(j, 3, 1, 12); d.getMonth() < 10; d = K.plus(d, 1)) if (d.getDay() === 6) l.push(d); return l };
  R.naechster = (d = K.heute(), ab = 0) => { for (let i = ab; i < 640; i++) { const x = K.plus(d, i); if (x.getDay() === 6 && R.stand(x) === 'frei') return x } return null };
  R.woche = d => { const mo = K.plus(d, -((d.getDay() + 6) % 7)); return Array.from({ length: 7 }, (_, i) => K.plus(mo, i)) };
  // Vergebener Tag: Donnerstag derselben Woche, nächster freier Samstag, derselbe Tag im Jahr darauf
  R.ersatz = d => { const l = [], rein = (was, x) => { if (x && R.stand(x) === 'frei' && !l.some(q => K.iso(q.d) === K.iso(x))) l.push({ was, d: x, diff: R.miete(x) - R.miete(d) }) }; const do_ = R.woche(d)[3]; for (const x of [do_, K.plus(do_, -1), K.plus(do_, -2)]) if (!l.length) rein('Unter der Woche', x); let nah = null; for (let i = 1; i < 60 && !nah; i++) for (const x of [K.plus(d, i * 7), K.plus(d, -i * 7)]) { const s = K.plus(x, 6 - (x.getDay() || 7)); if (!nah && R.stand(s) === 'frei') nah = s } rein('Nächster freier Samstag', nah); const j = K.plus(d, 364); rein('Ein Jahr später', j); return l };
  R.gueltig = (s, g = '') => { let d = K.vonIso(s); if (!d) return null; while (K.tage(K.heute(), d) < 0) d = K.plus(d, 364); return d };
  R.gaeste = g => K.klemm(Math.round(+g) || 80, 2, X.MAX);
  R.preis = o => { const m = Math.round(R.miete(o.d)), k = Math.max(o.g, X.MINDEST) * X.KOPF, z = o.zimmer ? X.ZIMMER : 0, uns = m + k + z, e = X.ESSEN.map(x => x * o.g); return { miete: m, koepfe: k, zimmer: z, uns, essen: e, von: K.nah(uns + e[0], 100), bis: K.nah(uns + e[1], 100), kopf: [(uns + e[0]) / o.g, (uns + e[1]) / o.g].map(Math.round), wenig: o.g < X.MINDEST } };
  R.platz = g => { const reihen = 1.6 * g + Math.max(.8 * g + 12, 40), tafel = 1.6 * g + 40; return { modus: reihen <= X.FLAECHE + 1e-6 ? 'reihen' : 'tafeln', m2: reihen <= X.FLAECHE + 1e-6 ? reihen : tafel, mitReihen: reihen, tafeln: Math.ceil(g / 10), reihen: Math.ceil(g / 12) } };
  // Besichtigung: Donnerstag 17 bis 19, Sonntag 11 bis 14, je 45 Minuten, nicht wenn gefeiert wird
  R.besuche = (n = 6) => { const l = []; for (let i = 2; i < 60 && l.length < n; i++) { const d = K.plus(K.heute(), i), w = d.getDay(); if ((w !== 4 && w !== 0) || K.feiertag(d) || (R.saison(d) !== 'winter' && samstag(d) && R.stand(d) === 'weg')) continue; for (const t of w === 4 ? [1020, 1065] : [660, 705, 750, 795]) if (K.zufall('besuch' + K.iso(d) + t)() > .45) l.push({ d, t, id: K.iso(d) + '.' + t }) } return l.slice(0, n) };
})(typeof window !== 'undefined' ? window : globalThis);
