// The museum, to walk about in: the great hall, two arms that grow, and a room for every marque.
import * as THREE from 'three'
import { BRANDS } from '../data/brands.js'
import { LEGENDS, edition } from '../data/cars.js'
import { THEMES, Museum } from './museum.js'
import { Light, face, glow, plain, sign } from './building.js'
import { mat } from './mat.js'
import { word, Word } from '../game/state.js'
import { loadThings, finishes, thing, many } from './furniture.js'
import { Crowd, loadPeople } from './crowd.js'
import { KEEPSAKES, ABSENT } from '../data/keepsakes.js'
import { EVENTS } from '../data/events.js'

const SERIF = '"Bodoni Moda Variable", "Bodoni 72", Didot, serif', SANS = '"Archivo Variable", Helvetica, sans-serif'
const PI = Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = t => t * t * (3 - 2 * t)
const fit = (g, text, w, px, f) => { let s = px; g.font = f(s); const m = g.measureText(text).width; if (m > w) { s *= w / m; g.font = f(s) } return s }
const first = e => e.kind === 'new' ? `${e.m.body}. ${e.m.engine}, ${e.m.power} hp, ${e.m.mass.toLocaleString('en-US')} kg. ${e.m.character}.` : [e.story].flat()[0]
const lin = c => { const k = new THREE.Color(c); return [k.r, k.g, k.b] }
// how much of each group of lamps is on, by day and on opening night
const HOURS = {
  gallery: { sky: .80, lamps: .20, lay: .74, spots: .26, ink: '#17171a', soft: '#5d5a53', floor: '#c2bfb7', wall: '#efeeea', ceil: '#f6f5f1', stone: '#d8d5cc', sun: [1, .985, .955], warm: [1, .92, .80] },
  nocturne: { sky: .020, lamps: .62, lay: .018, spots: .95, ink: '#f2ece0', soft: '#aaa395', floor: '#6c6d70', wall: '#4b4d54', ceil: '#2b2d33', stone: '#5c5e63', sun: [.62, .78, 1], warm: [1, .90, .76] },
}
// a ceiling of frosted panes in thin frames, brighter towards the middle of each pane
const panes = (u, a, b) => ({ key: 'panes', noise: false, uniforms: u, fHead: 'uniform vec3 uGlow;', fColor: `vec2 pq = abs(fract(vWP.xz / vec2(${a.toFixed(2)}, ${b.toFixed(2)})) - .5); vec2 pw = vec2(.022, .022) / vec2(${a.toFixed(2)}, ${b.toFixed(2)}) + fwidth(vWP.xz) / vec2(${a.toFixed(2)}, ${b.toFixed(2)}) * .5; float bar = max(smoothstep(.5 - pw.x, .5, pq.x), smoothstep(.5 - pw.y, .5, pq.y)); diffuseColor.rgb = uGlow * (1. - .20 * smoothstep(.15, .5, max(pq.x, pq.y))) * mix(1., .30, bar);` })

export class Gallery {
  constructor(stage, b, plan, theme) { this.stage = stage; this.b = b; this.I = b.info; this.P = plan; this.scene = new THREE.Scene(); this.kind = 'museum'; this.cells = {}; this.floors = []; this.things = []; this.notes = []; this.envs = new Map(); this.build(theme) }
  build(theme) {
    const s = this.scene, H = this.H = HOURS[theme] || HOURS.gallery, T = this.T = THEMES[theme] || THEMES.gallery, { I, P } = this; this.theme = theme; this.groups = {}; this.dark = !!T.dark; this.exposure = T.exposure
    s.background = new THREE.Color(T.dark ? '#0b0c0f' : '#b3b1ac'); s.environment = Museum.prototype.makeEnv.call({ T, stage: { pmrem: { fromScene: (e, ...a) => { this.studio = this.stage.pmrem.fromScene(e, ...a); e.traverse(o => { o.geometry?.dispose(); o.material?.dispose() }); return this.studio } } } }); s.environmentIntensity = T.env
    const key = this.key = new THREE.DirectionalLight('#fff6e8', T.dark ? 1.5 : 1.15); key.position.set(3.5, 9, 4.5); const rim = new THREE.DirectionalLight('#dfe9ff', T.dark ? .8 : .6); rim.position.set(-6, 6, -4); s.add(key, key.target, rim, new THREE.HemisphereLight('#ffffff', '#b8b2a6', T.dark ? .10 : .42))
    this.M = { bronze: plain(T.dark ? '#2a2723' : '#4b453d', .42, .75), black: plain('#15161a', .45, .2), brass: plain('#b08d4c', .28, 1), steel: plain('#9a9b9d', .3, .9) }
    this.hall(); for (const s0 of [1, -1]) for (let k = 0; k < P.arms[s0 > 0 ? 0 : 1]; k++) this.bay(s0, k); for (const s0 of [1, -1]) this.stop(s0); for (const R of P.rooms) this.room(R)
  }
  group(id) { const g = this.groups[id] = new THREE.Group(); this.scene.add(g); this.cells[id] = { doors: [], g }; return g }
  shell(part, g, L, colours) { const G = this.b.parts[part]; for (const k in G) { const m = new THREE.Mesh(G[k], face(k, colours[k] || '#ffffff', L)); m.matrixAutoUpdate = false; g.add(m); if (k === 'Floor') this.floors.push(m) } }
  lamp(w, d, u, a = 1.25, b = 1.25) { return new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(PI / 2), mat(THREE.MeshBasicMaterial, {}, panes({ uGlow: u }, a, b), false)) }
  hall() {
    const { I, H, T } = this, g = this.group('hall'), L = this.hallL = new Light(this.b, 'hall'); L.set(0, H.sky, H.sun); L.set(1, H.lamps, H.warm)
    this.shell('hall', g, L, { Floor: H.floor, Wall: H.wall, Ceil: H.ceil, Stone: H.stone }); const sky = { value: new THREE.Color(...H.sun).multiplyScalar(T.dark ? .10 : 1.55) }, p = this.lamp(11.2, 20.8, sky, 1.6, 1.6); p.position.set(0, I.HH + 1, 0); g.add(p); this.sky = sky
    const pane = (w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h).rotateY(-PI / 2), mat(THREE.MeshBasicMaterial, {}, { key: 'pane', noise: false, uniforms: { uGlow: sky }, fHead: 'uniform vec3 uGlow;', fColor: 'vec2 pq = abs(fract(vec2(vWP.z / 1.10, (vWP.y - 1.) / 1.15)) - .5); vec2 pw = .03 + fwidth(vWP.zy) * .5; float bar = max(smoothstep(.5 - pw.x, .5, pq.x), smoothstep(.5 - pw.y, .5, pq.y)); diffuseColor.rgb = uGlow * mix(1., .55, smoothstep(2., 0., vWP.y)) * mix(1., .06, bar);' }, false)); m.position.set(x, y, z); g.add(m) }
    pane(4.4, 4.6, I.HX + .5, 3.3, -7.4); pane(4.4, 4.6, I.HX + .5, 3.3, 7.4); pane(5.2, 3.7, I.HX + .04, 1.85, 0)
    this.cells.hall.doors.push(...[1, -1].filter((_, i) => this.P.arms[i]).map(s => ({ to: 'a' + s + '0', p: this.gate(-I.AX, I.AX, I.AH, s * I.HZ) })))
  }
  flat(k) { const c = new THREE.Color(this.H.wall); if (this.T.dark) c.lerp(new THREE.Color().setScalar((c.r + c.g + c.b) / 3), .85); return new THREE.MeshBasicMaterial({ color: c.multiplyScalar(k) }) }
  gate(x0, x1, h, z) { return [[x0, 0, z], [x1, 0, z], [x1, h, z], [x0, h, z]] }
  bay(s, k) {
    const { I, H, T } = this, id = 'a' + s + k, g = this.group(id), z0 = s * (I.HZ + I.WALL + k * I.AP), L = new Light(this.b, 'bay'); g.position.z = z0; if (s < 0) g.rotation.y = PI; g.updateMatrixWorld(); L.set(0, H.sky, H.sun); L.set(1, H.lamps, H.warm); this.cells[id].L = L
    this.shell('bay', g, L, { Floor: H.floor, Wall: H.wall, Ceil: H.ceil }); const p = this.lamp(2.3, I.AP, this.sky, 2.3, 1.6); p.position.set(0, I.AV + .32, I.AP / 2); g.add(p)
    const n = this.P.arms[s > 0 ? 0 : 1], a = z0, b = z0 + s * I.AP; this.cells[id].doors.push({ to: k ? 'a' + s + (k - 1) : 'hall', p: this.gate(-I.AX, I.AX, k ? I.AV : I.AH, a) }); if (k < n - 1) this.cells[id].doors.push({ to: 'a' + s + (k + 1), p: this.gate(-I.AX, I.AX, I.AV, b) })
    if (!k) { const w = new THREE.Mesh(new THREE.BoxGeometry(2 * I.AX, I.AV - I.AH + .2, I.WALL), this.flat(T.dark ? .30 : .66)); w.position.set(0, (I.AV + I.AH) / 2 + .1, -I.WALL / 2 - .01); g.add(w); const sill = new THREE.Mesh(new THREE.PlaneGeometry(2 * I.AX, I.WALL + .03).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(H.floor).multiplyScalar(T.dark ? .10 : .42) })); sill.position.set(0, .0015, -I.WALL / 2); g.add(sill); for (const sx of [-1, 1]) { const j = new THREE.Mesh(new THREE.BoxGeometry(.02, I.AH, I.WALL), this.flat(T.dark ? .36 : .74)); j.position.set(sx * (I.AX + .009), I.AH / 2, -I.WALL / 2); g.add(j) } this.collar(g) }
  }
  // the first rib has nothing in front of it, so its face gets a skin of its own
  collar(g) {
    const { I } = this, t = .16, r = (I.AX ** 2 + (I.AV - I.AH) ** 2) / (2 * (I.AV - I.AH)), y = I.AV - r, a = Math.asin(I.AX / r), n = 28, S = new THREE.Shape(); S.moveTo(-I.AX, 0); for (let i = 0; i <= n; i++) { const q = -a + 2 * a * i / n; S.lineTo(Math.sin(q) * r, y + Math.cos(q) * r) } S.lineTo(I.AX, 0); S.lineTo(I.AX - t, 0); S.lineTo(I.AX - t, I.AH - .02); for (let i = n; i >= 0; i--) { const q = -a + 2 * a * i / n; S.lineTo(clamp(Math.sin(q) * (r - t), t - I.AX, I.AX - t), y + Math.cos(q) * (r - t)) } S.lineTo(t - I.AX, I.AH - .02); S.lineTo(t - I.AX, 0)
    const m = this.flat(this.T.dark ? .34 : .70); m.side = THREE.BackSide; m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -2; g.add(new THREE.Mesh(new THREE.ShapeGeometry(S), m))
  }
  // where an arm ends for now
  stop(s) {
    const { I, H, P } = this, k = P.arms[s > 0 ? 0 : 1]; if (!k) return; const g = this.groups['a' + s + (k - 1)], left = P.total - P.opened, w = 2 * I.AX, t = sign(w, I.AV + .3, 150, (c, W, h) => {
      c.fillStyle = this.T.dark ? '#24262c' : '#e3e0d7'; c.fillRect(0, 0, W, h); c.strokeStyle = this.T.dark ? 'rgba(0,0,0,.35)' : 'rgba(40,34,22,.13)'; c.lineWidth = 2; for (let i = 1; i < 6; i++) { c.beginPath(); c.moveTo(W * i / 6, 0); c.lineTo(W * i / 6, h); c.stroke() }
      c.fillStyle = H.ink; c.textAlign = 'center'; const T1 = left ? 'To be continued' : 'Leave the lights on'; fit(c, T1, W * .74, 150, p => `500 ${p}px ${SERIF}`); c.fillText(T1, W / 2, h * .56); c.fillStyle = H.soft; c.font = `500 40px ${SANS}`; c.fillText(left ? `${Word(left)} ${left === 1 ? 'marque has' : 'marques have'} yet to arrive` : 'C. T.', W / 2, h * .56 + 78)
    }), m = new THREE.Mesh(new THREE.PlaneGeometry(w, I.AV + .3), new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color().setScalar(this.T.dark ? .55 : .86) })); m.rotation.y = PI; m.position.set(0, (I.AV + .3) / 2, I.AP - .02); g.add(m)
  }
  room(R) {
    const { I, H, T } = this, id = R.cell, B = BRANDS[R.brand], g = this.group(id), L = R.L = new Light(this.b, 'room' + R.n), tint = lin(B.colour); g.position.set(R.x0, 0, R.z0); if (R.k < 0) g.rotation.y = PI; g.updateMatrixWorld(); R.g = g; R.level = 0; R.tint = tint
    this.shell('room' + R.n, g, L, { Floor: H.floor, Wall: H.wall, Ceil: H.ceil, Stone: H.stone, Feature: B.colour }); R.glow = { value: new THREE.Color() }; const p = this.lamp(R.D - 2, 2 * I.LAY, R.glow); p.position.set(R.D / 2, I.RH + .30, 0); g.add(p)
    const bay = 'a' + R.s + R.bay, x = R.k * (I.AX + I.WALL / 2), P4 = [[x, 0, R.z0 - I.DW], [x, 0, R.z0 + I.DW], [x, I.DH, R.z0 + I.DW], [x, I.DH, R.z0 - I.DW]]; R.gate = { to: id, p: P4, open: 0 }; R.back = { to: bay, p: P4, open: 0 }; this.cells[bay].doors.push(R.gate); this.cells[id].doors.push(R.back)
    // two leaves that slide into the wall, enamelled in the colour of the house; a room that has not opened yet has not been painted
    const leaf = new THREE.BoxGeometry(I.DW, I.DH, .07), col = R.open ? B.colour : T.dark ? '#3a3c42' : '#cfccc4', lm = plain(col, R.open ? .32 : .8); R.leaves = [-1, 1].map(q => { const o = new THREE.Group(), d = new THREE.Mesh(leaf, lm), h = new THREE.Mesh(new THREE.CylinderGeometry(.022, .022, 1.1, 14), this.M.brass); o.add(d, h); for (const [i, zz] of [-.075, .075].entries()) { const hh = i ? h : h.clone(); hh.position.set(-q * (I.DW / 2 - .16), 1.15 - I.DH / 2, zz); o.add(hh) } o.rotation.y = R.k * PI / 2; o.userData.q = q; this.scene.add(o); return o }); this.leafAt(R, 0)
    this.plates(R, B)
  }
  leafAt(R, t) { const { I } = this; R.t = t; const e = ease(t) * (I.DW + .07); for (const o of R.leaves) { const q = o.userData.q; o.position.set(R.k * (I.AX + I.WALL / 2), I.DH / 2, R.z0 - R.k * q * (I.DW / 2 + e)) } R.gate.open = R.back.open = t }
  // the name over the door
  plates(R, B) {
    const { I, H } = this, w = 6.4, h = .86, t = sign(w, h, 150, (c, W, hh) => { c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.fillStyle = H.ink; if (!R.open) c.globalAlpha = .5; fit(c, R.name, W * .95, 92, p => `500 ${p}px ${SERIF}`); c.fillText(R.name, W / 2, 76); c.fillStyle = H.soft; c.font = `500 31px ${SANS}`; c.fillText(R.open ? B.full : `Opens with your first ${B.short || B.name}`, W / 2, 119) }), m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.rotation.y = -R.k * PI / 2; m.position.set(R.k * (I.AX - .012), I.DH + .50, R.z0); this.scene.add(m); R.plate = m
  }
  // ---- what stands about, once it is here. S: the save, for the cups and the names on the wall
  async ready(S, n) {
    const [T, C] = await Promise.all([loadThings(), loadPeople()]); this.F = T; this.fin = finishes(); const { I, P } = this, M = this.fin, put = (name, g, x, z, r = 0, y = 0, solid) => { const o = thing(T, M, name); o.position.set(x, y, z); o.rotation.y = r; g.add(o); if (solid) this.things.push({ ...solid, x, z, yaw: r }); return o }, hall = this.groups.hall
    put('entry', hall, I.HX + .30, 0, -PI / 2); put('desk', hall, 6.5, -4.75, -PI / 2, 0, { l: .45, w: 1.7 }); put('bench', hall, 7.7, 7.4, PI / 2, 0, { l: .28, w: .95 }); for (const z of [-5.6, 5.6]) put('bench', hall, -5.7, z, PI / 2, 0, { l: .28, w: .95 })
    const out = { x: 3.35, z: 0, r: PI / 2 }; hall.add(many(T, M, 'lectern', [out])); this.things.push({ ...out, r: .17 }); { const o = this.plate(out, 'Out for a drive', 'Removed from display by the founder', 'She did not say how long. Please do not put anything on the plinth.'); o.userData.m.material.color.setScalar(this.T.dark ? .5 : .86); hall.add(o); this.notes.push({ note: true, cell: 'hall', at: [out.x, out.z], title: 'Out for a drive', sub: 'Removed from display by the founder', text: 'She did not say how long. Please do not put anything on the plinth.' }) }
    this.names(S, hall); this.cups(S, hall, put)
    // brass posts and a rope across every door that has not opened yet
    for (const s of [1, -1]) for (let b = 0; b < P.arms[s > 0 ? 0 : 1]; b++) { const L = P.rooms.filter(r => !r.open && r.s === s && r.bay === b), g = this.groups['a' + s + b], at = [], ro = []; if (!L.length) continue; for (const R of L) { const x = R.k * (I.AX - .42); for (const q of [-1.7, 0, 1.7]) at.push({ x, z: R.z0 + q }); for (const q of [-.85, .85]) ro.push({ x, z: R.z0 + q, r: PI / 2 }); this.things.push({ x, z: R.z0, yaw: 0, l: 1.85, w: .10 }) } const o = new THREE.Group(); o.add(many(T, M, 'post', at), many(T, M, 'rope', ro)); g.updateMatrixWorld(); o.applyMatrix4(g.matrixWorld.clone().invert()); g.add(o) }
    for (const R of P.rooms) if (R.open) this.fit(R)
    this.crowd = new Crowd(this, P, C, n); this.admit = n
  }
  // seats, stands and the thing that belongs to the house
  fit(R) {
    const { I, H } = this, g = R.g, T = this.F, M = this.fin, B = BRANDS[R.brand], solid = (u, v, o) => { const [x, z] = R.at(u, v), yaw = (o.yaw || 0) + (R.k < 0 ? PI : 0); this.things.push({ ...o, x, z, yaw }) }, on = []
    for (let j = 1; j < R.n; j++) { on.push({ x: I.IN + I.STEP * j, z: -.45 * 1 }); solid(I.IN + I.STEP * j, -.45, { l: .28, w: .95 }) } if (on.length) g.add(many(T, M, 'bench', on))
    // a stand for every place, turned to whoever is looking at the car
    const L = R.slots.map(s => { const leg = s.kind === 'legend', u = s.u + (leg ? -3.05 : -2.95), v = leg ? 2.15 : s.side * 3.3, look = leg ? [s.u - 2.9, -1.2] : [s.u - 2.5, .62], r = Math.atan2(look[0] - u, look[1] - v) * .5 + (leg ? PI / 2 : 0) * .9; s.stand = { x: u, z: v, r }; solid(u, v, { r: .17 }); return s.stand }); g.add(many(T, M, 'lectern', L))
    if (T[R.brand]) { const o = thing(T, M, R.brand), u = R.D - 1.45; o.position.set(u, 0, 0); o.rotation.y = -PI / 2; g.add(o); const b = new THREE.Box3().setFromObject(thing(T, M, R.brand)), q = Math.max(-b.min.x, b.max.x); solid(u - (b.max.z + b.min.z) / 2, (b.max.x + b.min.x) / 2, { yaw: 0, l: (b.max.x - b.min.x) / 2, w: (b.max.z - b.min.z) / 2 }); R.note = { x: Math.min(u - b.max.z - .10, u - .6), z: (b.max.x > q - .01 ? q : b.max.x) + .55, r: -PI / 2 }; solid(R.note.x, R.note.z, { r: .17 }); g.add(many(T, M, 'lectern', [R.note])); const K = KEEPSAKES[R.brand]; if (K) this.notes.push({ note: true, cell: R.cell, at: R.at(u, 0), title: K[0], sub: B.full, text: K[1] }) }
    // the outline of a car where one is not
    const Q = R.slots.filter(s => s.uid == null); for (const s of Q) { const m = new THREE.Mesh(this.trace ||= new THREE.PlaneGeometry(2.1, 4.7).rotateX(-PI / 2), this.traceM ||= new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: sign(2.1, 4.7, 100, (c, w, h) => { c.strokeStyle = H.ink; c.globalAlpha = .38; c.lineWidth = 3; c.setLineDash([26, 17]); c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, [66, 66, 44, 44]); c.stroke() }) })); m.position.set(s.u, s.kind === 'legend' ? .156 : .006, s.v); m.rotation.y = s.yaw - (R.k < 0 ? PI : 0); m.renderOrder = 1; g.add(m) }
  }
  // thirty-three names on the end wall of the hall, in the order in which she let them go; and room for one more
  names(S, g) {
    const { I, H } = this, home = LEGENDS.filter(id => S.catalogue[id]), w = 9.6, h = 5.2, n = LEGENDS.length, t = sign(w, h, 150, (c, W, hh) => {
      c.fillStyle = H.ink; c.textAlign = 'left'; c.font = `500 104px ${SERIF}`; c.fillText('The ones she sold', 0, 104); c.fillStyle = H.soft; c.font = `500 30px ${SANS}`; c.fillText(home.length === n ? 'All home' : home.length ? `${Word(home.length)} of ${word(n)} home` : `${Word(n)}, all still out`, 4, 158); const cols = 3, rows = Math.ceil((n + 1) / cols), cw = W / cols, rh = (hh - 215) / rows
      for (let i = 0; i <= n; i++) { const x = Math.floor(i / rows) * cw, y = 215 + (i % rows) * rh + rh * .58, id = LEGENDS[i], in_ = id && S.catalogue[id]; c.fillStyle = H.ink; c.globalAlpha = in_ ? 1 : .56; if (id) { fit(c, edition(id).name, cw * .80, 33, p => `${in_ ? 600 : 400} ${p}px ${SERIF}`); c.fillText(edition(id).name, x + 26, y); if (in_) { c.fillStyle = BRANDS[edition(id).brand].colour; c.beginPath(); c.arc(x + 9, y - 10, 7, 0, 7); c.fill() } } else { c.globalAlpha = .5; c.fillStyle = H.soft; c.fillRect(x + 26, y, cw * .55, 1.5) } c.globalAlpha = .16; c.fillStyle = H.ink; c.fillRect(x, y + rh * .30, cw * .92, 1); c.globalAlpha = 1 }
    }), m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.rotation.y = PI / 2; m.position.set(-I.HX + .02, 3.35, 0); g.add(m)
  }
  // a cup for every race that has gone well: gold, silver and bronze, in two cases
  cups(S, g, put) {
    const { I } = this, T = this.F, M = this.fin, won = EVENTS.filter(e => S.events?.[e.id]?.best <= 3).map(e => ({ b: S.events[e.id].best, k: 'cup' + (e.id.length + (e.name || '').length) % 3 })).sort((a, b) => a.b - b.b), x = -I.HX + .75, cases = [-9.2, 9.2]; for (const z of cases) put('vitrine', g, x, z, PI / 2, 0, { l: .33, w: 1.24 })
    const L = {}; won.slice(0, 72).forEach((q, i) => { const c = i % 2, j = Math.floor(i / 2), shelf = Math.floor(j / 18), row = Math.floor(j % 18 / 9), n = j % 9, big = q.b === 1 ? .92 : .74, k = q.k + '.' + q.b; (L[k] ||= []).push({ x: x + (row ? -.15 : .13), y: shelf ? .78 + .63 : .782, z: cases[c] + (n - 4) * .245 + (row ? .06 : -.02), r: PI / 2 + (i * 7 % 5 - 2) * .05, s: big }) })
    for (const k in L) { const [name, b] = k.split('.'); g.add(many(T, M, name, L[k], ['', '#f0b64a', '#dcdcda', '#b9733f'][b])) }
    if (!won.length) { const t = sign(2.0, .5, 200, (c, W, h) => { c.fillStyle = '#f2ece0'; c.globalAlpha = .85; c.textAlign = 'center'; c.font = `500 46px ${SERIF}`; c.fillText('Reserved', W / 2, h * .62) }); for (const z of cases) { const m = new THREE.Mesh(new THREE.PlaneGeometry(2.0, .5), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.position.set(x + .315, .46, z); m.rotation.y = PI / 2; g.add(m) } }
  }
  // the little plate on a stand
  plate(at, head, sub, text, faint) {
    const w = .47, h = .30, t = sign(w, h, 1300, (c, W, hh) => { c.fillStyle = this.T.dark ? '#1b1c20' : '#f3f0e8'; c.fillRect(0, 0, W, hh); c.fillStyle = this.T.dark ? '#ece6da' : '#1a1a1c'; c.textAlign = 'left'; if (faint) c.globalAlpha = .75; fit(c, head, W * .88, 54, p => `500 ${p}px ${SERIF}`); c.fillText(head, W * .06, 76); c.font = `500 21px ${SANS}`; c.globalAlpha *= .72; c.fillText(sub, W * .06, 112); c.globalAlpha = faint ? .75 : .95; c.font = `400 27px ${SERIF}`; wrap(c, text, W * .06, 168, W * .88, 36, 6) })
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t })); m.rotation.set(-55 * PI / 180, 0, 0); const o = new THREE.Group(); m.position.set(0, 1.008, .0062); o.add(m); o.position.set(at.x, 0, at.z); o.rotation.y = at.r; o.userData.m = m; return o
  }
  // everything in a room that has writing on it: only made when somebody comes near
  furnish(R) {
    if (R.done) return; R.done = true; const { I, H } = this, B = BRANDS[R.brand], g = R.g, ink = B.ink, W = 2 * I.RZ
    const word = new THREE.Mesh(new THREE.PlaneGeometry(W, I.RH), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: sign(W, I.RH, 110, (c, w, h) => { c.fillStyle = ink; c.textAlign = 'center'; c.globalAlpha = .94; const s = fit(c, B.short || B.name, w * .70, h * .34, p => `500 ${p}px ${SERIF}`); c.fillText(B.short || B.name, w / 2, h * .40); c.globalAlpha = .8; c.font = `500 ${h * .044}px ${SANS}`; c.letterSpacing = '5px'; c.fillText(`${B.city}, ${B.country}. Established ${B.founded}`.toUpperCase(), w / 2, h * .40 + s * .30 + h * .06); c.letterSpacing = '0px' }) }))
    word.position.set(R.D - .012, I.RH / 2, 0); word.rotation.y = -PI / 2; g.add(word); R.words = [word]; R.text = [word]; R.cards = []
    if (this.F) { const K = KEEPSAKES[R.brand]; for (const s of R.slots) { const e = edition(s.id), A = ABSENT[s.kind], o = s.uid != null ? this.plate(s.stand, e.name, `${B.full}, ${e.year}`, first(e)) : this.plate(s.stand, s.kind === 'legend' ? e.name : e.name, `${A[0]}. ${e.year}`, A[1](B.short || B.name), true); g.add(o); R.text.push(o.userData.m); R.cards.push(o.userData.m) } if (R.note && K) { const o = this.plate(R.note, K[0], B.full, K[1]); g.add(o); R.text.push(o.userData.m); R.cards.push(o.userData.m) } }
    for (const q of R.slots) if (q.kind === 'legend') {
      const e = edition(q.model), w = 4.3, h = 3.5, m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: sign(w, h, 190, (c, cw, ch) => {
        c.fillStyle = ink; c.textAlign = 'left'; const x = cw * .07; let y = ch * .19; const s = fit(c, e.m.name, cw * .86, ch * .155, p => `500 ${p}px ${SERIF}`); c.globalAlpha = .95; c.fillText(e.m.name, x, y); c.globalAlpha = .8; c.font = `500 ${ch * .036}px ${SANS}`; c.fillText(`${e.m.body}, ${e.m.year}`, x, y + ch * .062); y += ch * .15; c.globalAlpha = .92; c.font = `400 ${ch * .047}px ${SERIF}`; wrap(c, e.m.essay[0], x, y, cw * .86, ch * .066, 9) }) })); m.position.set(q.u, 2.2, I.RZ - .112); m.rotation.y = PI; g.add(m); R.words.push(m); R.text.push(m)
    }
  }
  // levels of light, 0 to 1, for a room; its lamps, its painted wall and what comes off it, the light it lets out into the arm
  light(R, k) {
    const { H, T } = this, L = R.L; R.level = k; const lay = H.lay * k, sp = H.spots * k, wall = (lay * .75 + sp * .9), night = H.sky * .55 + H.lamps * .35; L.set(0, lay, H.sun); L.set(1, sp, H.warm); L.set(2, wall, R.tint); L.set(3, night * .30 * (R.t || 0), H.sun); R.glow.value.setRGB(...H.sun).multiplyScalar((T.dark ? .05 : 1.45) * k)
    for (const w of R.words || []) w.material.color.setScalar((lay + sp * 1.2) * 1.0); for (const c of R.cards || []) c.material.color.setScalar((lay + sp * 1.2) * (T.dark ? .95 : .86) + .02); const b = this.cells['a' + R.s + R.bay].L, out = k * (R.t || 0) * (H.lay * .30 + H.spots * .26); b.set(R.k * R.s > 0 ? 2 : 3, out, H.warm)
  }
  // ---- what the walk asks of the building
  cellAt(x, z) { const { I, P } = this, ax = Math.abs(x); if (ax > I.AX + I.WALL / 2 && Math.abs(z) > I.HZ + I.WALL / 2) { const R = P.rooms.find(r => r.k === Math.sign(x) && Math.abs(z - r.z0) < I.RZ + .2); if (R) return R.cell } if (Math.abs(z) < I.HZ + I.WALL / 2) return 'hall'; const s = Math.sign(z); return 'a' + s + clamp(Math.floor((Math.abs(z) - I.HZ - I.WALL) / I.AP), 0, P.arms[s > 0 ? 0 : 1] - 1) }
  entrance() { return { x: this.I.HX - 1.7, z: 0, yaw: PI / 2, pitch: 0 } }
  get tour() { return this.tour_ ||= this.P.rooms.filter(r => r.open).flatMap(r => r.slots.filter(s => s.uid != null)) }
  near(s) { return this.P.rooms[s.room].near }
  // a room of its own colour for the cars in it to reflect
  envFor(s) {
    const R = this.P.rooms[s.room], k = R.brand; if (!this.envs.has(k)) {
      const { I, T } = this, D = T.dark, e = new THREE.Scene(), bm = (c, q = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(q), side: THREE.DoubleSide }), put = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); e.add(o) }, L = 26, W = 2 * I.RZ
      put(L, .1, W, bm(D ? '#0d0e10' : '#4a4844'), 0, -1.0, 0); put(L, .1, W, bm(D ? '#15171b' : '#7d7c78'), 0, 4.6, 0); for (const z of [-1, 1]) put(L, 5.6, .1, bm(D ? '#1b1d22' : '#74736f'), 0, 1.8, z * W / 2); put(.1, 5.6, W, bm(BRANDS[R.brand].colour, D ? .55 : .8), R.k * L / 2, 1.8, 0); put(.1, 5.6, W, bm(D ? '#1b1d22' : '#74736f'), -R.k * L / 2, 1.8, 0)
      put(L - 4, .05, .9, bm(D ? '#ffe8cc' : '#fffaf0', D ? 3 : 12), 0, 4.5, -1.7); put(L - 4, .05, .9, bm(D ? '#ffe8cc' : '#fffaf0', D ? 3 : 12), 0, 4.5, 1.7); put(L - 4, .05, 1.6, bm('#fffaf0', D ? .5 : 5), 0, 4.52, 0)
      for (let i = -3; i <= 3; i++) for (const z of [-3.4, 3.4]) put(.42, .05, .42, bm('#ffe9cf', D ? 60 : 20), i * 3.3, 4.5, z); for (const z of [-1, 1]) put(L - 6, 1.7, .05, bm('#ffffff', D ? .9 : 2.4), 0, 2.6, z * (W / 2 - .1)); put(.05, 3.0, 4.2, bm('#ffffff', D ? 1.0 : 3.0), -R.k * (L / 2 - .1), 1.0, 0)
      this.envs.set(k, this.stage.pmrem.fromScene(e, .012, .1, 60)); e.traverse(o => { o.geometry?.dispose(); o.material?.dispose() })
    } return { t: this.envs.get(k).texture, k: this.T.env }
  }
  lightFor(s) { return .06 + .94 * this.P.rooms[s.room].level }
  // which rooms are awake, and how far their doors are
  wake(me, now) {
    const { I, P } = this; for (const R of P.rooms) { if (!R.open) continue; const d = Math.hypot(me.x - R.door[0], me.z - R.z0), here = me.cell === R.cell; R.near = here || d < (R.near ? 23 : 18); R.want = here || R.held > 0 && R.t > .02 || R.t > .02 && d < 21 || d < 15 && R.ready; if (now) { if (here || R.want) { R.level = 1; this.leafAt(R, here ? 1 : R.t); } } }
  }
  bare(R) { for (const m of R.text) { m.removeFromParent(); m.geometry.dispose(); m.material.map.dispose(); m.material.dispose() } R.text = R.words = R.cards = null; R.done = false; R.idle = 0 }
  settle(me, slots) { if (slots) this.crowd?.settle(me, slots); for (const R of this.P.rooms) { if (!R.open) continue; const here = me.cell === R.cell; this.wake(me); if (R.near) this.furnish(R); if (here) this.leafAt(R, 1); else if (!R.near) this.leafAt(R, 0); this.light(R, here || R.near && R.t ? 1 : 0) } }
  update(dt, me, walk) {
    this.wake(me); for (const R of this.P.rooms) if (R.open) {
      if (R.near) { this.furnish(R); R.idle = 0 } else if (R.done && (R.idle = (R.idle || 0) + dt) > 12) this.bare(R); R.held = Math.max(0, (R.held || 0) - dt); R.wait = R.near ? (R.wait || 0) + dt : 0; R.ready = R.near && (R.wait > 5 || R.slots.every(s => s.uid == null || walk.fleet.settled(s)))
      const t = clamp(R.t + (R.want ? dt / 1.15 : -dt / 1.15), 0, 1); if (t !== R.t) this.leafAt(R, t); const l = clamp(R.level + (R.want ? dt / 1.1 : -dt / 1.1), 0, 1); if (l !== R.level || t && t < 1) this.light(R, l)
    }
    this.crowd?.update(dt, me, walk.vis, walk.slots)
  }
  show(vis) { this.crowd?.draw(vis); for (const R of this.P.rooms) { const on = vis.has('a' + R.s + R.bay) || vis.has(R.cell); for (const l of R.leaves) l.visible = on; R.plate.visible = on } }
  dispose() { this.crowd?.dispose(); this.scene.traverse(o => { if (o.isMesh) { if (!Object.values(this.b.parts).some(p => Object.values(p).includes(o.geometry))) o.geometry.dispose(); for (const m of [o.material].flat()) { if (m.map) m.map.dispose(); m.dispose() } } }); this.studio.dispose(); for (const e of this.envs.values()) e.dispose(); this.scene.clear() }
}
export function wrap(c, text, x, y, w, lh, most) { const W = text.split(' '); let line = '', n = 0; for (const t of W) { const s = line ? line + ' ' + t : t; if (c.measureText(s).width > w && line) { if (++n >= most) { c.fillText(line.replace(/[.,;:]?$/, '…'), x, y); return y } c.fillText(line, x, y); y += lh; line = t } else line = s } c.fillText(line, x, y); return y + lh }
