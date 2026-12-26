// Hof: Sonne, Wolke, Wetterleuchten, dann rückwärts durchs Tor in die Scheune. Zwei Bilder reichen, die Filme sind Zugabe.
(function () {
  const $ = K.$, W = window.WETTER = { regen: false, faehrt: false, ton: false }; let s, film, kreis, zur, drin, z = [], lauf = 0;
  const hoch = () => innerWidth / innerHeight < 1, spaet = (f, t) => z.push(setTimeout(f, t)), art = () => hoch() ? 'hoch' : 'breit';
  const klasse = (...a) => { s.className = a.join(' ') };
  function quelle(v, n) { const q = `medien/${n}_${art()}.mp4`; if (v.dataset.q !== q) { v.dataset.q = q; v.src = q; v.preload = 'auto'; v.load() } }
  W.laden = () => { quelle(film, 'film'); quelle(kreis, 'kreis'); quelle(zur, 'zurueck'); drin.src = hoch() ? 'medien/drin_hoch.webp' : 'medien/drin.webp' };
  const melde = () => { document.documentElement.classList.toggle('nass', W.regen); W.melde && W.melde() };
  function fest() { klasse('da'); drin.hidden = false; W.faehrt = false; kreis.currentTime = 0; kreis.play().then(() => s.classList.add('kreist')).catch(() => { }); melde(); klang() }
  W.rein = sofort => {
    z.forEach(clearTimeout); z = []; W.regen = true; const n = ++lauf; drin.hidden = false; W.laden();
    if (sofort || K.ruhig()) { klasse('da'); W.faehrt = false; melde(); klang(); return }
    W.faehrt = true; klasse('wolke'); melde(); klang(); K.sage('Regen. Die Kamera geht in die Scheune. Reihen und Bogen stehen jetzt drinnen.');
    spaet(() => s.classList.add('blitz'), 1150);
    spaet(() => { film.currentTime = 0; film.onended = () => n === lauf && fest(); film.play().then(() => { if (n === lauf) s.classList.add('film') }).catch(() => n === lauf && fest()) }, 1500);
    spaet(() => { if (n === lauf && W.faehrt && film.currentTime === 0) fest() }, 3600)
  };
  W.raus = sofort => {
    z.forEach(clearTimeout); z = []; W.regen = false; const n = ++lauf, war = s.classList.contains('film') ? film.currentTime / (film.duration || 1) : 1; film.pause(); kreis.pause(); film.onended = null; melde(); klang();
    const ende = () => { if (n !== lauf) return; klasse('sonne'); W.faehrt = false; melde() };
    if (sofort || K.ruhig() || !zur.duration) return ende();
    W.faehrt = true; zur.currentTime = (1 - war) * zur.duration * .98; zur.onended = ende; zur.play().then(() => { if (n === lauf) klasse('heim') }).catch(ende); K.sage('Sonne. Die Kamera geht wieder auf die Wiese.'); spaet(ende, 3400)
  };
  W.um = () => { W.laden(); W.regen ? W.raus() : W.rein() };
  // Regen aus Rauschen: draußen hell, unter dem Dach dumpf mit Tropfen
  let ac, hell, dumpf, tropf; function bau() { ac = new (window.AudioContext || webkitAudioContext)(); const l = ac.sampleRate * 3, b = ac.createBuffer(1, l, ac.sampleRate), d = b.getChannelData(0); let a = 0; for (let i = 0; i < l; i++) { const w = Math.random() * 2 - 1; a = .86 * a + .14 * w; d[i] = a * .7 + w * .25 } const weg = (typ, f, q) => { const n = ac.createBufferSource(); n.buffer = b; n.loop = true; const y = ac.createBiquadFilter(); y.type = typ; y.frequency.value = f; y.Q.value = q; const g = ac.createGain(); g.gain.value = 0; n.connect(y).connect(g).connect(ac.destination); n.start(0, Math.random() * 2); return g }; hell = weg('highpass', 1700, .3); dumpf = weg('lowpass', 520, .4) }
  function tropfen() { clearTimeout(tropf); if (!W.ton || !W.regen || W.faehrt || s.hidden) return; const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime; o.frequency.setValueAtTime(500 + Math.random() * 500, t); o.frequency.exponentialRampToValueAtTime(180, t + .06); g.gain.setValueAtTime(.03 * Math.random(), t); g.gain.exponentialRampToValueAtTime(.0001, t + .09); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + .1); tropf = setTimeout(tropfen, 60 + Math.random() * 240) }
  function klang() { if (!ac) return; const t = ac.currentTime, an = W.ton && W.regen && !s.hidden; hell.gain.setTargetAtTime(an ? (W.faehrt ? .11 : .022) : 0, t, .5); dumpf.gain.setTargetAtTime(an ? (W.faehrt ? .06 : .26) : 0, t, .7); tropfen() }
  W.tonum = () => { W.ton = !W.ton; if (W.ton && !ac) bau(); klang(); melde() };
  W.sicht = da => { s.hidden = !da; if (!da) { kreis.pause(); film.pause(); if (W.faehrt) { lauf++; z.forEach(clearTimeout); W.faehrt = false; klasse(W.regen ? 'da' : 'sonne') } } else if (W.regen && !W.faehrt) { W.laden(); klasse('da'); if (!K.ruhig()) kreis.play().then(() => s.classList.add('kreist')).catch(() => { }) } klang() };
  W.start = () => { s = $('#szene'); film = $('#film'); kreis = $('#kreis'); zur = $('#zurueck'); drin = $('#drin'); klasse('sonne'); if (!K.ruhig()) addEventListener('load', () => setTimeout(W.laden, 600)); let h = art(); addEventListener('resize', () => { if (h === art()) return; h = art(); W.laden(); if (W.regen) W.rein(true) }) };
})();
