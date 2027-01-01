// A race day on screen: field, cameras, sound and rules tied together.
import * as THREE from 'three'
import { World } from '../render/world.js'; import { CarView, loadKit } from '../render/carkit.js'; import { lookOf } from '../render/look.js'; import { Fx } from '../render/fx.js'
import { warm } from '../render/warm.js'
import { Vehicle, collide } from '../sim/vehicle.js'; import { stand } from '../sim/stance.js'; import { Driver } from '../sim/ai.js'; import { makeField, slot, Rules, draft, band, tuned, grips } from './field.js'
import { EDITIONS, MODELS, edition } from '../data/cars.js'; import { isCall } from '../data/events.js'; import { DIFF, tuneOf, cpOf } from './state.js'
import * as A from '../core/audio.js'; import { drive, rumble, flush } from '../core/input.js'
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), ease = t => t * t * (3 - 2 * t)
let cached = null
export const CAMS = ['Chase', 'Far chase', 'Bonnet', 'Cockpit']

export class Race {
  // o: { event, car, settings, hud, onEnd, free }  car = owned car or { id, paint, loan: true }
  static async load(stage, o, onStep = () => {}) {
    const ev = o.event, key = ev.track + ev.weather + stage.quality; onStep(.04, 'Unfolding the map')
    if (cached?.key !== key) { cached?.world.dispose(); cached = null; const world = await World.make(stage, ev.track, ev.weather, (k, t) => onStep(k * .72, t)); cached = { key, world } }
    const R = new Race(stage, o, cached.world); await R.populate(onStep); await warm(stage, R.world, R.cam, k => onStep(.95 + k * .05, 'Walking the course')); R.draw(.016); return R
  }
  static forget() { cached?.world.dispose(); cached = null }
  constructor(stage, o, world) {
    this.stage = stage; this.o = o; this.ev = o.event; this.world = world; this.T = world.track; this.S = o.settings; this.call = isCall(o.event) || !!o.free; this.cam = new THREE.PerspectiveCamera(56, 1, .12, world.alpine ? 8200 : world.ardenne ? 6500 : world.coast ? 6000 : world.town ? 4200 : 3200); world.stageCam = this.cam; this.state = 'intro'; this.t = 0; this.cars = []; this.camMode = this.S.camera || 0; this.shake = 0; this.c = { yaw: 0, p: new THREE.Vector3(), l: new THREE.Vector3(), first: true }
    const W = world.W; world.setWeather(world.weather); stage.grade({ uTone: 1, uExp: W.exp, uVig: .3, uSat: 1, uLift: [0, 0, 0], uBlur: 0, uC: new THREE.Vector2(.5, .5), uFade: 1, bloom: world.hall ? { strength: W.night ? .22 : .11, radius: .6, threshold: 1.25 } : world.city || (world.town && W.night) ? { strength: .30, radius: .65, threshold: 1 } : { strength: .10, radius: .6, threshold: 1.2 } }); this.wet = W.wet > .5; this.snow = world.alpine; this.grip = grips(this.T.env, world.weather)
  }
  async populate(onStep) {
    const { ev, T, S } = this, my = this.o.car, E = edition(my.id), t = my.loan ? E.tune : tuneOf(my), N = this.call ? 0 : this.stage.quality === 'low' ? 7 : 11; const field = this.call ? [] : makeField(ev, N, (Date.now() / 1000) | 0, cpOf(my)); onStep(.76, this.call ? 'Checking the tyres' : 'Field arriving')
    const need = [...new Set(field.map(f => f.model))]; const kits = Object.fromEntries(await Promise.all(need.map(async m => [m, await loadKit(m, true)]))), kit = await loadKit(E.model), slim = await loadKit(E.model, true); onStep(.88, 'Warming the engines')
    const mk = (k, id, paint, model, spec, mods, extra, ai, wear) => { const view = new CarView(k, lookOf(id, paint, k.meta, wear), { driver: true, slim: ai ? null : slim }), v = new Vehicle(spec, T, { ai, ...this.grip, tc: S.tc }); Object.assign(v.mods, mods); view.top(this.wet || !!this.world.W.snow || (!ai && S.roof)); this.world.scene.add(view.group); return { view, v, id, model, locked: true, ...extra } }
    const cars = field.map(f => mk(kits[f.model], f.id, f.paint, f.model, tuned(f.model, { mass: 1 }), f.mods, { f, name: f.driver, note: f.note }, true)); const me = this.me = mk(kit, my.id, my.paint, E.model, tuned(E.model, t), { power: t.power, grip: t.grip }, { me: true, name: 'You', f: { skill: .9, seed: 3 } }, false, my.wear); me.v.manual = S.manual && !me.v.spec.jet; if (me.model === 'yon') me.load = 24 // cabbages
    this.world.hero = me.view; cars.splice(Math.min(cars.length, Math.round(cars.length * .82)), 0, me); this.cars = cars; this.myGrid = cars.indexOf(me) + 1
    cars.forEach((c, k) => { const p = this.call ? { s: T.L - 150, d: 0 } : slot(T, k, c.v.spec.len); c.v.place(p.s, p.d); c.d = new Driver(c.v, c.f.skill, c.f.seed); c.d.go = true; const n = this.world.city || this.world.weather === 'mist' || this.world.W.lights; c.view.popups(n ? 1 : 0); this.lamps(c) })
    this.rules = new Rules(T, cars, this.o.free ? 99 : isCall(ev) ? 3 : ev.laps, this.call); this.vs = cars.map(c => c.v); this.fx = new Fx(this.world, cars, this.wet); for (const c of cars) c.view.shade(this.world.W.night ? .82 : .6); onStep(.95, 'Drivers to their cars'); cars.forEach(c => this.pose(c, true)); this.camera(.016, true); this.draw(.016)
  }
  sound() { // call after the audio context is allowed
    if (!A.start()) return; this.ears = [{ c: this.me, e: new A.EngineVoice(this.me.model, true) }]; this.road = new A.RoadVoice(); this.near = []; if (this.T.data.shore) this.shore = new A.CoastVoice(this.T, this.world.weather === 'dawn'); if (this.snow) this.shore = new A.AlpineVoice(this.T, this.world); if (this.world.hall) this.shore = new A.PlexVoice(this.T, !!this.world.W.night); if (this.world.ardenne) this.shore = new A.ArdenneVoice(this.T, this.world); if (this.world.town) this.shore = new A.TownVoice(this.T, this.world)
  }
  lamps(c) { const n = this.world.W.night && !this.world.hall, m = this.world.weather === 'mist' || this.world.W.lights || this.world.hall, b = c.v.brake > .05 && !c.locked ? 1 : 0; c.view.lights({ head: (n ? 3 : m ? 2 : 0) + (c.flash > this.t && (c.flash - this.t) % .3 > .14 ? 6 : 0), tail: n ? .9 : m ? .6 : 0, brake: b * 2.2, rev: c.v.gear < 0 ? 2 : 0, drl: 2, glow: 1.5, heat: c.heat || 0, amber: c.thank > this.t && (c.thank - this.t) % .8 > .4 ? 2.6 : 0 }) }
  pose(c, force) {
    const v = c.v; stand(this.T, v, c.view.meta.axles, c.stance ||= {}, force ? 0 : this.dt || .016); c.view.pose(v, c.stance); c.view.turn(this.t, v.wheelRot[1], v.boost, v)
  }
  get speedK() { return this.S.units === 'mph' ? 2.23694 : 3.6 }
  begin() { this.state = 'grid'; this.t = this.me.flash = 0; this.lit = 0; if (this.me.v.spec.volt && !this.sung) A.cooked(); flush(); this.c.first = true }
  reset(c = this.me) { const v = c.v, q = v.q, d = this.T.lineAt(q.s), s = v.speed; v.place(q.s, d, Math.min(12, s * .4)); this.o.hud?.note('Returned to the road') }
  update(dt) {
    dt = Math.min(dt, .05); this.dt = dt; this.t += dt; const { me, cars, T } = this, H = this.o.hud, I = this.paused ? null : drive()
    if (this.paused) return this.draw(0)
    if (this.state === 'intro') { this.idle(dt); this.introCam(); const end = this.call ? 3.6 : 8.2; if (me.v.spec.volt && !this.sung && this.t > end - 2.3) { this.sung = 1; A.cooked() } /* it is ready */ if (this.t > end) this.begin() }
    else if (this.state === 'grid') {
      this.idle(dt, I.throttle); this.camera(dt); const n = this.call ? 3 : 5, step = this.call ? .7 : .85, k = Math.floor((this.t - .7) / step); if (k > this.lit - 1 && k < n) { this.lit = k + 1; H?.lights(this.lit, n); A.ui.light(false) }
      if (this.t > .7 + step * n + this.hold) { this.state = 'race'; H?.lights(-1, n); A.ui.light(true); for (const c of cars) { c.locked = false; if (!c.me) c.v.throttle = .8 } this.t = me.flash = 0; this.revs = me.v.rpm }
    } else this.race(dt, I)
    if (I.camera && this.state !== 'intro') { this.camMode = (this.camMode + 1) % CAMS.length; this.S.camera = this.camMode; H?.note(CAMS[this.camMode] + ' view'); this.c.first = true }
    if (this.shot > -1) { const s = this.shot; this.shot -= dt; if (s > 0 && this.shot <= 0) this.fire() } // the horn's other half
    if (I.horn && !(this.shot > -1)) { const home = edition(me.id).kind === 'legend'; A.horn(me.model, me.model === 'bonjour' ? home ? 'bonne nuit' : 'bonjour' : home ? 'merci' : 'pardon'); if (me.model === 'bonjour' && !(this.said > performance.now())) this.greet(home); if (me.model === 'rotte') this.ask(); if (me.view.spins?.some(s => s.kind === 'aim')) this.shot = 1.80 }
    if (I.pause && this.state !== 'finish') this.o.onPause?.()
    this.audio(dt); this.draw(dt); H?.update(this, dt)
  }
  fire() { // one blank, once the word has been said
    const { me } = this; me.view.kick = 1; A.gun(this.snow); this.fx.gun(me, this.snow); this.shake = Math.max(this.shake, .30); if (this.S.rumble) rumble(.9, .5, 220)
    this.o.hud?.note((this.snow ? ['Some of it came down. Merci', 'Asked, and answered', 'It had been meaning to'] : ['Nothing to come down here', 'Nobody moved. It was a blank', 'The echo says it back'])[this.said = ((this.said ?? -1) + 1) % 3], 1900)
  }
  // the lamps, twice. Whoever is in front moves over to the right, and remembers having done it
  ask() { const { me, T } = this; if (me.flash > this.t) return; me.flash = this.t + .58; if (this.state !== 'race' || this.t < 3) return; const gap = c => { let d = c.v.q.s - me.v.q.s; d -= Math.round(d / T.L) * T.L; return d }
    const o = this.cars.filter(c => !c.me && !c.done && c.d && gap(c) > 3 && gap(c) < 48).sort((a, b) => gap(a) - gap(b))[0]; if (!o) return; if (o.gave) return o.d.give > 0 ? 0 : this.o.hud?.note(`${o.name} has moved over once already`, 1900); o.gave = 1; o.d.give = 3.4; this.o.hud?.note(`${o.name} moves over`, 1900) }
  hold = .5 + Math.random() * 1.1
  idle(dt, th = 0) { for (const c of this.cars) { const v = c.v, S = v.spec, w = c.me ? th : .25 + .3 * Math.max(0, Math.sin(this.t * 3 + (c.f.seed || 0) * 7)); v.throttle = w; if (S.jet) { v.spool += ((.16 + .3 * w) - v.spool) * dt * .8; v.rpm = lerp(S.idle, S.redline, v.spool) } else v.rpm += (S.idle + (S.redline * .72 - S.idle) * w - v.rpm) * dt * 7; v.pitch = Math.sin(this.t * 40 + (c.f.seed || 0)) * .0006 * w; this.pose(c) } }
  race(dt, I) {
    const { me, cars, T, vs, rules: R } = this, v = me.v, n = clamp(Math.round(dt * 120), 1, 7), h = dt / n; this.k = (this.k || 0) + 1
    if (this.k % 4 === 0) { draft(cars, T); R.order(); const P = DIFF[this.S.difficulty].pace; for (const c of cars) if (!c.me) c.d.pace = me.done ? P : P * band(c, me, T)
      for (const c of cars) if (c.model === 'san') { if (this.t > 5 && c.pos < (c.was ?? c.pos) && !c.done) c.thank = this.t + 2.4; c.was = c.pos } } // somebody has let it past: the hazard lamps, three times, which is how one says thank you in Japan
    if (me.model === 'san') { const on = me.thank > this.t && (me.thank - this.t) % .8 > .4; if (on !== !!this.click) { this.click = on; A.relay(on) } }
    // one pedal does both jobs on keys: brake becomes reverse when stopped
    const rev = !me.done && I.brake > .3 && I.throttle < .1 && (v.gear < 0 || v.vf < .6); const inp = rev ? { steer: I.steer, throttle: I.brake, brake: 0, hand: I.hand, analog: I.analog, reverse: true } : { ...I, brake: v.gear < 0 && I.throttle > .1 && v.vf < -.6 ? 1 : I.brake, reverse: v.gear < 0 && v.vf < -.6 }
    if (I.reset && !me.done) this.reset()
    for (let i = 0; i < n; i++) {
      for (const c of cars) { if (c.me && !me.done && !this.auto) c.v.step(h, inp); else c.v.step(h, c.d.step(h, vs)) }
      for (let a = 0; a < vs.length; a++) for (let b = a + 1; b < vs.length; b++) { const f = collide(vs[a], vs[b]); if (f > 1 && (cars[a].me || cars[b].me)) { v.newHit = Math.max(v.newHit || 0, f) } }
      const ev = R.step(h); if (ev === 'lap') { this.o.hud?.lap(me, this); if (isCall(this.ev) || this.o.free) A.ui.ok() } if (ev === 'finish') this.finish(); inp.up = inp.down = false
    }
    if (v.newHit > 1.2 && this.t - (this.hitT || -1) > .16) { this.hitT = this.t; const k = clamp(v.newHit / 11, .08, 1); A.thump(k); this.shake = Math.max(this.shake, k); rumble(k, k, 90 + 120 * k); if (me.load && !me.done && v.newHit > 2.2) { const n = Math.min(me.load, 1 + Math.floor(v.newHit * .45)); me.load -= n; this.o.hud?.spill(n, me.load) } } v.newHit = 0
    if (v.shifted) { A.shift(v.shifted > 0); if (['keiler', 'hellbender', 'homestead', 'cicada', 'nana', 'uberlaufer'].includes(me.model)) { me.fire = 1; if (Math.random() < .7) A.pop() } v.shifted = 0; if (this.S.rumble) rumble(.12, .3, 50) } if (this.lastTh > .7 && v.throttle < .2 && v.rpm > v.spec.redline * .6 && !v.spec.jet && !v.spec.spring && !v.spec.volt) { me.fire = 1; if (v.spec.steam) A.hiss(.5, 4200, .30); else if (!['hachi', 'poules', 'wren', 'lagom', 'yon', 'notturno', 'coppetta', 'rook', 'follower', 'orbita', 'standard', 'waldmann', 'san', 'rotte'].includes(me.model) && Math.random() < .8) A.pop() } this.lastTh = v.throttle > .7 ? 1 : v.throttle < .2 ? 0 : this.lastTh
    if (v.spec.volt && !me.done) { if (v.boost < .12 && !this.warm) { this.warm = 1; if (!this.told) { this.told = 1; this.o.hud?.note('Keep Warm. Lift early, brake long, and it will be ready again', 3000) } } else if (this.warm && v.boost > .92) { this.warm = 0; A.cooked(false) } } // ready again: the last three notes
    if (v.spec.ruhe && !me.done && v.calm > .95 && !this.told) { this.told = 1; this.o.hud?.note('All asleep in the back. Stay off the brakes', 3200) }
    if (v.spec.nose && !me.done) { if (v.trail > .42 && !this.scent) { this.scent = 1; const near = cars.reduce((a, c) => { const d = c.prog - me.prog; return c !== me && d > 0 && d < 75 && (!a || d < a.prog - me.prog) ? c : a }, null); if (!(this.t < (this.sniff || 0))) { this.sniff = this.t + 26; this.o.hud?.note(near?.v.spec.boar ? 'Wild boar. He has the scent' : 'He has the scent', 1900) } } else if (v.trail < .12) this.scent = 0 }
    if (v.spec.fan && !this.lost && v.seal < .5 && v.speed > 12 && !v.air) { this.lost = 1; this.o.hud?.note('Nothing here for the fan to hold on to', 2200) }
    if (v.surface === 1 && v.speed > 8) rumble(.10, .45, 60); else if (v.surface === 2 && v.speed > 6) rumble(.35, .25, 60); else if (Math.abs(v.slipR) > 1.2 && v.speed > 8) rumble(.05, .25, 60)
    for (const c of cars) { c.heat = clamp((c.heat || 0) + (c.v.brake * c.v.speed * .012 - .22) * dt, 0, .8); if (!c.me && c.v.shifted) { if (Math.random() < .25) c.fire = 1; c.v.shifted = 0 } this.pose(c) }
    const back = Math.sin(v.yaw) * v.q.tx + Math.cos(v.yaw) * v.q.tz < -.35; this.wrong = back && v.speed > 4 && v.vf > 0 ? (this.wrong || 0) + dt : 0
    if (me.done && this.state !== 'finish') this.finish(); if (this.state === 'finish') { this.ft += dt; if (this.ft > 5 && !this.sent) { this.sent = true; this.o.onEnd?.(this.result()) } } if (this.state === 'finish') this.finishCam(dt); else this.camera(dt, false, I.look)
  }
  finish() { if (this.state === 'finish') return; this.state = 'finish'; this.ft = 0; this.rules.order(); const me = this.me; me.v.opt.ai = true; me.d.refresh(); me.d.pace = .72; me.v.manual = false; this.o.hud?.finish(me, this); const pos = me.pos; if (this.me.v.spec.volt) A.cooked(); else if (pos <= 3 || this.call) A.ui.cash(); if (pos <= 3 || this.call) me.view.glad = 1 }
  result() { const R = this.rules, me = this.me; R.order(); const total = this.ev.laps * this.T.L; let prev = 0; const est = c => { const t = c.done || Math.max(prev + .2, R.t + Math.max(5, total - c.prog) / Math.max(15, Math.max(200, c.prog) / Math.max(1, R.t))); prev = Math.max(prev, t); return t }; return { pos: me.pos, field: this.cars.length, best: me.best, time: me.done, times: me.times, load: me.load, km: me.v.dist / 1000, uid: this.o.car.uid ?? null, table: R.rank.map(c => ({ name: c.name, me: !!c.me, id: c.id, model: c.model, time: this.o.free || this.call ? c.done || null : est(c), best: c.best, laps: c.lap })) } }
  // ---- cameras
  introCam() {
    const { me, cars, T, cam } = this, t = this.t, v = me.v, front = cars[0].v; cam.fov = 34; const P = (s, d, h) => { const p = T.at(s, d); return new THREE.Vector3(p.x, p.y + h, p.z) }
    if (!this.call && t < 4.3) { const k = ease(clamp(t / 4.3, 0, 1)), s0 = front.q.s + 12, s1 = v.q.s + 9; const sc = lerp(s0, s1, k), over = ease(clamp((s0 - sc) / 17, 0, 1)); /* across before the second car, then down the middle: never through anybody's sitting room */ cam.position.copy(P(sc, lerp(-5.2, 0, over), lerp(1.5, .8, k))); cam.lookAt(P(lerp(s0, s1, k) - 14, lerp(1.5, v.q.d, k), .6)) }
    else { const k = ease(clamp((t - (this.call ? 0 : 4.3)) / 3.6, 0, 1)), a = v.yaw + lerp(.55, 2.6, k), L = me.view.meta.len, r = L * 1.25 + 1.6; const p = new THREE.Vector3(v.x + Math.sin(a) * r, v.y + lerp(.7, 1.7, k), v.z + Math.cos(a) * r); cam.position.copy(p); cam.lookAt(v.x, v.y + me.view.meta.h * .42, v.z) }
    me.view.driver.visible = true; this.stage.final.uniforms.uBlur.value = 0
  }
  camera(dt, snap, look) {
    const { me, cam, T } = this, v = me.v, m = me.view.meta, C = this.c, sp = v.speed, mode = this.camMode; this.shake *= Math.exp(-dt * 5); const s = Math.sin(v.yaw), k = Math.cos(v.yaw), j = () => (Math.random() - .5) * (this.shake * .22 + (v.surface === 2 ? .035 : v.surface === 1 ? .02 : .0015) * Math.min(1, sp / 25)); if (C.first) { snap = true; C.first = false; this.cq = { i: v.q.i } } // a stale place on the track would put the camera in somebody's shop, or one floor down
    const in_ = mode >= 2; cam.near = mode === 3 ? .035 : .12; me.view.driver.visible = mode !== 3; me.view.windows(mode !== 3); me.view.inside(mode === 3); me.view.u.uCab.value = mode === 3 ? .30 : 0 // eyes get used to the dark in there
    if (!in_) {
      const far = mode === 1 ? 1.35 : 1, tall = m.over ?? clamp(m.h - 1.9, 0, .6) /* over: something stands up at the back, and the road is behind it */, D = (m.len * .5 + 3.3 + tall * 1.5) * far, H = (Math.max(1.32, m.h) * .62 + 1.02 + tall * 1.1) * far; const drift = sp > 5 ? clamp(Math.atan2(v.vl, Math.max(4, v.vf)), -.7, .7) : 0; const want = v.yaw + drift * .55 + (look ? Math.PI : 0); C.yaw = snap ? want : C.yaw + wrap(want - C.yaw) * (1 - Math.exp(-dt * (look !== this.wasLook ? 60 : 7.5))); this.wasLook = look
      C.acc = snap ? 0 : lerp(C.acc || 0, clamp(v.ax * .028, -.42, .34), 1 - Math.exp(-dt * 3.2)); const cs = Math.sin(C.yaw), ck = Math.cos(C.yaw), d = D + C.acc + sp * .006; const qx = v.x - cs * d, qz = v.z - ck * d, q = this.cq ||= { i: v.q.i }; q.i = v.q.i; T.locate(qx, qz, q); /* where roads cross, the camera belongs to the one the car is on */ const lim = q.d > 0 ? q.bl - .35 : q.br - .35, dd = clamp(q.d, -q.br + .35, q.bl - .35), gy = T.height(q, dd); C.y = snap ? gy : lerp(C.y, gy, 1 - Math.exp(-dt * 11)); void lim
      cam.position.set(qx + (dd - q.d) * q.tz + j(), Math.max(C.y, gy - .3) + H + j(), qz - (dd - q.d) * q.tx + j()); C.ly = snap ? v.y : lerp(C.ly, v.y, 1 - Math.exp(-dt * 14)); cam.up.set(0, 1, 0); cam.lookAt(v.x + cs * 5.5, C.ly + H * .52, v.z + ck * 5.5); C.roll = lerp(C.roll || 0, clamp(-v.ay * .0022, -.035, .035), 1 - Math.exp(-dt * 4)); cam.rotateZ(C.roll); C.fov = lerp(snap ? 56 : C.fov || 56, 55 + clamp(sp / 80, 0, 1) * 17 + (me.model === 'approach' ? v.spool * 4 : 0), 1 - Math.exp(-dt * 3)); cam.fov = C.fov
    } else {
      const e = m.eye || [0, 0, 1.1]; const off = mode === 2 && m.hood ? new THREE.Vector3(0, m.hood[1], m.hood[0]) : mode === 2 ? new THREE.Vector3(0, Math.max(.98, m.h * (me.model === 'seigusti' ? .52 : me.model === 'loyly' ? .60 : me.model === 'lagom' ? .84 : .78)), m.len * (me.model === 'seigusti' ? .40 : me.model === 'loyly' ? .20 : me.model === 'lagom' ? .21 : .16)) : new THREE.Vector3(e[1], e[2], e[0]); me.view.body.updateWorldMatrix(true, false); off.applyMatrix4(me.view.body.matrixWorld); cam.position.copy(off).add(new THREE.Vector3(j() * .4, j() * .4, j() * .4)); const lx = look ? -1 : 1, turn = clamp(-v.steer * .05 + (v.r || 0) * .10, -.16, .16) * (mode === 3 ? 1.4 : .6); cam.quaternion.copy(me.view.body.getWorldQuaternion(new THREE.Quaternion())); cam.rotateY(lx > 0 ? Math.PI + turn : 0); cam.rotateX(mode === 3 ? -(e[3] || .035) : -.05); cam.fov = (mode === 3 ? 62 : 60) + clamp(sp / 80, 0, 1) * 12
    }
    const st = this.stage.final.uniforms; st.uBlur.value = this.S.quality === 'low' ? 0 : clamp((sp - 28) / 62, 0, 1) * (in_ ? .035 : .055); void s; void k
  }
  finishCam(dt) { const { me, cam } = this, v = me.v, m = me.view.meta, a = v.yaw + 2.5 - this.ft * .16, r = m.len * 1.05 + 2.2; me.view.driver.visible = true; me.view.windows(true); me.view.inside(false); me.view.u.uCab.value = 0; const q = this.cq ||= { i: v.q.i }, x = v.x + Math.sin(a) * r, z = v.z + Math.cos(a) * r; q.i = v.q.i; this.T.locate(x, z, q); const dd = clamp(q.d, -q.br + .4, q.bl - .4); cam.up.set(0, 1, 0); cam.fov = lerp(cam.fov, 42, 1 - Math.exp(-dt * 3)); const p = new THREE.Vector3(x + (dd - q.d) * q.tz, this.T.height(q, dd) + 1.15, z - (dd - q.d) * q.tx); this.ft < dt * 2 ? cam.position.copy(p) : cam.position.lerp(p, 1 - Math.exp(-dt * 9)); cam.lookAt(v.x, v.y + m.h * .4, v.z); this.stage.final.uniforms.uBlur.value = 0 }
  // good morning: the two nearest say it back, and the loudspeaker keeps quiet until they have
  greet(late) { const me = this.me; this.said = performance.now() + 2200; this.cars.filter(c => !c.me).map(c => ({ c, d: Math.hypot(c.v.x - me.v.x, c.v.z - me.v.z) })).filter(o => o.d < 45).sort((a, b) => a.d - b.d).slice(0, 2).forEach((o, i) => setTimeout(() => A.reply(this.cars.indexOf(o.c), 1 - o.d / 60), (late ? 1800 : 1400) + i * 330)) }
  audio(dt) {
    if (!this.ears) return; const v = this.me.v, cam = this.cam; this.ears[0].e.update(v, this.state === 'intro' ? .5 : 1, 0, 1, this.camMode === 3 ? .5 : 0); if (this.state !== 'intro' && this.state !== 'grid') this.road.update(v, this.fx.soak(v) > .5, this.snow); this.shore?.update(dt, cam, v.q.i, this.camMode === 3 ? .5 : 1); this.at = (this.at || 0) - dt
    if (this.at < 0) { this.at = .5; const L = this.cars.filter(c => !c.me).map(c => [Math.hypot(c.v.x - cam.position.x, (c.v.y - cam.position.y) * 3, c.v.z - cam.position.z), c]).sort((a, b) => a[0] - b[0]).slice(0, 3).filter(x => x[0] < 90).map(x => x[1]); this.near = this.near.filter(n => { if (L.includes(n.c)) return true; n.e.stop(); return false }); for (const c of L) if (!this.near.some(n => n.c === c)) this.near.push({ c, e: new A.EngineVoice(c.model, false) }) }
    for (const n of this.near) { const o = n.c.v, dx = o.x - cam.position.x, dz = o.z - cam.position.z, d = Math.hypot(dx, dz, (o.y - cam.position.y) * 3) || 1, e = cam.matrixWorld.elements, pan = (dx * e[0] + dz * e[2]) / d, rv = ((o.vx - v.vx) * dx + (o.vz - v.vz) * dz) / d; n.e.update(o, .55 / (1 + d * d / 140), pan * .8, clamp(1 - rv / 340, .7, 1.4)) }
  }
  draw(dt) {
    const { cam, world, stage } = this; stage.resize(); cam.aspect = stage.w / stage.h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); const v = this.me.v; this.fr = (this.fr || 0) + 1; for (let i = 0; i < this.cars.length; i++) { const c = this.cars[i]; if (c.me || (i + this.fr) % 3 === 0) { world.lightCar(c.view, c.v.x, c.v.y + 1, c.v.z, c.v.q.i); this.lamps(c) } }
    const live = world.plex?.live; if (live && dt > 0 && (this.lv = (this.lv ?? .2) - dt) < 0) { this.lv = 1; const L = this.rules.rank?.length ? this.rules.rank : this.cars; live.show(this.call ? [] : L.map(c => [c.name, c.me]), this.T, L.map(c => [c.v.x, c.v.z, c.me])) }
    this.fx.inside = this.camMode >= 2 && (this.state === 'race' || this.state === 'grid'); if (dt > 0) this.fx.update(dt, this.me); world.update(dt, cam, { x: v.x, y: v.y, z: v.z, i: v.q.i }); stage.render(world.scene, cam)
  }
  dispose() { this.world.hero = null; this.ears?.forEach(e => e.e.stop()); this.near?.forEach(n => n.e.stop()); this.road?.stop(); this.shore?.stop(); this.fx.dispose(); for (const c of this.cars) { this.world.scene.remove(c.view.group); c.view.dispose() } this.cars = []; const sk = this.world.skid; sk.al.fill(0); sk.g.attributes.al.needsUpdate = true; sk.last.clear() }
}
