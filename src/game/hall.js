// The museum hall as a live backdrop: one car on the turntable, a wall in its marque's colour.
import * as THREE from 'three'
import { Museum } from '../render/museum.js'; import { Studio } from '../render/studio.js'; import { WorldMap } from '../render/worldmap.js'; import { CarView, loadKit } from '../render/carkit.js'; import { lookOf } from '../render/look.js'; import { LightRoom } from '../render/lightroom.js'; import { VIEWS } from '../data/views.js'
import { edition } from '../data/cars.js'; import { BRANDS } from '../data/brands.js'
const lerp = (a, b, t) => a + (b - a) * t
export class Hall {
  constructor(stage, theme) { this.stage = stage; this.m = new Museum(stage, theme); this.cam = new THREE.PerspectiveCamera(30, 1, .1, 200); this.spin = -.62; this.yaw = 0; this.pitch = 0; this.zoom = 1; this.shift = 0; this.want = 0; this.fade = 0; this.t = 0; this.drag = 0; this.r = 11; this.h = 1; this.rise = 0; this.up = 0; this.mapOn = false }
  // the museum hall or the Turismo studio. Each keeps its own room, and only one is on show
  style(s) { const k = s === 'turismo' ? 'studio' : 'museum', was = this.m; if (k === (was instanceof Studio ? 'studio' : 'museum')) return; const v = was.view; if (v) { was.spin.remove(v.group); was.view = null } this.other ||= new Studio(this.stage); [this.m, this.other] = [this.other, was]; if (this.dressed) this.m.dress(this.dressed); if (v) this.m.show(v); this.key = null; this.grade() }
  map(on, frame, ready, fail) { this.mapOn = on; if (!on) return; const go = w => { this.world = w; w.onframe = frame; if (this.mapOn) ready?.() }; this.world ? go(this.world) : (this.wait ||= WorldMap.load(this.stage)).then(go, () => { this.wait = null; if (this.mapOn) fail?.() }) }
  theme(t) { if (this.m instanceof Studio || this.m.theme === t) return; const v = this.m.view; this.m.view = null; this.m.build(t); if (v) this.m.show(v); if (this.dressed) this.m.dress(this.dressed); this.grade() }
  grade() { const T = this.m.T; this.stage.grade({ uTone: 0, uExp: T.exposure, uVig: T.dark ? .5 : .16, uSat: 1, uBlur: 0, uFade: 1, uLift: [0, 0, 0], bloom: { strength: T.dark ? .20 : .055, radius: .45, threshold: 1.8 } }) }
  // wear: what the paint shop did to this car. live: the car is on the shop's stand (its number), and changes colour where it stands
  async show(id, paint = 0, opt = {}) {
    const w = opt.live ? opt.wear || { parts: {} } : opt.wear, ws = w ? JSON.stringify(w) : '', k = opt.live ? `${id}:live${opt.live}` : id + ':' + paint + ws; const e = edition(id), B = BRANDS[e.brand]; const d = { colour: opt.wall || B.colour, ink: opt.wall ? '#f3efe6' : B.ink, title: opt.title || B.short || B.name, sub: opt.sub || `${B.city}, ${B.country}. Established ${B.founded}` }; const dk = JSON.stringify(d); if (this.dk !== dk) { this.dk = dk; this.dressed = d; this.m.dress(d) }
    this.coat = [id, paint, w]; if (this.key === k) { if (opt.live && this.view?.live === k && this.coatIs !== paint + ws) { this.coatIs = paint + ws; this.view.setLook(lookOf(id, paint, this.view.meta, w)) } return } this.key = k; const kit = await loadKit(e.model); if (this.key !== k) return; const old = this.view; const v = new CarView(kit, lookOf(id, this.coat[1], kit.meta, this.coat[2]), {}); if (opt.live) { v.live = k; this.coatIs = this.coat[1] + JSON.stringify(this.coat[2]) } v.top(this.roof); this.lamps(v); this.view = v; this.glass(); this.m.show(v); if (old) old.dispose(); this.fade = old && old.kit === kit ? .8 : 0; this.r = Math.max(9.4, kit.meta.len * 1.42 + 3.4); this.h = kit.meta.h
  }
  lamps(v = this.view) { v?.lights({ drl: 1.4, head: this.m.T.dark ? 1.2 : 0, tail: this.m.T.dark ? .6 : .1 }); v?.popups(this.m.T.dark ? 1 : 0) }
  // roll the car out into the sun, the rain or the neon, or back in again
  light(name) {
    if ((name || null) === (this.out || null)) return; const was = this.m; if (name && !this.out) this.inside = was; this.out = name; this.m = name ? (this.yard ||= new LightRoom(this.stage)).set(name) : this.inside; if (was !== this.m) { const v = was.view; if (v) { was.spin.remove(v.group); was.view = null; this.m.show(v) } } this.grade(); this.lamps()
  }
  // walk up to a part of the car. What is behind a window is looked at with the window open
  part(key, at) { this.look4 = key ? { key, at } : null; this.seen = null; this.glass() }
  glass() { const L = this.look4, v = this.view; v?.windows(!(L && (L.at === 'in' || VIEWS[v.kit.id]?.[L.key]?.[6]))) }
  aim() { // worked out once the car is there
    const L = this.look4, v = this.view; if (!L || !v || this.seen === v) return; this.seen = v; const s = VIEWS[v.kit.id]?.[L.key]; this.spot = s ? s.slice(2, 5) : null; if (!s) return; this.lift = s[1]; this.near = s[5]
    if (!this.fk || this.fk < .02) { this.fc = [...this.spot]; this.fd = this.near; this.fl = this.lift } const d = .16 - s[0] - this.spin; this.turnTo = this.spin + (d - Math.round(d / 6.2832) * 6.2832); this.sway = 0
  }
  top(up) { this.roof = up; this.view?.top(up) }
  look(dx, dy) { this.spin += dx; this.pitch = Math.min(.42, Math.max(-.03, this.pitch + dy)); this.drag = 2.5; this.turnTo = null }
  // between the view of the whole car and a look at one part of it
  approach(cam, a, asp, F, free) {
    const f = this.fk * this.fk * (3 - 2 * this.fk), c = this.fc, cs = Math.cos(this.spin), sn = Math.sin(this.spin), T = new THREE.Vector3(c[0] * cs + c[2] * sn, c[1] + this.m.spin.position.y, c[2] * cs - c[0] * sn), room = F ? Math.max(.62 / F.w * Math.min(1, 1 / asp + .25), .5 / F.h) : Math.max(1, 1.5 / (asp * Math.max(.45, free))), d = this.fd * room * this.cl, up = Math.min(1.1, Math.max(.02, this.fl + this.pitch * 1.4)), P = new THREE.Vector3(T.x + Math.sin(a) * Math.cos(up) * d, Math.max(.16, T.y + Math.sin(up) * d), T.z + Math.cos(a) * Math.cos(up) * d)
    cam.position.lerp(P, f); cam.lookAt(new THREE.Vector3(0, .16 + this.hs * .50 + .35, 0).lerp(T, f)); cam.fov = lerp(cam.fov, 30, f)
  }
  update(dt) {
    if (this.rest) return; if (this.walk) { this.walk.update(dt); return } // somebody is on foot in the other building
    if (this.mapOn && this.world) { this.world.phone = !!this.free; this.world.grade(); this.world.update(dt); return }
    this.t += dt; this.drag = Math.max(0, this.drag - dt); this.aim(); const near = this.look4 && this.spot; if (near) { const e = 1 - Math.exp(-dt * 4.2); if (this.turnTo != null) { this.spin += (this.turnTo - this.spin) * e; if (Math.abs(this.turnTo - this.spin) < .004) this.turnTo = null } else if (!this.drag) { this.sway += dt; this.spin += Math.cos(this.sway * .55) * .055 * dt } for (let i = 0; i < 3; i++) this.fc[i] += (this.spot[i] - this.fc[i]) * e; this.fd += (this.near - this.fd) * e; this.fl += (this.lift - this.fl) * e } else if (!this.drag) this.spin += dt * .11; this.fk = lerp(this.fk || 0, near ? 1 : 0, 1 - Math.exp(-dt * 3.6)); if (this.fk < .001) this.fk = 0; this.fade = Math.min(1, this.fade + dt * 2.4); const F = this.free; this.shift = lerp(this.shift, F ? F.x - .5 : this.want, 1 - Math.exp(-dt * 6)); const tall = this.rise && !F ? Math.max(0, (this.hs || this.h) - 1.45) : 0; this.up = lerp(this.up, F ? .5 - F.y : this.rise * (1 + tall * .52), 1 - Math.exp(-dt * 6)); /* tall ones stand higher and further off, clear of the tiles */ const { stage, cam, m } = this; stage.resize(); m.spin.rotation.y = this.spin; this.view?.turn(this.t, this.t * 5, this.t * .012)
    this.cl = lerp(this.cl || 1, this.closer || 1, 1 - Math.exp(-dt * 5)); this.rs = lerp(this.rs || this.r, this.r, 1 - Math.exp(-dt * 5)); this.hs = lerp(this.hs || this.h, this.h, 1 - Math.exp(-dt * 5)); const asp = stage.w / stage.h, free = 1 - Math.abs(this.shift) * 2, kw = F ? this.rs * Math.max(1.32 / (asp * F.w), (.42 + this.hs * .12) / F.h) : this.rs * this.zoom * this.cl * (1 + tall * .13) * Math.max(1, 1.62 / (asp * Math.max(.45, free))), k = Math.min(kw, 11.2), a = .16 + Math.sin(this.t * .08) * .03; cam.aspect = asp; cam.fov = Math.min(F ? 78 : 64, 2 * Math.atan(Math.tan(15 * Math.PI / 180) * kw / k) * 180 / Math.PI); cam.position.set(Math.sin(a) * k, 1.25 + this.pitch * k * .9 + this.hs * .28, Math.cos(a) * k); if (this.fk) this.approach(cam, a, asp, F, free, kw); else cam.lookAt(0, .16 + this.hs * .50 + .35, 0); cam.setViewOffset(stage.w, stage.h, -this.shift * stage.w, this.up * stage.h, stage.w, stage.h); cam.updateProjectionMatrix(); cam.updateMatrixWorld()
    stage.final.uniforms.uFade.value = this.fade * this.fade * (3 - 2 * this.fade) * (this.dim ?? 1); m.update(dt, cam); stage.render(m.scene, cam)
  }
}
