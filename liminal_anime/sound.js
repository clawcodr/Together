/* ---------- sound: everything is generated, nothing is loaded ---------- */
let ac, master, windG, verb, soundOn = store.get('snd', true), nextN = 0, humG;
const SND = { voices: 0, step: 0, world: null, foot: 1, amb: 0, sea: null, waves: {} };
/* s: seconds per eighth, lead: melody voice, prog: chord roots as scale degrees, arp: chord tones per eighth (-1 rests), d: melody density */
const SCORE = {
  1: { s: 0.36, lead: 'keys', prog: [0, 3, 1, 4], arp: [0, -1, 1, -1, 2, -1], d: .55 },
  2: { s: 0.27, lead: 'box', prog: [0, 4, 2, 3], arp: [0, -1, 1, 2, 3, 2], d: .8 },
  3: { s: 0.30, lead: 'keys', prog: [0, 2, 4, 1], arp: [0, -1, 2, 3, 2, -1], d: .7 },
  4: { s: 0.29, lead: 'box', prog: [0, 2, 1, 3], arp: [0, -1, 1, -1, 2, 3], d: .8 },
  5: { s: 0.34, lead: 'keys', prog: [0, 3, 2, 4], arp: [0, 1, 2, 3, 2, 1], d: .65 },
  6: { s: 0.40, lead: 'box', prog: [0, 1, 3, 2], arp: [0, -1, 2, -1, 3, -1], d: .5 },
  7: { s: 0.29, lead: 'keys', prog: [0, 4, 3, 1], arp: [0, -1, 2, 1, 2, -1], d: .75 },
  8: { s: 0.40, lead: 'box', prog: [0, 3, 4, 2], arp: [0, -1, 1, -1, 2, -1], d: .6 }
};
function audio() {
  try {
    if (ac) { if (ac.state !== 'running') ac.resume()?.catch?.(() => {}); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    const a = new C(), sr = a.sampleRate;
    const lim = a.createDynamicsCompressor(); lim.threshold.value = -14; lim.knee.value = 10; lim.ratio.value = 14; lim.attack.value = .004; lim.release.value = .25; lim.connect(a.destination); SND.out = lim;
    const m = a.createGain(); m.gain.value = soundOn ? .55 : 0; m.connect(lim);
    // room: short warm stereo tail, darker as it fades
    const n = sr * 2.4 | 0, b = a.createBuffer(2, n, sr);
    for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { const k = i / n; y += (Math.random() * 2 - 1 - y) * (.6 - .48 * k); d[i] = y * Math.pow(1 - k, 2.8); } }
    const v = a.createConvolver(); v.buffer = b; const vg = a.createGain(); vg.gain.value = .5; v.connect(vg); vg.connect(m);
    const nb = a.createBuffer(1, sr * 2, sr), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1; a.nb = nb;
    const ns = a.createBufferSource(); ns.buffer = nb; ns.loop = true;
    const bed = (type, fr, q, g) => { const f = a.createBiquadFilter(), e = a.createGain(); f.type = type; f.frequency.value = fr; f.Q.value = q; e.gain.value = g; ns.connect(f); f.connect(e); e.connect(m); e.f = f.frequency; return e; };
    const wg = bed('bandpass', 420, .5, .02); SND.sea = bed('lowpass', 620, .3, 0); SND.roll = bed('bandpass', 260, .9, 0); SND.hiss = bed('bandpass', 1500, 1.4, 0); SND.rush = bed('bandpass', 700, .6, 0); ns.start();
    const h = a.createOscillator(), hf = a.createBiquadFilter(), hg = a.createGain(); h.type = 'sawtooth'; h.frequency.value = 120; hf.type = 'lowpass'; hf.frequency.value = 300; hg.gain.value = 0; h.connect(hf); hf.connect(hg); hg.connect(m); h.start();
    const wave = p => a.createPeriodicWave(new Float32Array(p.length), new Float32Array(p));
    SND.waves = { keys: wave([0, 1, .42, .16, .1, .04, .025]), box: wave([0, 1, 0, .05, .22, 0, 0, .06]), pad: wave([0, 1, .3, .18, .06, .05]) };
    ac = a; master = m; verb = v; windG = wg; humG = hg;
  } catch (e) { }
}
function fin(src, ...nodes) { SND.voices++; src.onended = () => { SND.voices--; src.onended = null; for (const n of [src, ...nodes]) try { n.disconnect(); } catch (e) { } }; }
/* one oscillator, one filter, one gain: at = attack seconds, cut = filter as a multiple of the pitch */
function voice(f, t, d, g, w = 'keys', at = .008, wet = .5, cut = 6, det = 0) {
  if (SND.voices > 52 || !(f > 20 && f < 9000)) return;
  const o = ac.createOscillator(), l = ac.createBiquadFilter(), e = ac.createGain(), s = ac.createGain();
  if (SND.waves[w]) o.setPeriodicWave(SND.waves[w]); else o.type = w;
  o.frequency.value = f; o.detune.value = det; l.type = 'lowpass'; l.Q.value = .3; const top = Math.min(9000, f * cut); l.frequency.setValueAtTime(top, t); l.frequency.exponentialRampToValueAtTime(Math.max(120, Math.min(top, f * 1.6)), t + d * .5);
  e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + at); if (w === 'keys') e.gain.exponentialRampToValueAtTime(g * .42, t + at + .22); e.gain.exponentialRampToValueAtTime(.0001, t + Math.max(d, at + .3));
  s.gain.value = wet; o.connect(l); l.connect(e); e.connect(master); e.connect(s); s.connect(verb); o.start(t); o.stop(t + Math.max(d, at + .3) + .05); fin(o, l, e, s);
}
function tone(f, t, d, g, type = 'sine', wet = 1) { voice(f, t, d, g, type, Math.min(.02, d * .2), wet, 8); }
/* filtered noise that can sweep from fr to to */
function noise(d, g, fr, to = fr, at = .004, q = 1, wet = 0, t = ac.currentTime) {
  if (SND.voices > 60) return;
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), e = ac.createGain(); s.buffer = ac.nb; s.loop = true; f.type = 'bandpass'; f.Q.value = q; f.frequency.setValueAtTime(fr, t); f.frequency.exponentialRampToValueAtTime(to, t + d);
  e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + at); e.gain.exponentialRampToValueAtTime(.0001, t + Math.max(d, at + .02)); s.connect(f); f.connect(e); e.connect(master); if (wet) e.connect(verb); s.start(t, Math.random() * 1.5); s.stop(t + Math.max(d, at + .02) + .02); fin(s, f, e);
}
/* pitched slide: thumps, drips, birds */
function slide(a, b, t, d, g, wet = 0, at = .006) {
  if (SND.voices > 60) return;
  const o = ac.createOscillator(), e = ac.createGain(); o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + d); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(g, t + at); e.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(e); e.connect(master); if (wet) e.connect(verb); o.start(t); o.stop(t + d + .03); fin(o, e);
}
const deg = i => { const N = L.notes, n = N.length; return N[((i % n) + n) % n] * Math.pow(2, Math.floor(i / n)); };
const fold = (f, lo) => { while (f < lo) f *= 2; while (f >= lo * 2) f /= 2; return f; };
function sfx(k) {
  if (!ac || ac.state !== 'running') return;
  try {
    const t = ac.currentTime, R = Math.random;
    if (k === 'step') {
      SND.foot = -SND.foot; const v = .85 + R() * .3, p = SND.foot > 0 ? 1 : .88; let soft = false; try { soft = Math.abs(pl.p.y - L.ground(pl.p.x, pl.p.z)) < .3 && !!(L.grassy ? L.grassy(pl.p.x, pl.p.z) : 0); } catch (e) { }
      if (soft) { noise(.13, .075 * v, 2300 * p, 1100, .02, .7); slide(95 * p, 55, t, .08, .07 * v); }
      else { slide(150 * p, 70, t, .07, .13 * v); noise(.035, .1 * v, 1900 * p, 1200, .002, 1.2, L.id === 6 || L.id === 1); noise(.06, .035 * v, 750 * p, 500, .004, 1, 0, t + .045); }
    }
    if (k === 'jump' && pl.skate) { noise(.045, .3, 1300, 700, .001, 1.4, 1); slide(420, 150, t, .06, .2); noise(.03, .1, 2600, 2200, .001, 2, 0, t + .035); return; } // tail pop
    if (k === 'land' && pl.skate) { slide(140, 52, t, .13, .24); for (const [d, g] of [[0, .24], [.045, .16], [.1, .06]]) { noise(.04, g, 1700, 900, .001, 2.2, 0, t + d); slide(620, 380, t + d, .035, g * .4); } return; } // four wheels, two trucks
    if (k === 'land') { slide(120, 42, t, .2, .28); noise(.22, .16, 700, 220); }
    if (k === 'jump') { noise(.2, .07, 600, 1900, .05); slide(190, 300, t, .1, .03); }
    if (k === 'open') { noise(.07, .16, 1500, 500, .003, .8); slide(170, 80, t, .09, .12); noise(.55, .12, 350, 1300, .14, .8, 1, t + .03); }
    if (k === 'bounce') { slide(130, 420, t, .28, .16, 1); tone(deg(5), t + .06, .7, .07); tone(deg(7), t + .14, .8, .06); }
    if (k === 'crane') { [0, 2, 4, 5, 7].forEach((n, i) => voice(fold(deg(0), 440) * deg(n) / deg(0), t + i * .1, 2.2, .085 - i * .006, 'box', .004, .9, 9)); noise(.5, .02, 3000, 6500, .1, 2, 1); }
    if (k === 'door') { [0, 2, 4, 5, 7].forEach((n, i) => { const f = fold(deg(0), 130) * deg(n) / deg(0); voice(f, t + i * .12, 5.5, .06, 'pad', 1.4, .8, 6, i % 2 ? 6 : -6); voice(f * 2, t + 1.5 + i * .16, 3, .05, 'box', .005, .9); }); slide(50, 75, t, 3, .13, 0, 1.2); noise(2.6, .05, 250, 2400, 1.5, .7, 1); }
  } catch (e) { }
}
/* ---- what each place sounds like when nothing is happening ---- */
function ambient(id, t) {
  const R = Math.random, g = .5 + R() * .5;
  if (id === 1) { slide(2400, 2350, t, .05, .008 * g, 1); return 5 + R() * 9; }                             // a lamp ticks
  if (id === 2) { const f = 2500 + R() * 1300, n = 2 + (R() * 3 | 0); for (let i = 0; i < n; i++) slide(f * (1 + .1 * (i % 2)), f * (i % 2 ? .8 : 1.22), t + i * .15, .1, .013 * g, 1, .02); return 2.5 + R() * 6; }
  if (id === 3) { noise(4.5, .05 * g, 300, 800, 2, 1.6, 1); return 5 + R() * 6; }
  if (id === 4) { if (R() < .5) tone(deg(10 + (R() * 5 | 0)), t, 2.5, .01, 'sine', 1); else { const f = 1900 + R() * 500; slide(f, f * 1.2, t, .16, .009 * g, 1, .04); slide(f * 1.1, f * .85, t + .2, .24, .009 * g, 1, .04); } return 3 + R() * 6; }
  if (id === 5) { SND.sea.gain.setTargetAtTime(.09 + .05 * g, t, 1.3); SND.sea.gain.setTargetAtTime(.022, t + 3.4, 1.7); noise(3.4, .018 * g, 2600, 1100, 1.2, .5, 0, t + 2.2); return 7.5 + R() * 3; }
  if (id === 6) { const f = 700 + R() * 700; slide(f, f * 1.9, t, .09, .05 * g, 1); if (R() < .4) slide(f * 1.3, f * 2.3, t + .17, .07, .025 * g, 1); return 1.4 + R() * 4; }
  if (id === 7) {
    if (R() < .1) { [0, 2, 1, -1].forEach((n, i) => voice(fold(deg(0), 330) * deg(n) / deg(0), t + i * .85, 3.2, .022, 'box', .01, 1)); return 9; } // the far bell
    for (let i = 0; i < 9; i++) noise(.3, .011 * g * Math.sin((i + 1) / 10 * Math.PI), 4700, 5100, .12, 7, 0, t + i * .28); return 4 + R() * 4;
  }
  if (id === 8) { const f = 4000 + R() * 500; for (let i = 0; i < 3; i++) slide(f, f * .985, t + i * .065, .055, .011 * g, 1, .015); return .7 + R() * 1.6; }
  return 6;
}
/* four-bar waltz phrases, remembered per world, played as A A' B A' */
function phrases(id) {
  let s = id * 7919 + 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, S = SCORE[id] || SCORE[1];
  const mk = o => { const p = Array(24).fill(null); let d = o; for (const [i, w] of [[0, 1], [2, .4], [4, .75], [5, .35], [6, 1], [10, .6], [12, 1], [14, .5], [16, .7], [17, .35], [18, 1.2]]) if (r() < w * S.d * 1.25) { p[i] = d; d += [-2, -1, -1, 1, 1, 2][r() * 6 | 0]; d = Math.max(0, Math.min(8, d)); } if (p[0] == null) p[0] = o; return p; };
  r(); return [mk(4), mk(6)];
}
function beat(q, t) {
  const S = SCORE[L.id] || SCORE[1], bar = q / 6 | 0, i = q % 6, root = S.prog[bar % 4], base = fold(L.notes[0], 196) / L.notes[0], hum = () => .88 + Math.random() * .24, late = Math.random() * .014;
  if (i === 0) {
    for (const [n, x] of [0, 2, 4].entries()) voice(fold(deg(root + x), 185), t, S.s * 9, .026, 'pad', S.s * 2.5, .7, 4, n * 7 - 7);
    voice(fold(deg(root), 65), t, S.s * 5, .085, 'sine', .02, .1);
  }
  const rest = bar % 20 > 17; // breathe at the end of every long verse
  const a = S.arp[i]; if (a >= 0 && !(rest && i > 3) && (i === 0 || Math.random() < .88)) voice(deg(root + a * 2) * base / (root + a * 2 > 6 ? 2 : 1), t + late, 2.2, .05 * hum() * [1, .55, .8, .55, .72, .5][i], 'keys', .008, .4, 5);
  if (bar % 20 < 2 || rest) return; // let the chords arrive first
  const vb = bar % 20 - 2, part = (vb >> 2) % 4, j = (vb % 4) * 6 + i; let m = SND.ph[part === 2 ? 1 : 0][j]; if (m == null) return;
  if (part % 2 && j > 13) m += Math.random() < .5 ? 1 : -1; if (j && Math.random() < .1) return;
  const f = deg(m) * base * (S.lead === 'box' ? 2 : 1); voice(f, t + late, S.lead === 'box' ? 2.4 : 2.8, (S.lead === 'box' ? .042 : .075) * hum(), S.lead, .006, .8, 7);
  if (part === 3 && j === 0) voice(f * 2, t + late + .03, 2, .014, 'box', .006, 1);
}
function music(t) {
  if (!ac || ac.state !== 'running' || !L || !L.notes) return;
  try {
    const now = ac.currentTime, id = L.id, title = mode === 'title', high = id === 3 ? 1.5 : id === 1 || id === 6 ? .5 : 1;
    windG.gain.setTargetAtTime(.016 * high + Math.min(.16, pl.v.length() * (pl.ground ? .001 : .006)) + (pl.wind ? .06 : 0), now, .3);
    humG.gain.setTargetAtTime(L.hum && !title ? .018 : 0, now, .5);
    const v = Math.max(0, Math.min(44, +pl.hs || Math.hypot(pl.v.x, pl.v.z) || 0)) / 44, on = pl.skate && !title, roll = on && pl.ground && v > .01 ? 1 : 0;
    SND.roll.gain.setTargetAtTime(roll * (.05 + .3 * Math.sqrt(v)) * Math.min(1, v * 12), now, roll ? .06 : .03); SND.roll.f.setTargetAtTime(170 + 520 * v, now, .1);
    SND.hiss.gain.setTargetAtTime(roll * .07 * v, now, roll ? .08 : .03); SND.hiss.f.setTargetAtTime(1100 + 2200 * v, now, .1);
    SND.rush.gain.setTargetAtTime(on ? .2 * v * v : 0, now, .25); SND.rush.f.setTargetAtTime(420 + 900 * v, now, .3);
    if (SND.world !== id) { SND.world = id; SND.step = 0; SND.ph = phrases(id); nextN = now + .5; SND.amb = now + 2; SND.sea.gain.cancelScheduledValues(now); SND.sea.gain.setTargetAtTime(id === 5 ? .03 : 0, now, .6); }
    if (now >= SND.amb) SND.amb = now + ambient(id, now + .02);
    if (nextN < now - .3) nextN = now + .05; // the tab slept: carry on, never catch up in a burst
    if (now + .12 >= nextN) { beat(SND.step++, Math.max(now, nextN)); nextN += (SCORE[id] || SCORE[1]).s; }
  } catch (e) { }
}
