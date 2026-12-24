// All sound is synthesised here: engines from firing orders, a turbine, tyres, wind, menus and music.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v
let C, out, sfx, eng, mus, verb, noiseB
export const vol = { master: .8, sfx: 1, engine: .9, music: .55 }
const noise = (sec = 2) => { const b = C.createBuffer(1, C.sampleRate * sec, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b }
export function start() {
  if (C) { if (C.state === 'suspended') C.resume(); return true } const A = window.AudioContext || window.webkitAudioContext; if (!A) return false
  C = new A({ latencyHint: 'interactive' }); const lim = C.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 8; lim.attack.value = .003; lim.release.value = .16; out = C.createGain(); out.connect(lim).connect(C.destination); sfx = C.createGain(); eng = C.createGain(); mus = C.createGain(); for (const g of [sfx, eng, mus]) g.connect(out); noiseB = noise(2)
  verb = C.createConvolver(); const n = C.sampleRate * 2.4, ir = C.createBuffer(2, n, C.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const t = i / n; lp += ((Math.random() * 2 - 1) - lp) * (.55 - .45 * t); d[i] = lp * Math.pow(1 - t, 3.2) } } verb.buffer = ir; const vg = C.createGain(); vg.gain.value = .55; verb.connect(vg).connect(mus); volumes(); return true
}
export function volumes() { if (!C) return; const t = C.currentTime; out.gain.setTargetAtTime(vol.master, t, .05); sfx.gain.setTargetAtTime(vol.sfx * .8, t, .05); eng.gain.setTargetAtTime(vol.engine * .7, t, .05); mus.gain.setTargetAtTime(vol.music * .6, t, .1) }
export const ctx = () => C

// ---- engines. fire: crank degrees of each firing in 720; bank: which pipe; amp: per-cylinder strength
const ENG = {
  hachi: { fire: [0, 180, 360, 540], bank: [0, 0, 0, 0], amp: [1, .9, 1.02, .94], res: [[210, .9], [520, .8], [1250, .55], [2700, .32]], dec: 34, rough: .22, drive: 2.2, a: [1300, 3000, 5200, 7600], gain: 1.0 },
  hellbender: { fire: [0, 90, 180, 270, 360, 450, 540, 630], bank: [0, 1, 1, 0, 1, 0, 0, 1], amp: [1, .82, 1.1, .78, .95, 1.12, .8, 1], res: [[78, 1.3], [165, 1], [390, .55], [980, .24]], dec: 20, rough: .30, drive: 2.9, a: [750, 1800, 3300, 5500], gain: .85 },
  keiler: { fire: [0, 144, 288, 432, 576], bank: [0, 0, 0, 0, 0], amp: [1, .72, 1.14, .84, 1.05], res: [[150, 1], [410, 1], [880, .7], [1900, .4]], dec: 30, rough: .28, drive: 3.0, a: [1300, 3000, 5200, 7900], gain: .95 },
  tempesta: { fire: Array.from({ length: 12 }, (_, i) => i * 60), bank: Array.from({ length: 12 }, (_, i) => i % 2), amp: Array.from({ length: 12 }, (_, i) => 1 + .10 * Math.sin(i * 2.4)), res: [[310, .9], [760, 1], [1650, .85], [3400, .5]], dec: 52, rough: .15, drive: 2.0, a: [1500, 3600, 6200, 9000], gain: 1.5 },
  poules: { fire: [0, 360], bank: [0, 0], amp: [1, .84], res: [[185, 1], [455, .85], [1150, .6], [2500, .36]], dec: 30, rough: .34, drive: 2.5, a: [1300, 2900, 4900, 7000], gain: 1.4 },
  perihel: { fire: [0, 90, 180, 270, 360, 450, 540, 630], bank: [0, 1, 0, 1, 0, 1, 0, 1], amp: [1, .9, 1.06, .92, 1, .88, 1.05, .95], res: [[235, 1], [610, 1.1], [1350, .85], [2900, .45]], dec: 40, rough: .18, drive: 2.5, a: [1400, 3300, 5700, 8300], gain: 1.18 },
  // steam: four soft exhaust beats per turn of the wheels, mostly breath
  loyly: { fire: [0, 180, 360, 540], bank: [0, 1, 0, 1], amp: [1, .80, .94, .74], res: [[105, 1.2], [290, 1], [880, .9], [2300, .75]], dec: 20, rough: .30, air: 2.6, w: .042, drive: 1.9, a: [240, 760, 1700, 3200], gain: 1.7, scale: 2, min: 150 },
  // four cylinders, two carburettors and no roof to keep it in
  wren: { fire: [0, 180, 360, 540], bank: [0, 1, 1, 0], amp: [1, .86, .97, .82], res: [[160, 1.15], [405, 1], [980, .72], [2250, .42]], dec: 28, rough: .30, drive: 2.4, a: [1150, 2500, 4200, 6100], gain: 1.12 },
  // five cylinders, heard from the next room
  lagom: { fire: [0, 144, 288, 432, 576], bank: [0, 1, 0, 1, 0], amp: [1, .90, 1.03, .88, .97], res: [[132, 1.2], [335, .9], [760, .42], [1700, .18]], dec: 28, rough: .15, drive: 1.8, a: [1000, 2300, 3900, 5800], gain: .92 },
  // two very small cylinders in a great hurry, and the fan out of a rice dryer
  yon: { fire: [0, 360], bank: [0, 1], amp: [1, .88], res: [[245, 1.05], [590, .95], [1420, .62], [3000, .34]], dec: 32, rough: .26, drive: 2.5, a: [1500, 3200, 5500, 7800], gain: 1.3 },
  // twelve voices, very even, with nothing in the score above mezzo-forte
  notturno: { fire: Array.from({ length: 12 }, (_, i) => i * 60), bank: Array.from({ length: 12 }, (_, i) => i % 2), amp: Array.from({ length: 12 }, (_, i) => 1 + .035 * Math.sin(i * 2.4)), res: [[182, 1.25], [455, 1.05], [1010, .62], [2250, .24]], dec: 46, rough: .08, drive: 1.6, a: [1150, 2700, 4900, 7200], gain: 1.3 },
  // the Baptist again, indoors
  homestead: { fire: [0, 90, 180, 270, 360, 450, 540, 630], bank: [0, 1, 1, 0, 1, 0, 0, 1], amp: [1, .80, 1.12, .76, .94, 1.14, .78, 1], res: [[64, 1.4], [138, 1.1], [330, .62], [870, .30]], dec: 20, rough: .33, drive: 3.2, a: [680, 1600, 3000, 5200], gain: .86 },
  // a small four with sixteen valves and something to prove
  frischling: { fire: [0, 180, 360, 540], bank: [0, 0, 0, 0], amp: [1, .84, 1.04, .90], res: [[190, 1.05], [470, 1], [1120, .80], [2600, .40]], dec: 32, rough: .24, drive: 2.6, a: [1350, 3000, 5000, 7100], gain: 1.05 },
  // two cylinders that used to turn the churn
  coppetta: { fire: [0, 360], bank: [0, 1], amp: [1, .92], res: [[205, 1.1], [520, 1.05], [1180, .52], [2350, .22]], dec: 26, rough: .38, drive: 2.2, a: [1300, 2800, 4800, 6900], gain: 1.35 },
  // the Wren's engine, with a lid on
  rook: { fire: [0, 180, 360, 540], bank: [0, 1, 1, 0], amp: [1, .88, .97, .84], res: [[138, 1.3], [350, 1.05], [820, .60], [1900, .28]], dec: 27, rough: .28, drive: 2.3, a: [1150, 2500, 4200, 6200], gain: 1.08 },
  // six in a row, in slippers
  follower: { fire: [0, 120, 240, 360, 480, 600], bank: [0, 0, 0, 0, 0, 0], amp: [1, .95, 1.03, .96, 1.02, .94], res: [[104, 1.35], [262, 1], [610, .46], [1450, .18]], dec: 27, rough: .10, drive: 1.8, a: [850, 1900, 3400, 5200], gain: .98 },
  // behind you, and behind a good deal of felt
  orbita: { fire: [0, 180, 360, 540], bank: [0, 1, 0, 1], amp: [1, .93, 1.02, .95], res: [[158, 1.1], [390, .95], [900, .48], [2100, .20]], dec: 30, rough: .13, drive: 2.0, a: [1200, 2700, 4600, 6600], gain: .95 },
  seigusti: { fire: [0, 110, 240, 350, 480, 590], bank: [0, 1, 0, 1, 0, 1], amp: [1, .85, 1.05, .8, 1, .9], res: [[170, 1], [440, .85], [1080, .55], [2300, .3]], dec: 32, rough: .22, drive: 2.3, a: [1200, 2800, 4800, 7100], gain: .9 },
}
const loops = new Map()
function loop(id, rpm, load) {
  const k = id + rpm + load; if (loops.has(k)) return loops.get(k); const E = ENG[id], sr = Math.min(C.sampleRate, 48000), T = 120 / rpm, cyc = Math.max(6, Math.round(.62 / T)), n = Math.round(cyc * T * sr), pipes = [new Float32Array(n), new Float32Array(n)]; let seed = 11 + rpm; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (let c = 0; c < cyc; c++) E.fire.forEach((deg, i) => {
    const t0 = (c + deg / 720 + (R() - .5) * .006) * T * sr, a = E.amp[i] * (1 + (R() - .5) * E.rough) * (load ? 1 : .38), w = Math.min(T * sr / E.fire.length * 1.6, sr * (E.w || .012)) | 0, air = (E.air || 1) * E.rough * 2, p = pipes[E.bank[i]]
    for (let j = 0; j < w; j++) { const x = j / w, q = (t0 + j) | 0, env = Math.pow(1 - x, 2.2); p[((q % n) + n) % n] += a * env * (Math.sin(x * Math.PI * (load ? 2.6 : 1.8)) + (R() - .5) * (load ? .55 : .8) * air) }
  })
  const o = new Float32Array(n) // pipe resonances: two passes so the loop is seamless
  pipes.forEach((p, b) => E.res.forEach(([f, g], ri) => { const F = f * (1 + b * .06), r = Math.exp(-Math.PI * (F / (ri < 2 ? 3.2 : 4.5)) / sr), c1 = 2 * r * Math.cos(2 * Math.PI * F / sr), c2 = -r * r; let y1 = 0, y2 = 0; const G = g * (1 - r) * 2.2 * (load || ri < 2 ? 1 : .4); for (let pass = 0; pass < 2; pass++) for (let i = 0; i < n; i++) { const y = p[i] + c1 * y1 + c2 * y2; y2 = y1; y1 = y; if (pass) o[i] += (y - y2) * .5 * G + p[i] * .05 } }))
  let m = 0, dc = 0; for (let i = 0; i < n; i++) dc += o[i]; dc /= n; for (let i = 0; i < n; i++) m = Math.max(m, Math.abs(o[i] - dc)); const buf = C.createBuffer(1, n, sr), d = buf.getChannelData(0), dv = E.drive * (load ? 1 : .7); for (let i = 0; i < n; i++) d[i] = Math.tanh((o[i] - dc) / m * dv) / Math.tanh(dv) * .8; loops.set(k, buf); return buf
}
// clockwork: short metallic knocks laid out over a loop. at = [time, level, pitch]
const knocks = (sec, at) => { const sr = C.sampleRate, n = Math.round(sec * sr), b = C.createBuffer(1, n, sr), d = b.getChannelData(0); for (const [t, l, f] of at) for (let i = 0; i < sr * .05; i++) { const x = i / sr; d[(Math.round(t * sr) + i) % n] += l * (Math.exp(-x * 240) * Math.sin(6.283 * f * x) + .55 * Math.exp(-x * 420) * Math.sin(6.283 * f * 2.63 * x) + .35 * Math.exp(-x * 900) * (Math.random() * 2 - 1)) } return b }
const clicks = n => knocks(.4, Array.from({ length: n }, (_, i) => [i * .4 / n, i % 4 ? .62 : .9, i % 2 ? 2100 : 1850]))
const src = (b, d, rate = 1) => { const s = C.createBufferSource(); s.buffer = b; s.loop = true; s.playbackRate.value = rate; s.connect(d); s.start(0, Math.random() * b.duration); return s }
const G = (v, d) => { const g = C.createGain(); g.gain.value = v; if (d) g.connect(d); return g }, F = (type, f, q, d) => { const b = C.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; if (d) b.connect(d); return b }
const ap = (p, v, tc = .03) => p.setTargetAtTime(v, C.currentTime, tc)

export class EngineVoice {
  constructor(id, main = true) {
    this.id = id; this.main = main; this.pan = C.createStereoPanner(); this.pan.connect(eng); this.g = G(0, this.pan); this.src = []
    if (id === 'approach') { // turbine: roar, howl, spool whine
      this.lp = F('lowpass', 900, .5, this.g); this.roar = G(0, this.lp); this.src.push(src(noiseB, this.roar, .55)); this.hw = F('bandpass', 260, 2.2, this.g); this.hg = G(0, this.hw); this.src.push(src(noiseB, this.hg, .8)); this.wg = G(0, this.g); this.osc = [1, 1.503, 2.01].map((r, i) => { const o = C.createOscillator(); o.type = i ? 'sine' : 'triangle'; o.connect(G([.5, .3, .2][i], this.wg)); o.start(); this.src.push(o); return [o, r] }); return
    }
    if (id === 'huitjours') { // the escapement ticks, the train purrs, the ratchet answers the brakes, the spring hums
      this.tk = G(0, this.g); this.src.push(src(this.b1 = knocks(.4, [[0, .9, 3300], [.011, .5, 2700], [.2, .8, 2500], [.212, .45, 2050]]), this.tk)); this.tg = G(0, F('lowpass', 3800, .5, this.g)); this.ts = src(clicks(10), this.tg); this.rg = G(0, F('highpass', 900, .6, this.g)); this.rs = src(clicks(12), this.rg); this.src.push(this.ts, this.rs)
      this.hg = G(0, this.g); this.osc = [[1, 'triangle', .6], [2.98, 'sine', .28], [7.1, 'sine', .07]].map(([r, w, l]) => { const o = C.createOscillator(); o.type = w; o.connect(G(l, this.hg)); o.start(); this.src.push(o); return [o, r] }); return
    }
    const E = this.E = ENG[id]; this.lp = F('lowpass', 6000, .6, this.g); this.an = main ? E.a : [E.a[1], E.a[3]]; this.on = []; this.off = []
    for (const a of this.an) { const g1 = G(0, this.lp), s1 = src(loop(id, a, 1), g1); this.on.push([g1, s1, a]); this.src.push(s1); if (main) { const g0 = G(0, this.lp), s0 = src(loop(id, a, 0), g0); this.off.push([g0, s0, a]); this.src.push(s0) } }
    if (main && id === 'loyly') { this.sg = G(0, F('highpass', 2400, .5, this.g)); this.src.push(src(noiseB, this.sg, 1)) } // the boiler, breathing
    if (main && (id === 'keiler' || id === 'tempesta' || id === 'perihel' || id === 'lagom' || id === 'yon' || id === 'homestead' || id === 'orbita')) { this.wg = G(0, this.g); this.wo = C.createOscillator(); this.wo.type = 'sine'; this.wo.connect(this.wg); this.wo.start(); this.src.push(this.wo) }
  }
  update(v, gain = 1, pan = 0, dop = 1, muffle = 0) {
    const S = v.spec, th = v.shiftT > 0 ? .1 : v.throttle; ap(this.g.gain, gain * (this.E?.gain ?? 1), .04); ap(this.pan.pan, clamp(pan, -.9, .9), .05)
    if (this.id === 'approach') { const s = v.spool; ap(this.roar.gain, .10 + s * s * 1.5); ap(this.lp.frequency, 300 + s * 2600); ap(this.hw.frequency, 160 + s * 420); ap(this.hg.gain, .3 + s * 2.2); ap(this.wg.gain, .05 + s * .09); for (const [o, r] of this.osc) ap(o.frequency, (380 + s * 2300) * r * dop, .05); return }
    if (this.id === 'huitjours') { const s = v.speed, b = v.brake * clamp(s / 10, 0, 1); ap(this.tk.gain, this.main ? .34 - .16 * clamp(s / 40, 0, 1) : .12); ap(this.ts.playbackRate, (.12 + s / 13) * dop); ap(this.tg.gain, clamp(s / 9, 0, 1) * (.10 + .20 * th)); ap(this.rs.playbackRate, (.35 + s / 20) * dop); ap(this.rg.gain, b * .42, .02); ap(this.hg.gain, .02 * clamp(s / 8, 0, 1) + .19 * th * (.35 + .65 * v.boost), .05); for (const [o, r] of this.osc) ap(o.frequency, (58 + s * 3.1 + 16 * th * v.boost) * r * dop, .05); return }
    const rpm = Math.max(this.E.min || 500, v.rpm * (this.E.scale || 1)) * dop, A = this.an; if (this.sg) ap(this.sg.gain, .012 + .05 * th * (.3 + v.boost) + .03 * v.boost * v.boost, .06); let i = 0; while (i < A.length - 2 && rpm > A[i + 1]) i++; const x = clamp((Math.log(rpm) - Math.log(A[i])) / (Math.log(A[i + 1]) - Math.log(A[i])), 0, 1)
    const set = (L, k) => L.forEach(([g, s, a], j) => { const w = j === i ? Math.cos(x * Math.PI / 2) : j === i + 1 ? Math.sin(x * Math.PI / 2) : 0; ap(g.gain, w * k, .025); s.playbackRate.setTargetAtTime(clamp(rpm / a, .25, 3.2), C.currentTime, .018) })
    const n = v.rpm / S.redline; set(this.on, (.22 + .78 * th) * (.55 + .5 * n)); set(this.off, (1 - th) * (.42 + .35 * n)); ap(this.lp.frequency, (900 + 7200 * (.25 + .75 * th) * (.3 + n)) * (1 - muffle * .6), .05)
    if (this.wo) { if (this.id === 'keiler') { ap(this.wo.frequency, 2600 + v.boost * 5200, .08); ap(this.wg.gain, v.boost * .035, .08); if (this.pb > .55 && th < .25 && !this.bov) { hiss(.32, 2400, .5); this.bov = 1 } if (th > .5) this.bov = 0; this.pb = Math.max(v.boost, (this.pb || 0) * .97) } else if (this.id === 'lagom' || this.id === 'orbita') { ap(this.wo.frequency, 3100 + v.boost * 2600, .1); ap(this.wg.gain, v.boost * .010, .1) } else if (this.id === 'yon') { ap(this.wo.frequency, 1300 + v.rpm * .30, .05); ap(this.wg.gain, .004 + .018 * th * n, .06) } else if (this.id === 'homestead') { ap(this.wo.frequency, 260 + v.rpm * .24, .05); ap(this.wg.gain, .008 + .040 * th * (.3 + n), .06) } else if (this.id === 'perihel') { ap(this.wo.frequency, 420 + v.rpm * .29, .05); ap(this.wg.gain, .008 + .020 * n, .1) } else { ap(this.wo.frequency, 700 + v.speed * 46, .05); ap(this.wg.gain, .012 + .022 * th, .1) } }
  }
  stop() { const t = C.currentTime; this.g.gain.setTargetAtTime(0, t, .08); setTimeout(() => { this.src.forEach(s => { try { s.stop() } catch { /* already stopped */ } }); this.pan.disconnect() }, 500) }
}
// ---- road, tyre and air beds for the player's car
export class RoadVoice {
  constructor() { this.src = []; const mk = (type, f, q, r = 1) => { const g = G(0, sfx), b = F(type, f, q, g); this.src.push(src(noiseB, b, r)); return [g, b] }; this.wind = mk('bandpass', 700, .5); this.roll = mk('lowpass', 180, .7, .7); this.grass = mk('bandpass', 420, .8, .5); this.scr = mk('bandpass', 2600, 2.5, 1.3)
    this.sq = G(0, sfx); const sb = F('bandpass', 1050, 5, this.sq); this.so = [812, 1069].map(f => { const o = C.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.connect(G(.10, sb)); o.start(); this.src.push(o); return o }); this.src.push(src(noiseB, G(.55, sb), .9)); this.sb = sb }
  update(v, wet) { const s = v.speed / 60; ap(this.wind[0].gain, s * s * (v.spec.open ? .62 : .30)); ap(this.wind[1].frequency, 400 + v.speed * 14); ap(this.roll[0].gain, Math.min(1, v.speed / 22) * (v.surface === 1 ? 1.5 : .5) * (v.air ? 0 : 1)); ap(this.roll[1].frequency, v.surface === 1 ? 320 : 150); ap(this.grass[0].gain, v.surface === 2 ? Math.min(1, v.speed / 14) * .9 : 0); ap(this.scr[0].gain, v.scrape * .35)
    const sl = Math.max(Math.abs(v.slipF) - 1.0, (Math.abs(v.slipR) - .95) * 1.2, v.spin * .9 - .1, v.lockF * 1.2, v.hand && v.speed > 4 ? .5 : 0), k = v.air || v.surface === 2 ? 0 : clamp(sl * .8, 0, .7) * clamp(v.speed / 9, 0, 1); ap(this.sq.gain, k * (wet ? .16 : .42), .05); const f = 880 + 260 * Math.min(1.5, Math.abs(v.slipR)) + Math.sin(performance.now() * .013) * 30; ap(this.sb.frequency, f); ap(this.so[0].frequency, f * .8); ap(this.so[1].frequency, f * 1.03) }
  stop() { for (const g of [this.wind[0], this.roll[0], this.grass[0], this.scr[0], this.sq]) g.gain.setTargetAtTime(0, C.currentTime, .06); setTimeout(() => this.src.forEach(s => { try { s.stop() } catch { /* already stopped */ } }), 400) }
}
// ---- the coast: waves on the seaward side, gulls near the water, cicadas in the hills, San Gelasio's bells, and a stone gallery that answers back
export class CoastVoice {
  constructor(T, dawn) {
    this.T = T; this.src = []; this.dawn = dawn; this.pan = C.createStereoPanner(); this.pan.connect(sfx); this.sea = G(0, this.pan); this.src.push(src(noiseB, F('lowpass', 620, .4, this.sea), .42)); this.wash = G(0, this.pan); this.src.push(src(noiseB, F('bandpass', 1900, .5, this.wash), .8))
    this.cic = G(0, sfx); this.am = G(.5, this.cic); this.src.push(src(noiseB, F('bandpass', 5200, 9, this.am), 1)); const o = C.createOscillator(), d = G(.5, this.am.gain); o.type = 'square'; o.frequency.value = 17; o.connect(d); o.start(); this.src.push(o)
    this.echo = G(0, out); const d1 = C.createDelay(.3), d2 = C.createDelay(.3), fb = G(.46), lp = F('lowpass', 2300, .5, this.echo); this.send = G(1, d1); d1.delayTime.value = .043; d2.delayTime.value = .071; d1.connect(d2).connect(fb).connect(d1); d1.connect(lp); d2.connect(lp); eng.connect(this.send); this.t = 0; this.gull = 2; this.bell = 6; this.strokes = 0
  }
  update(dt, cam, i, quiet = 1) { // cam: camera; i: road node the car is on
    const D = this.T.data, e = cam.matrixWorld.elements, S = D.shore[Math.min(D.shore.length - 1, i >> 3)], [ga, gb] = D.gallery, x = cam.position.x, y = cam.position.y, z = cam.position.z, near = quiet / (1 + (S[0] * S[0] + y * y * 1.6) / 2600), T = this.T, face = e[0] * T.tz[i] - e[2] * T.tx[i]; this.t += dt
    const roll = .62 + .38 * Math.sin(this.t * .72) * Math.sin(this.t * .27 + 1); ap(this.sea.gain, near * .62 * roll, .2); ap(this.wash.gain, near * near * .20 * Math.max(0, Math.sin(this.t * .72 - .9)), .25); ap(this.pan.pan, clamp(S[1] * face * .75, -.8, .8), .15); ap(this.cic.gain, this.dawn ? 0 : quiet * .030 * clamp((y - 12) / 30, 0, 1), .5)
    const ins = i >= ga && i <= gb ? 1 : 0; ap(this.echo.gain, ins * .55, ins ? .06 : .18)
    if ((this.gull -= dt) < 0) { this.gull = 2.5 + Math.random() * 7; if (near > .12) this.cry(near, Math.random() * 1.6 - .8) }
    const b = D.bell, dx = b[0] - x, dz = b[2] - z, db = Math.hypot(dx, dz, b[1] - y) || 1; if ((this.bell -= dt) < 0) { if (!this.strokes) this.strokes = 3 + (Math.random() * 4 | 0); this.bell = --this.strokes ? 1.45 : 34 + Math.random() * 20; if (db < 420) this.toll(quiet * .34 / (1 + db * db / 9000), clamp((dx * e[0] + dz * e[2]) / db, -.9, .9)) }
  }
  cry(k, pan) { const p = C.createStereoPanner(); p.pan.value = pan; p.connect(sfx); const n = 2 + Math.random() * 3 | 0, f0 = 1050 + Math.random() * 350; for (let j = 0; j < n; j++) { const t = C.currentTime + j * (.24 + Math.random() * .05), o = C.createOscillator(), a = G(0, F('bandpass', 1900, 1.1, p)); o.type = 'sawtooth'; o.frequency.setValueAtTime(f0 * .8, t); o.frequency.linearRampToValueAtTime(f0 * 1.35, t + .05); o.frequency.exponentialRampToValueAtTime(f0 * .72, t + .21); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(.05 * k + .006, t + .03); a.gain.exponentialRampToValueAtTime(.0006, t + .22); o.connect(a); o.start(t); o.stop(t + .25) } setTimeout(() => p.disconnect(), 3000) }
  toll(g, pan) { const p = C.createStereoPanner(), t = C.currentTime; p.pan.value = pan; p.connect(sfx); for (const [r, a, l] of [[.5, .5, 3.6], [1, 1, 2.6], [1.19, .6, 1.9], [1.5, .35, 1.4], [2, .5, 1.1], [2.74, .22, .6], [4.1, .10, .3]]) { const o = C.createOscillator(), q = G(0, p); o.frequency.value = 392 * r; o.connect(q); q.gain.setValueAtTime(0, t); q.gain.linearRampToValueAtTime(g * a * .4, t + .006); q.gain.exponentialRampToValueAtTime(.0004, t + l); o.start(t); o.stop(t + l + .05) } setTimeout(() => p.disconnect(), 4500) }
  mute(on) { if (on) for (const g of [this.sea, this.wash, this.cic, this.echo]) ap(g.gain, 0, .1) }
  stop() { this.mute(true); try { eng.disconnect(this.send) } catch { /* never connected */ } setTimeout(() => { this.src.forEach(s => { try { s.stop() } catch { /* already stopped */ } }); this.pan.disconnect(); this.cic.disconnect(); this.echo.disconnect(); this.send.disconnect() }, 900) }
}
// ---- one-shots
export function hiss(len = .2, f = 3000, g = .4, type = 'bandpass') { if (!C) return; const t = C.currentTime, a = G(0, sfx), b = F(type, f, .9, a), s = C.createBufferSource(); s.buffer = noiseB; s.connect(b); a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(.001, t + len); b.frequency.exponentialRampToValueAtTime(f * .45, t + len); s.start(t, Math.random()); s.stop(t + len) }
export function tone(f, len = .12, g = .2, type = 'sine', when = 0, bus = sfx) { if (!C) return; const t = C.currentTime + when, a = G(0, bus), o = C.createOscillator(); o.type = type; o.frequency.value = f; o.connect(a); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .006); a.gain.exponentialRampToValueAtTime(.0008, t + len); o.start(t); o.stop(t + len + .02) }
export const thump = k => { if (!C) return; hiss(.18 + k * .2, 700 + 900 * k, .35 + .6 * k, 'lowpass'); tone(70 + 30 * Math.random(), .2, .6 * k + .15, 'triangle') }
export const shift = up => { if (C) { hiss(.05, 1600, .16); tone(up ? 190 : 150, .05, .12, 'square') } }
export const pop = () => { if (C) { hiss(.09, 900, .55, 'lowpass'); tone(95, .08, .4, 'square') } }
export const ui = { move: () => tone(1320, .035, .035, 'sine'), ok: () => { tone(660, .09, .07); tone(990, .16, .06, 'sine', .045) }, back: () => tone(440, .10, .06), no: () => { tone(196, .14, .08, 'triangle') }, cash: () => { [880, 1175, 1568].forEach((f, i) => tone(f, .28, .07, 'sine', i * .07)) }, gavel: () => { hiss(.06, 1200, .7, 'lowpass'); tone(240, .09, .5, 'triangle'); tone(150, .14, .35, 'triangle', .01) }, light: go => tone(go ? 1046 : 523, go ? .7 : .22, .2, 'triangle'), stamp: () => { hiss(.05, 500, .6, 'lowpass'); tone(110, .08, .4) } }
const CHIME = [[72, 1], [76, 1], [79, 1], [84, 2], [79, 1], [84, 3], [81, 1], [84, 1], [81, 1], [79, 3]]
let hornT = 0
// Rolf, who rides in the back of the Lagom
const bark = when => { const t = C.currentTime + when, a = G(0, sfx), b = F('bandpass', 720, 1.1, a), o = C.createOscillator(), n = C.createBufferSource(); o.type = 'sawtooth'; o.frequency.setValueAtTime(250, t); o.frequency.linearRampToValueAtTime(430, t + .035); o.frequency.exponentialRampToValueAtTime(170, t + .15); b.frequency.setValueAtTime(520, t); b.frequency.linearRampToValueAtTime(1150, t + .04); b.frequency.exponentialRampToValueAtTime(420, t + .16); n.buffer = noiseB; n.connect(G(.35, b)); o.connect(b); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(.55, t + .014); a.gain.exponentialRampToValueAtTime(.001, t + .19); for (const s of [o, n]) { s.start(t); s.stop(t + .22) } }
export function horn(id) { if (!C || C.currentTime < hornT) return
  if (id === 'huitjours') { // a quarter repeater: strikes the hour, then the quarters
    const D = new Date(), h = D.getHours() % 12 || 12, q = Math.floor(D.getMinutes() / 15), bell = (f, w) => { tone(f, .9, .13, 'sine', w); tone(f * 2.76, .35, .05, 'sine', w); tone(f * 5.4, .10, .025, 'sine', w) }; let w = 0; for (let i = 0; i < h; i++, w += .15) bell(659, w); w += .12; for (let i = 0; i < q; i++, w += .30) { bell(988, w); bell(659, w + .12) } hornT = C.currentTime + w + .3; return }
  if (id === 'wren') { [587, 740].forEach(f => tone(f, .20, .09, 'square')); for (let i = 0; i < 7; i++) tone(i % 2 ? 3300 : 4100, .05, .05, 'sine', .26 + i * .055); hornT = C.currentTime + .7; return }
  if (id === 'yon') { for (let r = 0; r < 2; r++) for (let i = 0; i < 7; i++) { const w = r * .34 + i * .032; tone(2093, .42, .055 * (1 - i * .08), 'sine', w); tone(3322, .24, .03, 'sine', w); tone(5588, .09, .015, 'sine', w) } hornT = C.currentTime + .8; return } // the bell of 1951
  if (id === 'notturno') { let w = 0; for (const [m, d] of [[76, 1], [76, 1], [79, 3], [76, 1], [76, 1], [79, 3], [76, 1], [79, 1], [84, 2], [83, 2], [81, 2], [81, 1], [79, 3]]) { const f = 440 * 2 ** ((m - 69) / 12); tone(f, .9, .085, 'sine', w); tone(f * 4, .22, .022, 'sine', w); tone(f * 9.1, .05, .008, 'sine', w); w += d * .19 } hornT = C.currentTime + w + .2; return } // Brahms, on a musical box
  if (id === 'homestead') { [[659, 0], [523, .42]].forEach(([f, w]) => { tone(f, 1.3, .16, 'sine', w); tone(f * 2.76, .5, .045, 'sine', w); tone(f * 5.4, .14, .02, 'sine', w); tone(f * .5, .7, .05, 'triangle', w) }); hornT = C.currentTime + 1.1; return } // somebody at the door
  if (id === 'lagom') { [349, 440].forEach(f => tone(f, .16, .09, 'square')); bark(.34); bark(.62); hornT = C.currentTime + .9; return }
  if (id === 'coppetta') { [[0, .09], [.16, .09], [.32, .26]].forEach(([w, d]) => { tone(622, d, .10, 'square', w); tone(631, d, .05, 'square', w) }); hornT = C.currentTime + .7; return } // two short and a long: she is coming
  const t = { frischling: [440, 523], rook: [330, 415], follower: [262, 330, 392], orbita: [466, 587], hachi: [420, 505], hellbender: [311, 392], keiler: [370, 466], tempesta: [523, 659, 784], approach: [156, 185], poules: [440, 554], perihel: [466, 622, 698], loyly: [587, 698, 880] }[id]; if (id === 'seigusti') { let w = 0; for (const [m, d] of CHIME) { const f = 440 * 2 ** ((m - 69) / 12); tone(f, .5, .14, 'triangle', w); tone(f * 3.01, .18, .05, 'sine', w); tone(f * 5.4, .08, .02, 'sine', w); w += d * .13 } hornT = C.currentTime + w + .1; return } const L = { approach: 1.4, loyly: 1.3, poules: .22 }[id] || .34; if (id === 'loyly') hiss(1.2, 5200, .16); if (id === 'poules') tone(554, .2, .1, 'square', .26); t.forEach(f => tone(f, L, .10, id === 'approach' ? 'sawtooth' : id === 'loyly' ? 'triangle' : 'square')); hornT = C.currentTime + L * .8 }

// ---- music: small bands that improvise over fixed changes
const mtof = m => 440 * 2 ** ((m - 69) / 12)
const CH = { maj9: [0, 4, 7, 11, 14], m9: [0, 3, 7, 10, 14], dom13: [0, 4, 10, 14, 21], m7: [0, 3, 7, 10, 12], sus: [0, 5, 7, 10, 14], maj7s: [0, 4, 6, 11, 14] }
const TUNES = {
  museum: { bpm: 74, swing: .16, prog: [[53, 'maj9'], [52, 'm7'], [50, 'm9'], [55, 'dom13'], [48, 'maj9'], [57, 'm9'], [50, 'm9'], [55, 'sus']], style: 'lounge' },
  dealer: { bpm: 92, swing: .12, prog: [[56, 'maj9'], [55, 'm7'], [53, 'm9'], [51, 'maj9'], [53, 'm9'], [58, 'dom13'], [51, 'maj9'], [51, 'maj7s']], style: 'lounge' },
  forest: { bpm: 172, swing: 0, prog: [[50, 'm9'], [50, 'm9'], [46, 'maj9'], [46, 'maj9'], [43, 'm9'], [43, 'm9'], [48, 'sus'], [45, 'm7']], style: 'dnb' },
  city: { bpm: 114, swing: .05, prog: [[53, 'maj9'], [55, 'dom13'], [52, 'm7'], [57, 'm9'], [50, 'm9'], [55, 'dom13'], [48, 'maj9'], [57, 'm7']], style: 'pop' },
}
let play = null
function keys(f, t, len, g, bus, bright = 1) { const c = C.createOscillator(), m = C.createOscillator(), m2 = C.createOscillator(), mg = G(0), m2g = G(0), a = G(0, bus); c.frequency.value = f; m.frequency.value = f; m2.frequency.value = f * 14; mg.gain.setValueAtTime(f * 1.4 * bright, t); mg.gain.exponentialRampToValueAtTime(f * .12, t + len * .6); m2g.gain.setValueAtTime(f * .5 * bright, t); m2g.gain.exponentialRampToValueAtTime(.01, t + .09); m.connect(mg).connect(c.frequency); m2.connect(m2g).connect(c.frequency); c.connect(a); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .008); a.gain.exponentialRampToValueAtTime(.0006, t + len); for (const o of [c, m, m2]) { o.start(t); o.stop(t + len + .05) } }
function bassN(f, t, len, g, bus, slap) { const o = C.createOscillator(), b = F('lowpass', slap ? 1500 : 420, slap ? 4 : 1), a = G(0, bus); o.type = slap ? 'sawtooth' : 'triangle'; o.frequency.value = f; o.connect(b).connect(a); b.frequency.setValueAtTime(slap ? 1900 : 600, t); b.frequency.exponentialRampToValueAtTime(180, t + len * .8); a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .008); a.gain.setTargetAtTime(0, t + len * .8, .03); o.start(t); o.stop(t + len + .2) }
function drum(k, t, g, bus) { if (k === 'k') { const o = C.createOscillator(), a = G(0, bus); o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(44, t + .09); a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(.001, t + .22); o.connect(a); o.start(t); o.stop(t + .24); return } const s = C.createBufferSource(), a = G(0, bus), f = F(k === 's' ? 'bandpass' : 'highpass', k === 's' ? 1900 : 7800, .6, a), L = k === 's' ? .15 : k === 'o' ? .2 : .045; s.buffer = noiseB; s.connect(f); a.gain.setValueAtTime(g, t); a.gain.exponentialRampToValueAtTime(.001, t + L); s.start(t, Math.random()); s.stop(t + L); if (k === 's') { const o = C.createOscillator(), b = G(0, bus); o.frequency.value = 190; b.gain.setValueAtTime(g * .5, t); b.gain.exponentialRampToValueAtTime(.001, t + .08); o.connect(b); o.start(t); o.stop(t + .1) } }
export function music(name) {
  if (!C) { music.want = name; return } if (play?.name === name) return; if (play) { clearInterval(play.id); const b = play.bus; b.gain.setTargetAtTime(0, C.currentTime, .5); setTimeout(() => b.disconnect(), 3000); play = null } if (!name) return
  const S = TUNES[name], bus = G(1, mus), wet = G(S.style === 'dnb' ? .22 : .42, verb); bus.connect(wet); const st = 60 / S.bpm / 4; let step = 0, t = C.currentTime + .3, mel = 76, rest = 0, phr = 0; const rnd = Math.random, P = play = { name, bus }
  const tick = () => { if (C.state !== 'running') { t = Math.max(t, C.currentTime + .1); return } while (t < C.currentTime + .35) {
    const bar = Math.floor(step / 16), i = step % 16, [root, q] = S.prog[bar % S.prog.length], ch = CH[q], T = t + (i % 2 ? st * S.swing : 0), sect = Math.floor(bar / 8) % 4
    if (S.style === 'lounge') { if (i === 0) ch.forEach((n, k) => keys(mtof(root + 12 + n), T + k * .018, 2.6, .050, bus, .5)); if (i === 10 && rnd() < .5) ch.slice(1, 4).forEach(n => keys(mtof(root + 12 + n), T, .9, .032, bus, .5)); if (i === 0 || i === 7 && rnd() < .7 || i === 10) bassN(mtof(root - 12 + (i === 7 ? 7 : 0)), T, st * (i ? 3 : 6), .16, bus); if (sect) { if (i % 4 === 2) drum('h', T, .020, bus); if (i % 8 === 4) drum('s', T, .022, bus) } if (sect !== 2) lead(i, T, ch, root, .045, 1.5) }
    else if (S.style === 'dnb') { const kk = [0, 10], ss = [4, 12], gh = [7, 9, 15]; if (sect !== 3 || bar % 8 > 3) { if (kk.includes(i)) drum('k', T, .34, bus); if (ss.includes(i)) drum('s', T, .20, bus); if (gh.includes(i) && rnd() < .55) drum('s', T, .05, bus); drum(i % 4 === 2 ? 'o' : 'h', T, i % 2 ? .018 : .034, bus) } if (i === 0 && bar % 2 === 0) ch.forEach((n, k) => keys(mtof(root + 12 + n), T + k * .01, 3.2, .048, bus, .8)); if (i === 6 && bar % 2) ch.slice(1).forEach(n => keys(mtof(root + 12 + n), T, .8, .038, bus, 1)); if ([0, 6, 10].includes(i)) bassN(mtof(root - 12 + (i === 10 && rnd() < .5 ? 7 : 0)), T, st * 4, .26, bus); if (sect > 0) lead(i, T, ch, root, .040, 1.1) }
    else { if (i % 8 === 0 || i === 6 && bar % 2) drum('k', T, .30, bus); if (i % 8 === 4) drum('s', T, .17, bus); drum(i % 4 === 2 ? 'o' : 'h', T, i % 2 ? .014 : .028, bus); if ([0, 3, 6, 11, 14].includes(i)) bassN(mtof(root - 12 + [0, 0, 12, 7, 10][[0, 3, 6, 11, 14].indexOf(i)]), T, st * 1.7, .15, bus, true); if ([2, 6, 9].includes(i) && (i !== 9 || rnd() < .5)) ch.slice(1).forEach(n => keys(mtof(root + 12 + n), T, .34, .040, bus, 1.3)); if (sect > 0) lead(i, T, ch, root, .045, .9) }
    step++; t += st } }
  function lead(i, T, ch, root, g, len) { if (rest > 0) { rest--; return } if (rnd() < (i % 2 ? .16 : .34)) { const opt = []; for (let o = 1; o < 4; o++) for (const n of ch) { const m = root + 12 * o + n; if (Math.abs(m - mel) < 6 && m !== mel && m > 66 && m < 91) opt.push(m) } mel = opt.length ? opt[Math.floor(rnd() * opt.length)] : 74; keys(mtof(mel), T, len, g * (.7 + rnd() * .4), bus, 1.1); if (++phr > 5 + rnd() * 5) { phr = 0; rest = 14 + rnd() * 22 | 0 } } }
  P.id = setInterval(tick, 90); tick()
}
export const musicDuck = k => { if (C && play) play.bus.gain.setTargetAtTime(k, C.currentTime, .3) }
