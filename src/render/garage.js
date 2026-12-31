// The Turismo garage, to walk about in: the car in use on a round pad behind the glass, all the others in their bays along a lane
// that grows by a section for every ten cars. Lights come on as you walk past.
import * as THREE from 'three'
import { BRANDS } from '../data/brands.js'
import { EDITIONS, edition } from '../data/cars.js'
import { Light, face, plain, sign } from './building.js'
import { glowOf } from './studio.js'
import { mat } from './mat.js'
import { word } from '../game/state.js'
import { EVENTS } from '../data/events.js'
import { loadThings, finishes, thing, many } from './furniture.js'
const PI = Math.PI, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), SANS = '"Archivo Variable", Helvetica, sans-serif', OFF = new THREE.Color('#1b1d21')
const LEVEL = { tubes: .36, dusk: .18, wash: 1.25 }
// resin floor: dark, almost seamless, very glossy
const RESIN = 'float fn = fbm(vWP.xz * .7), fs = vn(vWP.xz * 90.); diffuseColor.rgb *= .84 + .26 * fn;'
const GLOSS = `if (uMirrorOn > .5) { vec4 mp = uMirrorM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w; vec3 vd = normalize(cameraPosition - vWP); float fr = .07 + .62 * pow(1. - saturate(vd.y), 3.4); vec2 jt2 = (vec2(fs, vn(vWP.xz * 90. + 40.)) - .5) * .005;
  vec3 m = textureLod(uMirror, mu + jt2 * .4, .6).rgb * .45 + textureLod(uMirror, mu + jt2, 2.2).rgb * .35 + textureLod(uMirror, mu, 4.).rgb * .2; outgoingLight += min(m, vec3(3.)) * fr; }`
const CONCRETE = `vec2 cw = abs(gl_FragCoord.x) >= 0. ? vec2(vWP.x + vWP.z, vWP.y) : vec2(0.); vec2 cp = cw / vec2(2.3, 1.45); vec2 cq = abs(fract(cp) - .5); vec2 cf = fwidth(cw) / vec2(2.3, 1.45); float cj = max(smoothstep(.5 - .003 - cf.x, .5, cq.x), smoothstep(.5 - .004 - cf.y, .5, cq.y));
  vec2 ch = (abs(abs(fract(cp) - .5) - vec2(.30, .24))) * vec2(2.3, 1.45); float cd = length(ch), ct = 1. - smoothstep(.014, .022 + length(fwidth(cw)), cd); diffuseColor.rgb *= (.86 + .22 * fbm(cw * 1.6 + floor(cp) * 7.)) * (.95 + .09 * h21(floor(cp) + 3.)) * (1. - .30 * cj) * (1. - .45 * ct);`

export class Garage {
  constructor(stage, b, plan, S) { this.stage = stage; this.b = b; this.I = b.info; this.P = plan; this.S = S; this.scene = new THREE.Scene(); this.kind = 'garage'; this.dark = true; this.exposure = 1.0; this.cells = {}; this.floors = []; this.things = []; this.notes = []; this.lanes = []; this.build() }
  group(id) { const g = new THREE.Group(); this.scene.add(g); this.cells[id] = { doors: [], g }; return g }
  shell(part, g, L, colours, extra = {}) { const G = this.b.parts[part]; for (const k in G) { const m = new THREE.Mesh(G[k], face(k === 'Floor' ? 'FloorG' : k === 'Wall' ? 'Concrete' : k, colours[k] || '#ffffff', L, { slab: RESIN, shine: GLOSS, colour: k === 'Wall' ? CONCRETE : '', ...extra })); m.matrixAutoUpdate = false; g.add(m); if (k === 'Floor') this.floors.push(m) } }
  build() {
    const s = this.scene, { I, P } = this; s.background = new THREE.Color('#050607'); const on = P.slots.find(q => q.out), col = this.colour = on ? glowOf(BRANDS[edition(on.id).brand].colour) : new THREE.Color('#8fa0b0'); this.black = plain('#111215', .5, .3)
    const key = new THREE.DirectionalLight('#fff4e4', 1.7); key.position.set(2.5, 9, -4); const rim = new THREE.DirectionalLight('#dfe9ff', .9); rim.position.set(-6, 5, 5); s.add(key, rim, new THREE.HemisphereLight('#dfe6ee', '#1a1b1e', .22)); s.environment = this.studio(col); s.environmentIntensity = .62
    this.front(on, col); for (let i = 0; i < P.sections; i++) this.section(i); this.shutter()
  }
  // what a car on the pad or in a bay has round it: two long lines overhead, the wash of its own wall
  studio(col) {
    const e = new THREE.Scene(), bm = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide }), put = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); e.add(o) }
    put(30, 8, 40, new THREE.MeshBasicMaterial({ color: '#0d0e11', side: THREE.BackSide }), 0, 3.2, 0); for (const x of [-2.4, 2.4]) put(.5, .05, 34, bm('#fff6ea', 26), x, 5.4, 0); put(.1, 1.5, 30, bm('#eef2ff', 1.1), -14, 2.2, 0); put(.1, 1.5, 30, bm('#eef2ff', 1.1), 14, 2.2, 0)
    put(.1, 1.0, 34, new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(2.6) }), -13.8, .3, 0); put(.1, 1.0, 34, new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(2.6) }), 13.8, .3, 0); put(22, 2.4, .1, bm('#9fb4d8', 1.6), 0, 2.4, -19); put(30, .1, 40, bm('#0f1012'), 0, -1, 0)
    const rt = this.stage.pmrem.fromScene(e, .010, .1, 60), t = rt.texture; (this.studios ||= []).push(rt); e.traverse(o => { o.geometry?.dispose(); o.material?.dispose() }); return t
  }
  line(w, h, d, c, k, x, y, z, g) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) })); m.position.set(x, y, z); g.add(m); return m }
  front(on, col) {
    const { I } = this, g = this.group('front'), L = new Light(this.b, 'front'); L.set(0, LEVEL.tubes, [1, .955, .88]); const c = col.clone().lerp(new THREE.Color('#a9bfe6'), .55); L.set(1, LEVEL.dusk, [c.r, c.g, c.b]); this.shell('front', g, L, { Floor: '#2b2d31', Wall: '#6f7277', Ceil: '#1a1b1e', Pad: '#54575d' })
    const ring = new THREE.Mesh(new THREE.TorusGeometry(I.PR + .012, .018, 8, 160).rotateX(PI / 2), new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(2.4) })); ring.position.set(I.PAD[0], .05, I.PAD[1]); g.add(ring)
    const over = new THREE.Mesh(new THREE.TorusGeometry(3.0, .045, 10, 128).rotateX(PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff4e6').multiplyScalar(3.2) })); over.position.set(I.PAD[0], I.FH - .30, I.PAD[1]); g.add(over); for (let i = 0; i < 4; i++) { const w = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .30, 6), this.black); w.position.set(I.PAD[0] + 3 * Math.cos(i * PI / 2 + .6), I.FH - .15, I.PAD[1] + 3 * Math.sin(i * PI / 2 + .6)); g.add(w) }
    for (const x of [-I.FX + 1.1, I.FX - 1.1]) this.line(.07, .03, 16, '#fff4e6', 2.4, x, I.FH - .02, 0, g)
    // the glass and what is behind it: the last of the light
    const sky = new THREE.Mesh(new THREE.PlaneGeometry(90, 26).rotateY(0), new THREE.ShaderMaterial({ uniforms: { c: { value: col } }, vertexShader: 'varying vec3 p; void main(){ p = (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }',
      fragmentShader: `varying vec3 p; uniform vec3 c; float h(float n){ return fract(sin(n * 127.1) * 43758.5); } float ridge(float x, float s){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i + s), h(i + 1. + s), f); }
        void main(){ float y = p.y - 1.2; vec3 k = mix(vec3(.30, .36, .50) * .55, vec3(.020, .030, .062), smoothstep(-.4, 9., y)) + (c * .55 + vec3(.50, .30, .16) * .5) * exp(-max(y, 0.) * .55) * exp(-p.x * p.x * .0011);
          float a = .55 + 1.5 * ridge(p.x * .10, 3.) + .5 * ridge(p.x * .37, 9.), b = -.10 + 1.0 * ridge(p.x * .17, 21.) + .30 * ridge(p.x * 1.3, 5.); k = mix(k, k * .34 + vec3(.012, .016, .028), 1. - smoothstep(a - .05, a + .05, y)); k = mix(k, vec3(.007, .009, .013), 1. - smoothstep(b - .03, b + .03, y));
          float q = floor(p.x * 1.7), l = step(.90, h(q + 41.)) * smoothstep(.055, .02, length(vec2(fract(p.x * 1.7) - .5, (y + .28 + h(q) * .3)) * vec2(1. / 1.7, 1.))); k += vec3(1.3, .82, .42) * l; gl_FragColor = vec4(k, 1.); }` })); sky.position.set(0, 9, I.F0 - 24); g.add(sky)
    for (let i = 0; i <= 5; i++) this.beam(.07, 4.4, .12, -I.FX + 1.2 + i * (2 * I.FX - 2.4) / 5, 2.32, I.F0, g); this.beam(2 * I.FX - 2.4, .06, .10, 0, 3.55, I.F0, g)
    this.cells.front.doors.push({ to: 's0', p: this.gate(I.Z0) }); this.word(g)
    this.things.push({ x: I.PAD[0], z: I.PAD[1], r: I.PR + .02 })
  }
  // a place to sit, a place to work, and a shelf for what has been won
  async ready(S) {
    const T = await loadThings(), M = finishes(), { I } = this, g = this.groups_ = this.cells.front.g, put = (name, x, z, r, solid, y = 0, s = 1) => { const o = thing(T, M, name); o.position.set(x, y, z); o.rotation.y = r; o.scale.setScalar(s); g.add(o); if (solid) this.things.push({ ...solid, x, z, yaw: r }); return o }, X = I.FX
    put('sofa', X - 2.0, -4.4, -PI / 2, { l: .50, w: 1.2 }); put('table', X - 3.7, -4.4, -PI / 2, { l: .33, w: .6 }); put('lamp', X - 1.2, -6.4, -.5, { r: .2 }); put('shelf', X - .24, 1.9, -PI / 2, { l: .2, w: 1.55 }); put('workbench', -X + .42, 4.6, PI / 2, { l: .40, w: 1.35 }); put('tyres', -X + .55, 7.2, .4, { r: .36 }); put('tyres', -X + .55, 2.35, 1.1, { r: .36 }); put('helmet', X - .27, 1.05, -PI / 2 - .5, null, 2.077, .98); put('helmet', X - .27, 2.75, -PI / 2 + .35, null, 2.077, .98)
    const won = EVENTS.filter(e => S.events?.[e.id]?.best <= 3).map(e => ({ b: S.events[e.id].best, k: 'cup' + (e.id.length + (e.name || '').length) % 3 })).sort((a, b) => a.b - b.b), L = {}; won.slice(0, 36).forEach((q, i) => { const sh = i % 2, j = Math.floor(i / 2), row = Math.floor(j / 9), n = j % 9; (L[q.k + '.' + q.b] ||= []).push({ x: X - .24 + (row ? .09 : -.09), y: sh ? .816 : 1.416, z: 1.9 + (n - 4) * .325 + (row ? .16 : 0), r: -PI / 2 + (i * 7 % 5 - 2) * .06, s: q.b === 1 ? .86 : .70 }) }); for (const k in L) { const [n, b] = k.split('.'); g.add(many(T, M, n, L[k], ['', '#f0b64a', '#dcdcda', '#b9733f'][b])) }
  }
  beam(w, h, d, x, y, z, g) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), this.black); m.position.set(x, y, z); g.add(m) }
  gate(z) { const { W, H } = this.I; return [[-W, 0, z], [W, 0, z], [W, H, z], [-W, H, z]] }
  // the name on the end wall, over the way into the lane, with a stripe for every marque
  word(g) {
    const { I } = this, w = 12, h = .72, t = sign(w, h, 130, (c, W, H) => { c.fillStyle = '#f4f2ee'; c.font = `800 ${H * .62}px ${SANS}`; try { c.fontStretch = 'expanded' } catch { /* narrower, then */ } c.textAlign = 'center'; c.letterSpacing = '6px'; c.fillText('CAM TURISMO', W / 2, H * .62); const B = Object.values(BRANDS), k = W * .42 / B.length; B.forEach((b, i) => { c.fillStyle = b.colour; c.fillRect(W * .29 + i * k, H * .78, k + 1, H * .10) }) })
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.rotation.y = PI; m.position.set(0, I.H + .50, I.Z0 - .012); g.add(m)
  }
  section(i) {
    const { I, P } = this, id = 's' + i, g = this.group(id), z0 = I.Z0 + i * I.SP, L = new Light(this.b, 'lane'), bays = P.slots.slice(i * P.per, (i + 1) * P.per), blank = () => [0, 1, 2, 3, 4].map(() => new THREE.Vector3()), U = { uBL: { value: blank() }, uBR: { value: blank() }, uZ0: { value: z0 }, uTube: { value: new THREE.Vector3() } }; g.position.z = z0; g.updateMatrixWorld()
    const HEAD = `uniform vec3 uBL[5], uBR[5], uTube; uniform float uZ0; vec3 bays(){ vec3 a = texture2D(uLmA, vLm).rgb; a *= a; float q = clamp((vWP.z - uZ0 - ${I.EDGE.toFixed(3)}) / ${I.BAY.toFixed(3)} - .5, 0., 4.); int i = int(q), j = min(i + 1, 4); float f = smoothstep(.30, .70, fract(q)); return uTube * a.r + mix(uBL[i], uBL[j], f) * a.g + mix(uBR[i], uBR[j], f) * a.b; }`
    const G = this.b.parts.lane, C = { Floor: '#2b2d31', Wall: '#6f7277', Ceil: '#1a1b1e' }; for (const k in G) { const kind = k === 'Floor' ? 'FloorB' : k + 'B', m = new THREE.Mesh(G[k], this.bayFace(kind, C[k], { u: { ...L.u, ...U } }, HEAD)); m.matrixAutoUpdate = false; g.add(m); if (k === 'Floor') this.floors.push(m) }
    this.tubes = [-2.35, 2.35].map(x => this.line(.12, .03, I.SP - .5, '#fff4e6', 2.2, x, I.H - .265, I.SP / 2, g))
    for (const q of bays) this.bay(q, g, z0); const lane = { i, g, bays, U, top: L.top }; this.lanes.push(lane)
    const c = this.cells[id].doors; c.push({ to: i ? 's' + (i - 1) : 'front', p: this.gate(z0) }); if (i < P.sections - 1) c.push({ to: 's' + (i + 1), p: this.gate(z0 + I.SP) })
  }
  bayFace(kind, colour, room, head) { const floor = kind === 'FloorB'; return face(kind, colour, room, { head, slab: RESIN, shine: GLOSS, colour: kind === 'WallB' ? CONCRETE : '', key: 'lane' + kind, swap: 'bays()' }) }
  // one bay: a line of light at the foot of the wall, a number on the pier, the name on the floor
  bay(q, g, z0) {
    const { I } = this, z = q.at[1] - z0, e = q.id && edition(q.id), col = q.id ? glowOf(BRANDS[e.brand].colour) : OFF, on = !!q.id && !q.out; q.col = col; q.k = 0; q.strip = this.line(.05, .05, I.BAY - .36, '#ffffff', 1, q.side * (I.W - .05), .06, z, g)
    const w = 2.6, h = .74, t = sign(w, h, 170, (c, W, H) => { const L = q.side > 0; c.textAlign = 'left'; c.fillStyle = '#eceae5'; c.globalAlpha = q.id ? .92 : .30; c.font = `800 ${H * .60}px ${SANS}`; const n = String(q.i + 1).padStart(2, '0'); c.fillText(n, 0, H * .62); const x = c.measureText(n).width + H * .20; if (!q.id) return; c.font = `700 ${H * .25}px ${SANS}`; c.fillText(e.m.name === e.name ? e.name : e.name, x, H * .36); c.globalAlpha = .62; c.font = `500 ${H * .20}px ${SANS}`; c.fillText(q.out ? 'On the pad' : `${BRANDS[e.brand].short || BRANDS[e.brand].name}, ${e.year}`, x, H * .62) })
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.rotation.set(-PI / 2, 0, q.side > 0 ? -PI / 2 : PI / 2, 'YXZ'); m.rotation.set(-PI / 2, 0, -q.side * PI / 2); m.position.set(q.side * (I.LANE + .62), .006, z); g.add(m); q.plate = m
  }
  shutter() {
    const { I, P } = this, i = P.sections - 1, g = this.cells['s' + i].g, w = 2 * I.W, left = P.sections * P.per - P.cars, t = sign(w, I.H, 90, (c, W, H) => { c.fillStyle = '#26282c'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += H / 34) { const L = c.createLinearGradient(0, y, 0, y + H / 34); L.addColorStop(0, '#34373c'); L.addColorStop(.75, '#1f2124'); L.addColorStop(1, '#0c0d0f'); c.fillStyle = L; c.fillRect(0, y, W, H / 34 + 1) } c.fillStyle = '#eceae5'; c.globalAlpha = .88; c.textAlign = 'center'; c.font = `800 ${H * .115}px ${SANS}`; c.fillText(`SECTION ${i + 2}`, W / 2, H * .47); c.globalAlpha = .62; c.font = `500 ${H * .050}px ${SANS}`; c.fillText(left ? `Opens after ${word(left)} more ${left === 1 ? 'car' : 'cars'}` : 'Opens with the next car', W / 2, H * .56) })
    const m = this.end = new THREE.Mesh(new THREE.PlaneGeometry(w, I.H), new THREE.MeshBasicMaterial({ map: t })); m.rotation.y = PI; m.position.set(0, I.H / 2, I.SP - .02); g.add(m); m.material.color.setScalar(.5)
  }
  // ---- what the walk asks of the building
  cellAt(x, z) { const { I, P } = this; return z < I.Z0 ? 'front' : 's' + clamp(Math.floor((z - I.Z0) / I.SP), 0, P.sections - 1) }
  entrance() { return { x: this.I.VIEW[0] + 1.2, z: this.I.VIEW[1] + 1.6, yaw: 1.0, pitch: -.04 } }
  get tour() { return this.tour_ ||= [...this.P.slots.filter(s => s.out), ...this.P.slots.filter(s => s.uid != null && !s.out)] }
  // from the front hall you look down the whole first section, so it is lit and full by the time you turn round
  reach(me) { return me.z < this.I.Z0 ? 1.55 : 1 }
  near(s, me) { const d = Math.hypot(s.at[0] - me.x, s.at[1] - me.z), r = this.reach(me); if (s.out) return me.z < this.I.Z0 + 16; return d < (s.near ? 22 : 17.5) * r }
  envFor(s) { if (s.out) return { t: this.scene.environment, k: .62 }; const k = edition(s.id).brand; this.envs ||= new Map(); if (!this.envs.has(k)) this.envs.set(k, this.studio(s.col)); return { t: this.envs.get(k), k: .62 } }
  lightFor(s) { return s.out ? 1 : .03 + .97 * s.k }
  settle(me) { for (const l of this.lanes) for (const q of l.bays) q.k = Math.hypot(q.at[0] - me.x, q.at[1] - me.z) < 15 * this.reach(me) ? 1 : 0; this.lit() }
  lit() {
    for (const { bays, U, top } of this.lanes) { let sum = 0; for (const q of bays) { const v = (q.side > 0 ? U.uBR : U.uBL).value[q.row], full = q.id && !q.out, k = LEVEL.wash * q.k * (full ? 1 : .10) * top[q.side > 0 ? 2 : 1]; v.set(q.col.r * k, q.col.g * k, q.col.b * k); q.strip.material.color.copy(q.col).multiplyScalar((full ? 2.6 : .8) * (.03 + .97 * q.k)); q.plate.material.opacity = .25 + .75 * q.k; sum = Math.max(sum, q.k) } const t = LEVEL.tubes * (.18 + .82 * sum) * top[0]; U.uTube.value.set(t, t * .955, t * .88) }
  }
  update(dt, me, walk) { for (const l of this.lanes) for (const q of l.bays) { const d = Math.hypot(q.at[0] - me.x, q.at[1] - me.z), on = d < (q.k > .5 ? 17 : 14) * this.reach(me) && (q.uid == null || q.out || walk.fleet.settled(q)); q.k = clamp(q.k + (on ? dt / .55 : -dt / 1.4), 0, 1) } this.lit() }
  dispose() { this.scene.traverse(o => { if (o.isMesh) { if (!Object.values(this.b.parts).some(p => Object.values(p).includes(o.geometry))) o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose() } }); for (const e of this.studios) e.dispose(); this.scene.clear() }
}
