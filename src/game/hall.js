// The museum hall as a live backdrop: one car on the turntable, a wall in its marque's colour.
import * as THREE from 'three'
import { Museum } from '../render/museum.js'; import { CarView, loadKit } from '../render/carkit.js'; import { lookOf } from '../render/look.js'
import { edition } from '../data/cars.js'; import { BRANDS } from '../data/brands.js'
const lerp = (a, b, t) => a + (b - a) * t
export class Hall {
  constructor(stage, theme) { this.stage = stage; this.m = new Museum(stage, theme); this.cam = new THREE.PerspectiveCamera(30, 1, .1, 200); this.spin = -.62; this.yaw = 0; this.pitch = 0; this.zoom = 1; this.shift = 0; this.want = 0; this.fade = 0; this.t = 0; this.drag = 0; this.r = 11; this.h = 1 }
  theme(t) { if (this.m.theme === t) return; const v = this.m.view; this.m.view = null; this.m.build(t); if (v) this.m.show(v); if (this.dressed) this.m.dress(this.dressed); this.grade() }
  grade() { const T = this.m.T; this.stage.grade({ uTone: 0, uExp: T.exposure, uVig: T.dark ? .5 : .16, uSat: 1, uBlur: 0, uFade: 1, uLift: [0, 0, 0], bloom: { strength: T.dark ? .20 : .055, radius: .45, threshold: 1.8 } }) }
  async show(id, paint = 0, opt = {}) {
    const k = id + ':' + paint; const e = edition(id), B = BRANDS[e.brand]; const d = { colour: opt.wall || B.colour, ink: opt.wall ? '#f3efe6' : B.ink, title: opt.title || B.short || B.name, sub: opt.sub || `${B.city}, ${B.country}. Established ${B.founded}` }; const dk = JSON.stringify(d); if (this.dk !== dk) { this.dk = dk; this.dressed = d; this.m.dress(d) }
    if (this.key === k) return; this.key = k; const kit = await loadKit(e.model); if (this.key !== k) return; const old = this.view; const v = new CarView(kit, lookOf(id, paint, kit.meta), {}); v.lights({ drl: 1.4, head: this.m.T.dark ? 1.2 : 0, tail: this.m.T.dark ? .6 : .1 }); v.popups(this.m.T.dark ? 1 : 0); this.view = v; this.m.show(v); if (old) old.dispose(); this.fade = old && old.kit === kit ? .8 : 0; this.r = Math.max(9.4, kit.meta.len * 1.42 + 3.4); this.h = kit.meta.h
  }
  look(dx, dy) { this.spin += dx; this.pitch = Math.min(.42, Math.max(-.03, this.pitch + dy)); this.drag = 2.5 }
  update(dt) {
    this.t += dt; this.drag = Math.max(0, this.drag - dt); if (!this.drag) this.spin += dt * .11; this.fade = Math.min(1, this.fade + dt * 2.4); this.shift = lerp(this.shift, this.want, 1 - Math.exp(-dt * 6)); const { stage, cam, m } = this; stage.resize(); m.spin.rotation.y = this.spin; this.view?.turn(this.t, this.t * 5, this.t * .012)
    this.rs = lerp(this.rs || this.r, this.r, 1 - Math.exp(-dt * 5)); this.hs = lerp(this.hs || this.h, this.h, 1 - Math.exp(-dt * 5)); const asp = stage.w / stage.h, free = 1 - Math.abs(this.shift) * 2, kw = this.rs * this.zoom * Math.max(1, 1.62 / (asp * Math.max(.45, free))), k = Math.min(kw, 11.2), a = .16 + Math.sin(this.t * .08) * .03; cam.aspect = asp; cam.fov = Math.min(64, 2 * Math.atan(Math.tan(15 * Math.PI / 180) * kw / k) * 180 / Math.PI); cam.position.set(Math.sin(a) * k, 1.25 + this.pitch * k * .9 + this.hs * .28, Math.cos(a) * k); cam.lookAt(0, .16 + this.hs * .50 + .35, 0); cam.setViewOffset(stage.w, stage.h, -this.shift * stage.w, 0, stage.w, stage.h); cam.updateProjectionMatrix(); cam.updateMatrixWorld()
    stage.final.uniforms.uFade.value = this.fade * this.fade * (3 - 2 * this.fade) * (this.dim ?? 1); m.update(dt, cam); stage.render(m.scene, cam)
  }
}
