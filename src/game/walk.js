// Going round the building on foot, the museum or the Turismo garage. The cars are the real ones, each in its place;
// they are brought in as you come near and put away again behind you.
import * as THREE from 'three'
import { loadBuilding, seen } from '../render/building.js'; import { Gallery } from '../render/gallery.js'; import { Garage } from '../render/garage.js'
import { CarView, loadKit, dropKit } from '../render/carkit.js'; import { lookOf } from '../render/look.js'; import { wash } from '../render/livery.js'; import { G } from '../render/mat.js'
import * as Plan from './plan.js'; import { EDITIONS, lookData } from '../data/cars.js'; import { json } from '../core/assets.js'
const { min, max, abs, hypot, exp, sin, cos, atan2, PI } = Math, clamp = (v, a, b) => min(b, max(a, v)), lerp = (a, b, t) => a + (b - a) * t, wrap = a => atan2(sin(a), cos(a)), RAD = PI / 180
// how many others are here: more, the more there is to see; fewer where drawing them would cost too much
const crowdOf = (S, stage) => Math.round(min(26, 1 + 2.4 * Math.sqrt(new Set(S.owned.map(c => c.id)).size)) * (stage.px === 'low' ? .4 : S.settings.mobile ? .5 : 1))
export const EYE = 1.62, GIRTH = .34

// ---- the cars: small models from afar, the full ones for the few you stand in front of
class Fleet {
  constructor(walk) { this.w = walk; this.on = new Map(); this.kits = []; this.busy = false }
  key(s) { return s.uid + ':' + s.id }
  async meta(s) { return s.meta ||= await json(EDITIONS[s.id].model + '.json') }
  // what ought to be here now
  sort() {
    const { me, house } = this.w, L = []; for (const s of this.w.slots) { if (s.uid == null) continue; const p = s.pose, d = p ? hypot(p.cx - me.x, p.cz - me.z) : hypot(s.at[0] - me.x, s.at[1] - me.z); s.d = d; s.near = house.near(s, me); if (s.near) L.push(s) }
    L.sort((a, b) => a.d - b.d); const most = this.w.stage.px === 'low' ? 1 : this.w.phone ? 2 : 3; let n = 0; for (const s of L) { const v = this.on.get(s), close = (s.cell === me.cell || s.lane) && s.d < (v?.full ? 10.5 : 7.8); s.fine = (close && n < most + (v?.full ? 1 : 0)) || this.w.sat === s; if (s.fine) n++ } return L
  }
  next(L) { for (const s of L) { const v = this.on.get(s); if (!v) return () => this.bring(s, false) } for (const s of L) if (s.fine && !this.on.get(s).full && !s.failed) return () => this.bring(s, true); return null }
  async bring(s, full) {
    const c = this.w.S.owned.find(o => o.uid === s.uid), model = EDITIONS[s.id].model, gen = this.w.gen; if (!c) return; await this.meta(s)
    const low = await this.kit(model, true), kit = full ? await this.kit(model, false) : low; if (this.w.gone || gen !== this.w.gen) return; const look = lookOf(s.id, c.paint, kit.meta, c.wear), v = new CarView(kit, look, full ? { slim: low } : {}), D = this.w.house.dark
    v.full_ = full; v.top(this.w.roof); v.lights({ drl: 1.4, head: D ? 1.2 : 0, tail: D ? .6 : .1 }); v.popups(D ? 1 : 0); v.shade(D ? .80 : .92); this.feet(v); const p = s.pose ||= Plan.stand(this.w.P, s, kit.meta); v.group.position.set(p.x, p.y, p.z); v.group.rotation.y = p.yaw; v.group.updateMatrixWorld()
    const e = this.w.house.envFor(s); v.env(e.t, e.k); const old = this.on.get(s); const o = { v, full, kits: full ? [kit, low] : [low], look, s, k: old ? old.k : 0 }; this.dress(o); this.w.scene.add(v.group); this.on.set(s, o); if (old) this.away(old); this.w.shadow = true
  }
  async kit(id, low) { const k = await loadKit(id, low, true); const i = this.kits.indexOf(k); if (i >= 0) this.kits.splice(i, 1); this.kits.push(k); return k }
  away(o) { this.w.scene.remove(o.v.group); o.v.sh?.geometry.dispose(); o.v.sh?.material.dispose(); o.v.dispose() }
  // put away: the car, then its paint scheme if nothing else is wearing it, then models nobody has looked at for longest
  clear(s) { const o = this.on.get(s); if (!o) return; this.on.delete(s); this.away(o); const L = lookData(s.id, 0).livery; if (L && ![...this.on.values()].some(q => q.s.id === s.id)) wash(L, EDITIONS[s.id].model) }
  tidy() { const used = new Set([...this.on.values()].flatMap(o => o.kits)), spare = this.kits.filter(k => !k.low && !used.has(k)); while (spare.length > 3) { const k = spare.shift(); this.kits.splice(this.kits.indexOf(k), 1); if (k !== this.w.keep?.()) dropKit(k) } }
  dress(o) { const q = this.w.house.lightFor(o.s) * o.k; o.v.u.uAmb.value = q; o.v.u.uSunK.value = q; if (o.v.sh) o.v.sh.material.opacity = (this.w.house.dark ? .80 : .92) * min(1, q * 1.4) }
  update(dt) {
    const L = this.sort(); for (const [s, o] of this.on) { if (!s.near) { this.clear(s); continue } if (o.full && !s.fine && s.d > 12) { const low = o.kits[1]; this.swapDown(s, o, low) } o.k = min(1, o.k + dt * 1.6); this.dress(o) }
    if (!this.busy) { const job = this.next(L); if (job) { this.busy = true; job().catch(e => { console.error(e) }).finally(() => { this.busy = false; this.tidy() }) } }
  }
  swapDown(s, o, low) { const v = new CarView(low, o.look, {}); v.full_ = false; v.top(this.w.roof); const D = this.w.house.dark, p = s.pose; v.lights({ drl: 1.4, head: D ? 1.2 : 0, tail: D ? .6 : .1 }); v.popups(D ? 1 : 0); v.shade(.6); this.feet(v); v.group.position.set(p.x, p.y, p.z); v.group.rotation.y = p.yaw; const e = this.w.house.envFor(s); v.env(e.t, e.k); const n = { v, full: false, kits: [low], look: o.look, s, k: o.k }; this.dress(n); this.w.scene.add(v.group); this.on.set(s, n); this.away(o) }
  // seen from this close a tyre needs a dark patch of its own where it meets the floor. All of them go into the one shadow
  feet(v) {
    const m = v.meta, w = m.w * 1.62, l = m.len * 1.2, z0 = m.mid || 0, P = [], U = [], X = [], quad = (x, z, a, b, y) => { const i = P.length / 3; for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push((x + p * a) / w, y, (z - z0 + q * b) / l); U.push((p + 1) / 2, (q + 1) / 2) } X.push(i, i + 3, i + 2, i, i + 2, i + 1) }
    quad(0, z0, w / 2, l / 2, 0); for (const a of m.axles) for (const s of [1, -1]) quad(a.y * s, a.x, (a.w || .2) * .95, a.r * .86, .002); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(X); v.sh.geometry.dispose(); v.sh.geometry = g
  }
  settled(s) { return !!this.on.get(s) }
}

export class Walk {
  static async load(stage, kind, S, o = {}, onStep = () => {}) {
    onStep(.05); const b = await loadBuilding(kind); onStep(.35); const P = Plan[kind](S, b.info), w = new Walk(stage, kind, S, b, P, o); onStep(.5); await w.house.ready?.(S, crowdOf(S, stage)); onStep(.55); await w.begin(o.at, onStep); return w
  }
  constructor(stage, kind, S, b, P, o) {
    this.stage = stage; this.kind = kind; this.S = S; this.P = P; this.b = b; this.o = o; this.roof = !!S.settings.roof; this.gen = 0; this.t = 0; this.phone = !!S.settings.mobile
    this.house = kind === 'museum' ? new Gallery(stage, b, P, S.settings.theme) : new Garage(stage, b, P, S); this.scene = this.house.scene; this.slots = P.slots; this.cam = new THREE.PerspectiveCamera(50, 1, .08, 160); this.cam.rotation.order = 'YXZ'
    this.me = { x: 0, z: 0, y: EYE, yaw: 0, pitch: 0, vx: 0, vz: 0, vt: 0, cell: '', step: 0 }; this.fleet = new Fleet(this); this.shift = 0; this.want = 0; this.fade = 1; this.mode = 'walk'; this.inp = { f: 0, s: 0, t: 0, u: 0, run: false }
  }
  // where to begin: in front of a car, or in the entrance
  async begin(at, onStep = () => {}) {
    const s = at != null && this.slots.find(q => q.uid === at) || null, q = s ? await this.lookout(s) : this.o.spot || this.house.entrance(); this.put(q); this.house.settle(this.me); for (const s of this.slots) if (s.uid != null && s.id) this.fleet.meta(s).then(m => { s.pose ||= Plan.stand(this.P, s, m) }); this.tick(0); let n = 0; const L = () => this.slots.filter(q => q.uid != null && q.near && (q.cell === this.me.cell || q.d < 14)), all = max(1, min(6, L().length))
    for (let i = 0; i < 400 && L().slice(0, 6).some(q => !this.fleet.settled(q)); i++) { this.fleet.update(0); await new Promise(r => setTimeout(r, 10)); const k = L().filter(q => this.fleet.settled(q)).length; if (k !== n) { n = k; onStep(.5 + .4 * min(1, k / all)) } }
    for (const o of this.fleet.on.values()) o.k = 1; this.house.settle(this.me, this.slots); const r = this.stage.renderer; r.setRenderTarget(this.stage.rt); const all_ = r.compileAsync(this.scene, this.cam); r.setRenderTarget(null); await all_; onStep(.97); if (s) this.near = s
  }
  async lookout(s) { const m = s.id && await json(EDITIONS[s.id].model + '.json').catch(() => null); if (m) s.pose ||= Plan.stand(this.P, s, m); const l = Plan.lookout(this.P, s, m || undefined), q = Plan.step(this.P, this.things(s), l.x, l.z, l.x, l.z, GIRTH); return { x: q[0], z: q[1], yaw: atan2(-(l.tx - q[0]), -(l.tz - q[1])), pitch: -.10, s } }
  put(q) { Object.assign(this.me, { x: q.x, z: q.z, yaw: q.yaw, pitch: q.pitch ?? 0, vx: 0, vz: 0, vt: 0 }); this.me.cell = this.house.cellAt(q.x, q.z) }
  // everything solid near here: what the building has in it, the cars, and people
  things(near) {
    const L = [...this.house.things]; for (const s of this.slots) if (s.pose && s.uid != null && (s.near || s === near)) L.push({ x: s.pose.cx, z: s.pose.cz, yaw: s.pose.yaw, l: s.pose.l, w: s.pose.w }); return L
  }
  // ---- going somewhere without steering
  async go(s, then) { if (!s) return; const q = await this.lookout(s); if (this.gone) return; const a = [this.me.x, this.me.z], L = Plan.route(this.P, a, [q.x, q.z]); this.travel(L, q, then) }
  travel(L, q, then) {
    const C = []; let len = 0; for (let i = 0; i < L.length; i++) { if (i) { const d = hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]); if (d < .05 && i < L.length - 1) continue; len += d } C.push({ x: L[i][0], z: L[i][1], at: len }) }
    if (len > 46) { this.trip = { hop: q, k: 0, then }; return } this.trip = { C, len, at: 0, v: 0, q, then, y0: this.me.yaw }
  }
  at(C, d) { d = clamp(d, 0, C[C.length - 1].at); let i = 1; while (i < C.length - 1 && C[i].at < d) i++; const a = C[i - 1], b = C[i] || a, t = b.at > a.at ? (d - a.at) / (b.at - a.at) : 1; return [lerp(a.x, b.x, t), lerp(a.z, b.z, t)] }
  ride(dt) {
    const T = this.trip, me = this.me; if (T.hop) { T.k += dt * 3.4; if (T.k >= 1 && !T.done) { T.done = 1; this.put(T.hop); this.house.settle(me) } this.fade = T.k < 1 ? 1 - T.k : min(1, T.k - 1); if (T.k >= 2) { this.fade = 1; this.trip = null; T.then?.() } return }
    const left = T.len - T.at, top = min(7.5, 2.2 + T.len * .28); T.v = min(T.v + dt * 7, top, Math.sqrt(max(0, 2 * 4.2 * left)) + .12); T.at += T.v * dt; let x = 0, z = 0; for (let i = -2; i <= 2; i++) { const p = this.at(T.C, T.at + i * min(.7, T.len * .12, max(.01, left * .5), max(.01, T.at * .5))); x += p[0] / 5; z += p[1] / 5 } /* the corners cut a little, as anybody would, and never through a car */ [x, z] = Plan.step(this.P, T.round ||= this.things(T.q.s), x, z, x, z, .30)
    const dx = x - me.x, dz = z - me.z, end = clamp(1 - left / min(5, T.len * .7 + .01), 0, 1), e = end * end * (3 - 2 * end); me.vx = me.vz = 0; me.step += hypot(dx, dz); me.x = x; me.z = z; const ahead = this.at(T.C, T.at + 1.6), go = hypot(ahead[0] - x, ahead[1] - z) > .3 ? atan2(-(ahead[0] - x), -(ahead[1] - z)) : T.q.yaw; const to = go + wrap(T.q.yaw - go) * e, k = 1 - exp(-dt * (2.6 + 3 * e)); me.yaw += wrap(to - me.yaw) * k; me.pitch = lerp(me.pitch, (T.q.pitch ?? 0) * e, k)
    if (left < .02) { me.x = T.q.x; me.z = T.q.z; if (abs(wrap(T.q.yaw - me.yaw)) < .02) { this.trip = null; T.then?.() } }
  }
  look(dx, dy) { if (this.mode === 'sit') { this.sy = clamp(this.sy + dx, -1.35, 1.35); this.sp = clamp(this.sp + dy, -.55, .5); return } if (this.trip && !this.trip.hop) this.trip = null; this.me.yaw += dx; this.me.pitch = clamp(this.me.pitch + dy, -.9, .7) }
  // in and out of a car
  async sit(s) { this.sat = s; this.sy = 0; this.sp = 0; for (let i = 0; i < 500 && !this.fleet.on.get(s)?.full; i++) await new Promise(r => setTimeout(r, 20)); if (this.gone || this.sat !== s || !this.fleet.on.get(s)?.full) { this.sat = null; return false } this.mode = 'sit'; const v = this.fleet.on.get(s).v; v.windows(false); v.inside(true); v.u.uCab.value = this.house.dark ? .55 : .85; this.near = s; return true }
  stand() { if (this.mode !== 'sit') return; const v = this.fleet.on.get(this.sat)?.v; if (v) { v.windows(true); v.inside(false); v.u.uCab.value = 0 } this.mode = 'walk'; this.sat = null }
  // one step of the clock
  tick(dt) {
    const { me, inp, house } = this; this.t += dt
    me.still = me.cell && hypot(me.vx || 0, me.vz || 0) < .2 && !this.trip ? (me.still || 0) + dt : 0
    const moving = abs(inp.f) + abs(inp.s) + abs(inp.t) + abs(inp.u) > .02; if (moving && this.trip && !this.trip.hop) this.trip = null
    if (this.mode === 'sit') { this.sy = clamp(this.sy - inp.t * dt * 1.6 - inp.s * dt * 1.6, -1.35, 1.35); this.sp = clamp(this.sp + inp.u * dt * 1.2, -.55, .5) }
    else if (this.trip) this.ride(dt)
    else if (dt) {
      const top = inp.run ? 5.6 : 2.7, k = 1 - exp(-dt * (inp.f || inp.s ? 7 : 10)), m = max(1, hypot(inp.f, inp.s)), f = inp.f / m * top, s = inp.s / m * top, sy = sin(me.yaw), cy = cos(me.yaw); me.vt = lerp(me.vt, -inp.t * 2.1, 1 - exp(-dt * 9)); me.yaw += me.vt * dt; me.pitch = clamp(me.pitch + inp.u * dt * 1.4, -.9, .7)
      me.vx = lerp(me.vx, -sy * f + cy * s, k); me.vz = lerp(me.vz, -cy * f - sy * s, k); const q = Plan.step(this.P, [...this.things(), ...house.crowd?.solid(me) || []], me.x, me.z, me.x + me.vx * dt, me.z + me.vz * dt, GIRTH); const mx = q[0] - me.x, mz = q[1] - me.z; me.step += hypot(mx, mz); if (dt > 0) { me.vx = lerp(me.vx, mx / dt, .5); me.vz = lerp(me.vz, mz / dt, .5) } me.x = q[0]; me.z = q[1]
    }
    me.cell = house.cellAt(me.x, me.z); this.fleet.update(dt); house.update(dt, me, this); this.focus()
  }
  // what you are standing in front of
  focus() {
    if (this.mode === 'sit') return; const me = this.me, fx = -sin(me.yaw), fz = -cos(me.yaw); let best = null, bs = 1e9; for (const s of this.slots) { if (s.cell !== me.cell && !(s.lane && /^s/.test(me.cell))) continue; const p = s.pose, x = (p?.cx ?? s.at[0]) - me.x, z = (p?.cz ?? s.at[1]) - me.z, d = hypot(x, z), a = abs(wrap(atan2(x, z) - atan2(fx, fz))); if (d > (this.near === s ? 8.6 : 7.8) || a > .62) continue; const q = a * 2.4 + d * .16 - (this.near === s ? .18 : 0); if (q < bs) { bs = q; best = s } }
    for (const s of this.house.notes) { if (s.cell !== me.cell) continue; const x = s.at[0] - me.x, z = s.at[1] - me.z, d = hypot(x, z), a = abs(wrap(atan2(x, z) - atan2(fx, fz))); if (d > (this.near === s ? 3.6 : 3.1) || a > .55) continue; const q = a * 2.4 + d * .1; if (q < bs) { bs = q; best = s } } this.near = best
  }
  // the next or the previous place, in the order in which one would go round
  beside(dir) { const L = this.house.tour; if (!L.length) return null; const i = this.near ? L.indexOf(this.near) : -1; if (i >= 0) return L[(i + dir + L.length) % L.length]; let b = 0, bd = 1e9; L.forEach((s, j) => { const d = hypot(s.at[0] - this.me.x, s.at[1] - this.me.z); if (d < bd) { bd = d; b = j } }); return L[b] }
  // which car is under the finger
  pick(px, py) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(px * 2 - 1, 1 - py * 2), this.cam); let best = null, bd = 30; for (const s of this.slots) { const p = s.pose; if (!p || s.uid == null || !this.fleet.on.get(s)?.v.group.visible) continue; const m = new THREE.Matrix4().makeRotationY(p.yaw).setPosition(p.cx, 0, p.cz).invert(), h = s.meta?.h || 1.4, ray = r.ray.clone().applyMatrix4(m), hit = ray.intersectBox(new THREE.Box3(new THREE.Vector3(-p.w, 0, -p.l), new THREE.Vector3(p.w, h + p.y, p.l)), new THREE.Vector3()); if (hit) { const d = hit.distanceTo(ray.origin); if (d < bd) { bd = d; best = s } } } return best }
  spot(px, py) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(px * 2 - 1, 1 - py * 2), this.cam); const d = r.ray.direction, o = r.ray.origin; if (d.y > -.05) return null; const t = -o.y / d.y; return t > 14 ? null : [o.x + d.x * t, o.z + d.z * t] }
  walkTo(p) { const q = Plan.step(this.P, this.things(), p[0], p[1], p[0], p[1], GIRTH + .1), a = this.house.cellAt(this.me.x, this.me.z); if (this.house.cellAt(q[0], q[1]) !== a && hypot(q[0] - this.me.x, q[1] - this.me.z) > 9) return; const yaw = atan2(-(q[0] - this.me.x), -(q[1] - this.me.z)); this.travel([[this.me.x, this.me.z], q], { x: q[0], z: q[1], yaw, pitch: 0 }) }
  aim(dt) {
    const { me, cam, stage } = this, asp = stage.w / stage.h; cam.aspect = asp; this.shift = lerp(this.shift, this.want, 1 - exp(-dt * 6))
    if (this.mode === 'sit') { const v = this.fleet.on.get(this.sat).v, e = v.meta.eye || [0, 0, 1.1]; v.body.updateWorldMatrix(true, false); cam.position.set(e[1], e[2], e[0]).applyMatrix4(v.body.matrixWorld); cam.quaternion.copy(v.body.getWorldQuaternion(new THREE.Quaternion())); cam.rotateY(PI + this.sy); cam.rotateX(-(e[3] || .035) + this.sp); cam.near = .035; cam.fov = 62 }
    else { const v = hypot(me.vx, me.vz), bob = min(1, v / 2.5) * .011 * abs(sin(me.step * 2.1)); cam.position.set(me.x, me.y + bob, me.z); cam.rotation.set(me.pitch, me.yaw, 0, 'YXZ'); cam.near = .08; cam.fov = clamp(2 * Math.atan(Math.tan(33 * RAD) / asp) / RAD, 50, 74) }
    const s = this.mode === 'sit' ? 0 : this.shift; this.down = lerp(this.down || 0, this.mode === 'sit' ? 0 : this.low || 0, 1 - exp(-dt * 6)); if (abs(s) + this.down > .001) cam.setViewOffset(stage.w, stage.h, s * stage.w, this.down * stage.h, stage.w, stage.h); else if (cam.view) cam.clearViewOffset(); cam.updateProjectionMatrix(); cam.updateMatrixWorld()
  }
  update(dt) { this.tick(dt); this.draw(dt) }
  draw(dt = 0) {
    const { stage, cam, scene, house, fleet, me } = this; stage.resize(); this.aim(dt); const here = this.mode === 'sit' ? this.sat.cell : me.cell, vis = seen(house.cells, here, cam); for (const id in house.cells) house.cells[id].g.visible = vis.has(id); this.vis = vis; house.show?.(vis)
    for (const [s, o] of fleet.on) { o.v.group.visible = vis.has(s.cell); if (o.v.group.visible) o.v.turn(this.t, this.t * 5, this.t * .012) }
    // the shadow a car throws on itself: only for the one in front of you, and only drawn again when it is another one
    const hide = [...house.floors.filter(f => f.visible), ...house.unseen || []], far = []; for (const [s, o] of fleet.on) if (o.v.group.visible) { if (s.d > 15) { far.push(o.v.group) } else { hide.push(o.v.sh); if (o.full) o.v.mirrored(true) } }
    stage.mirror(scene, cam, 0, undefined, [...hide, ...far]); for (const o of fleet.on.values()) if (o.full) o.v.mirrored(false)
    stage.final.uniforms.uFade.value = this.fade * (this.dim ?? 1); stage.render(scene, cam)
  }
  grade() { const D = this.house.dark; this.stage.grade({ uTone: 0, uExp: this.house.exposure, uVig: D ? .42 : .16, uSat: 1, uBlur: 0, uFade: 1, uLift: [0, 0, 0], bloom: { strength: D ? .16 : .045, radius: .45, threshold: 1.8 } }) }
  dispose() { this.gone = true; this.gen++; this.stand(); for (const s of [...this.fleet.on.keys()]) this.fleet.clear(s); for (const k of this.fleet.kits) if (!k.low && k !== this.o.keep?.()) dropKit(k); this.fleet.kits = []; this.house.dispose(); G.uMirrorOn.value = 0 }
}
